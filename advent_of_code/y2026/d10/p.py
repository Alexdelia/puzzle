#!/usr/bin/env python3

import sys
from collections import deque
from typing import NamedTuple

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


def solve(data: str) -> tuple[int, int]:
	p1 = 1
	for zone in data.strip().split("\n\n"):
		p1 *= zone_instruction_count(zone)

	return (p1, 0)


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
	),
)
for data, expected_p1 in test:
	got_p1, _ = solve(data)
	assert expected_p1 == got_p1, (
		f"part 1 test failed for:\n{data}\nexpected {expected_p1}, got {got_p1}"
	)


sys.path.append("../..")
from get_data import get_data

p1, p2 = solve(get_data())
print(f"part 1:\t{p1}")
print(f"part 2:\t{p2}")
