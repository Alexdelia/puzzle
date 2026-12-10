#!/usr/bin/env python3

import sys
from collections import deque
from itertools import pairwise
from typing import NamedTuple

from ortools.sat.python import cp_model

CRYSTAL = "#"
ROBOT = "@"
SHELTER = "S"

Grid = list[list[str]]


class Coord(NamedTuple):
	x: int
	y: int


def flood_fill(g: list[list[str]], c: Coord) -> int:
	seen = set()
	q = deque([(0, c)])

	while q:
		(d, c) = q.popleft()
		if c in seen:
			continue
		seen.add(c)

		for dx, dy in ((0, 1), (1, 0), (0, -1), (-1, 0)):
			nc = Coord(c.x + dx, c.y + dy)

			if nc.x < 0 or nc.x >= len(g[0]) or nc.y < 0 or nc.y >= len(g):
				continue

			if g[nc.y][nc.x] == CRYSTAL or nc in seen:
				continue

			next_d = d + 1

			if g[nc.y][nc.x] == SHELTER:
				return next_d

			g[nc.y][nc.x] = str(next_d)
			q.append((next_d, nc))

	raise ValueError(f"no path found from {c} to shelter")


COLOR_START = (0, 255, 0)
COLOR_END = (255, 0, 0)
ROBOT_FRONT_COLOR = (0, 0, 0)


def print_grid(g: Grid, max_dist: int) -> None:
	for row in g:
		for c in row:
			if c == ROBOT:
				print(
					f"\033[48;2;{COLOR_START[0]};{COLOR_START[1]};{COLOR_START[2]};38;2;{ROBOT_FRONT_COLOR[0]};{ROBOT_FRONT_COLOR[1]};{ROBOT_FRONT_COLOR[2]}m{c}\033[0m",
					end="",
				)
			elif c == SHELTER:
				print(
					f"\033[48;2;{COLOR_END[0]};{COLOR_END[1]};{COLOR_END[2]}m{c}\033[0m",
					end="",
				)
			elif c.isdigit():
				d = int(c)
				red = int(
					COLOR_START[0] + (COLOR_END[0] - COLOR_START[0]) * d / max_dist
				)
				green = int(
					COLOR_START[1] + (COLOR_END[1] - COLOR_START[1]) * d / max_dist
				)
				blue = int(
					COLOR_START[2] + (COLOR_END[2] - COLOR_START[2]) * d / max_dist
				)
				print(f"\033[48;2;{red};{green};{blue}m \033[0m", end="")
			else:
				print(c, end="")
		print()


def zone_instruction_count(zone: str) -> int:
	g = [list(line) for line in zone.splitlines()]
	robots_list = frozenset(
		Coord(x, y)
		for y, line in enumerate(g)
		for x, c in enumerate(line)
		if c == ROBOT
	)

	distance_list = [flood_fill(g, robot) for robot in robots_list]

	print_grid(g, max(distance_list))

	return sum(distance_list)


DIRECTION_LIST = (Coord(0, -1), Coord(0, 1), Coord(-1, 0), Coord(1, 0))

DomainList = list[set[Coord]]
PositionByCoord = dict[Coord, cp_model.IntVar]


def coord_list_of(g: Grid, wanted: str) -> list[Coord]:
	return [
		Coord(x, y)
		for y, line in enumerate(g)
		for x, c in enumerate(line)
		if c == wanted
	]


def free_coord_list(g: Grid) -> list[Coord]:
	return [
		Coord(x, y)
		for y, line in enumerate(g)
		for x, c in enumerate(line)
		if c != CRYSTAL
	]


def moved(g: Grid, c: Coord, d: Coord) -> Coord:
	n = Coord(c.x + d.x, c.y + d.y)
	if n.x < 0 or n.x >= len(g[0]) or n.y < 0 or n.y >= len(g):
		return c
	if g[n.y][n.x] == CRYSTAL:
		return c
	return n


def predecessor_by_coord(g: Grid) -> dict[Coord, set[Coord]]:
	predecessor: dict[Coord, set[Coord]] = {c: {c} for c in free_coord_list(g)}
	for c in free_coord_list(g):
		for d in DIRECTION_LIST:
			predecessor[moved(g, c, d)].add(c)
	return predecessor


def forward_domain_list(g: Grid, start: Coord, horizon: int) -> DomainList:
	domain_list = [{start}]
	for _ in range(horizon):
		previous = domain_list[-1]
		domain_list.append(
			previous | {moved(g, c, d) for c in previous for d in DIRECTION_LIST}
		)
	return domain_list


def backward_domain_list(g: Grid, goal_set: set[Coord], horizon: int) -> DomainList:
	predecessor = predecessor_by_coord(g)
	domain_list = [goal_set]
	for _ in range(horizon):
		domain_list.append({p for c in domain_list[-1] for p in predecessor[c]})
	return domain_list[::-1]


def robot_domain_list(g: Grid, start: Coord, horizon: int) -> DomainList:
	shelter_set = set(coord_list_of(g, SHELTER))
	forward = forward_domain_list(g, start, horizon)
	backward = backward_domain_list(g, shelter_set, horizon)
	return [f & b for f, b in zip(forward, backward, strict=True)]


def shortest_distance(g: Grid, start: Coord) -> int:
	shelter_set = set(coord_list_of(g, SHELTER))
	reach = {start}
	distance = 0
	while not reach & shelter_set:
		reach |= {moved(g, c, d) for c in reach for d in DIRECTION_LIST}
		distance += 1
	return distance


class Instruction(NamedTuple):
	direction: list[cp_model.IntVar]
	active: cp_model.IntVar


def add_instruction(model: cp_model.CpModel, horizon: int) -> list[Instruction]:
	instruction_list = [
		Instruction(
			[model.NewBoolVar(f"direction{t}_{d}") for d in DIRECTION_LIST],
			model.NewBoolVar(f"active{t}"),
		)
		for t in range(horizon)
	]
	for instruction in instruction_list:
		model.Add(sum(instruction.direction) == instruction.active)
	for previous, current in pairwise(instruction_list):
		model.AddImplication(current.active, previous.active)
	return instruction_list


def add_step(
	model: cp_model.CpModel,
	g: Grid,
	here: PositionByCoord,
	there: PositionByCoord,
	instruction: Instruction,
) -> None:
	for c, at in here.items():
		for d, chosen in zip(DIRECTION_LIST, instruction.direction, strict=True):
			n = moved(g, c, d)
			if n in there:
				model.AddBoolOr([at.Not(), chosen.Not(), there[n]])
			else:
				model.AddBoolOr([at.Not(), chosen.Not()])
		if c in there:
			model.AddBoolOr([at.Not(), instruction.active, there[c]])
		else:
			model.AddBoolOr([at.Not(), instruction.active])


def add_robot(
	model: cp_model.CpModel,
	g: Grid,
	domain_list: DomainList,
	instruction_list: list[Instruction],
) -> None:
	position_list = [
		{c: model.NewBoolVar(f"at{t}_{c.x}_{c.y}") for c in domain}
		for t, domain in enumerate(domain_list)
	]
	for position in position_list:
		model.AddExactlyOne(position.values())
	for t, instruction in enumerate(instruction_list):
		add_step(model, g, position_list[t], position_list[t + 1], instruction)


def minimal_instruction_count(g: Grid, horizon: int) -> int | None:
	domain_by_robot = [
		robot_domain_list(g, robot, horizon) for robot in coord_list_of(g, ROBOT)
	]
	if any(not domain for domain_list in domain_by_robot for domain in domain_list):
		return None

	model = cp_model.CpModel()
	instruction_list = add_instruction(model, horizon)
	for domain_list in domain_by_robot:
		add_robot(model, g, domain_list, instruction_list)
	model.Minimize(sum(instruction.active for instruction in instruction_list))

	solver = cp_model.CpSolver()
	status = solver.Solve(model)
	if status == cp_model.OPTIMAL:
		return int(solver.ObjectiveValue())
	if status == cp_model.INFEASIBLE:
		return None
	raise ValueError(f"solver stopped without proof: {solver.StatusName(status)}")


CP_SAT_MIN_ROBOT_COUNT = 5


def cp_sat_instruction_count(g: Grid) -> int:
	horizon = max(shortest_distance(g, robot) for robot in coord_list_of(g, ROBOT))
	while (count := minimal_instruction_count(g, horizon)) is None:
		horizon *= 2
	return count


def joint_bfs_instruction_count(g: Grid) -> int:
	cell_list = free_coord_list(g)
	index_by_coord = {c: i for i, c in enumerate(cell_list)}
	next_index_by_direction = [
		[index_by_coord[moved(g, c, d)] for c in cell_list] for d in DIRECTION_LIST
	]
	shelter_index_set = {index_by_coord[c] for c in coord_list_of(g, SHELTER)}
	start = tuple(index_by_coord[robot] for robot in coord_list_of(g, ROBOT))

	seen = {start}
	frontier = [start]
	instruction_count = 0
	while not any(all(p in shelter_index_set for p in s) for s in frontier):
		instruction_count += 1
		next_frontier = []
		for s in frontier:
			for next_index in next_index_by_direction:
				n = tuple(next_index[p] for p in s)
				if n not in seen:
					seen.add(n)
					next_frontier.append(n)
		frontier = next_frontier
	return instruction_count


def broadcast_instruction_count(zone: str) -> int:
	g = [list(line) for line in zone.splitlines()]
	if len(coord_list_of(g, ROBOT)) >= CP_SAT_MIN_ROBOT_COUNT:
		return cp_sat_instruction_count(g)
	return joint_bfs_instruction_count(g)


def solve(data: str) -> tuple[int, int]:
	p1 = 1
	p2 = 1
	for zone in data.strip().split("\n\n"):
		p1 *= zone_instruction_count(zone)
		p2 *= broadcast_instruction_count(zone)

	return (p1, p2)


test = (
	(
		"""\
###################
#@#...#@....#@....#
#.#.#.#.###.#.#####
#...#.#.#.#.#.#...#
#.#####.#.#.#.#.#.#
#....S#...#S#...#S#
###################""",
		28,
		21,
	),
	(
		"""\
#########################
#@..#.#@....#@..#.#@....#
#.###.#.#####.#.#.#####.#
#.....#.#...#.#.#.#.#...#
#####.#.#.###.###.#.#.###
#....S#....S#....S#....S#
#########################""",
		36,
		16,
	),
	(
		"""\
#########################
#@..#...#@....#.#@......#
#.#.#.#.#.#####.#.#.#####
#.#...#.#.#.....#.#.....#
#.#######.#.###.#.#####.#
#...#...#.#...#.#.#...#.#
#.#.#.###.###.#.#.###.#.#
#.#....S#.....#S#...#..S#
#########################""",
		48,
		34,
	),
	(
		"""\
###################
#@#...#@....#@....#
#.#.#.#.###.#.#####
#...#.#.#.#.#.#...#
#.#####.#.#.#.#.#.#
#....S#...#S#...#S#
###################

#########################
#@..#.#@....#@..#.#@....#
#.###.#.#####.#.#.#####.#
#.....#.#...#.#.#.#.#...#
#####.#.#.###.###.#.#.###
#....S#....S#....S#....S#
#########################

#########################
#@..#...#@....#.#@......#
#.#.#.#.#.#####.#.#.#####
#.#...#.#.#.....#.#.....#
#.#######.#.###.#.#####.#
#...#...#.#...#.#.#...#.#
#.#.#.###.###.#.#.###.#.#
#.#....S#.....#S#...#..S#
#########################""",
		48384,
		11424,
	),
)
for data, expected_p1, expected_p2 in test:
	got_p1, got_p2 = solve(data)
	assert expected_p1 == got_p1, (
		f"part 1 test failed for:\n{data}\nexpected {expected_p1}, got {got_p1}"
	)
	assert expected_p2 == got_p2, (
		f"part 2 test failed for:\n{data}\nexpected {expected_p2}, got {got_p2}"
	)


sys.path.append("../..")
from get_data import get_data

p1, p2 = solve(get_data())
print(f"part 1:\t{p1}")
print(f"part 2:\t{p2}")
