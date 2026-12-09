#!/usr/bin/env python3

import sys
from typing import NamedTuple

from ortools.sat.python import cp_model

obstacle_char = "#"
expected_wire_char = "."
top_bot_char = "|"
left_right_char = "-"
right_bot_char = "F"
left_bot_char = "7"
right_top_char = "L"
left_top_char = "J"

duration_by_pipe = {
	top_bot_char: 2,
	left_right_char: 3,
	right_bot_char: 5,
	left_bot_char: 7,
	right_top_char: 11,
	left_top_char: 13,
}


Board = list[list[str]]


class Coord(NamedTuple):
	x: int
	y: int


UP = Coord(0, -1)
DOWN = Coord(0, 1)
LEFT = Coord(-1, 0)
RIGHT = Coord(1, 0)
direction_list = (UP, DOWN, LEFT, RIGHT)

opening_by_pipe = {
	top_bot_char: {UP, DOWN},
	left_right_char: {LEFT, RIGHT},
	right_bot_char: {RIGHT, DOWN},
	left_bot_char: {LEFT, DOWN},
	right_top_char: {RIGHT, UP},
	left_top_char: {LEFT, UP},
}
pipe_by_opening = {frozenset(d_set): pipe for pipe, d_set in opening_by_pipe.items()}

EdgeBySide = dict[tuple[Coord, Coord], cp_model.LinearExpr]


def out_of_bound(board: Board, c: Coord) -> bool:
	return c.y < 0 or c.y >= len(board) or c.x < 0 or c.x >= len(board[0])


def opposite(d: Coord) -> Coord:
	return Coord(-d.x, -d.y)


def step(c: Coord, d: Coord) -> Coord:
	return Coord(c.x + d.x, c.y + d.y)


def neighbor_allows(board: Board, c: Coord, d: Coord, pipe: str) -> bool:
	n = step(c, d)
	opens = d in opening_by_pipe[pipe]
	if out_of_bound(board, n) or board[n.y][n.x] == obstacle_char:
		return not opens
	neighbor = board[n.y][n.x]
	if neighbor == expected_wire_char:
		return True
	return opens == (opposite(d) in opening_by_pipe[neighbor])


def fits(board: Board, c: Coord, pipe: str) -> bool:
	return all(neighbor_allows(board, c, d, pipe) for d in direction_list)


def must_connect(board: Board, c: Coord) -> str | None:
	candidate_list = [pipe for pipe in opening_by_pipe if fits(board, c, pipe)]
	if len(candidate_list) != 1:
		return None
	return candidate_list[0]


def recover_board(data: str) -> Board:
	lines = data.splitlines()
	board = [list(line) for line in lines]

	changed = True
	while changed:
		changed = False

		for y in range(len(board)):
			for x in range(len(board[0])):
				c = Coord(x, y)
				if board[y][x] == expected_wire_char and (
					pipe := must_connect(board, c)
				):
					board[y][x] = pipe
					changed = True

	return board


def trace_coord_list(board: Board) -> list[Coord]:
	return [
		Coord(x, y)
		for y, row in enumerate(board)
		for x, cell in enumerate(row)
		if cell != obstacle_char
	]


def add_single_loop(
	model: cp_model.CpModel, node_by_coord: dict[Coord, int]
) -> EdgeBySide:
	arc_list = []
	edge_by_side: EdgeBySide = {}
	for c, i in node_by_coord.items():
		for d in (RIGHT, DOWN):
			n = step(c, d)
			if n not in node_by_coord:
				continue
			j = node_by_coord[n]
			forward = model.NewBoolVar(f"{c}>{n}")
			backward = model.NewBoolVar(f"{n}>{c}")
			arc_list += [(i, j, forward), (j, i, backward)]
			edge_by_side[c, d] = edge_by_side[n, opposite(d)] = forward + backward
	model.AddCircuit(arc_list)
	return edge_by_side


def add_known_pipe(
	model: cp_model.CpModel, board: Board, edge_by_side: EdgeBySide
) -> None:
	for (c, d), edge in edge_by_side.items():
		pipe = board[c.y][c.x]
		if pipe in opening_by_pipe:
			model.Add(edge == int(d in opening_by_pipe[pipe]))


def solved_pipe(solver: cp_model.CpSolver, edge_by_side: EdgeBySide, c: Coord) -> str:
	open_direction_set = frozenset(
		d
		for d in direction_list
		if (c, d) in edge_by_side and solver.Value(edge_by_side[c, d])
	)
	return pipe_by_opening[open_direction_set]


def fully_connect_board(board: Board) -> Board:
	model = cp_model.CpModel()
	node_by_coord = {c: i for i, c in enumerate(trace_coord_list(board))}
	edge_by_side = add_single_loop(model, node_by_coord)
	add_known_pipe(model, board, edge_by_side)

	solver = cp_model.CpSolver()
	if solver.Solve(model) not in (cp_model.OPTIMAL, cp_model.FEASIBLE):
		raise ValueError("no single loop fits the board")

	return [
		[
			cell
			if cell == obstacle_char
			else solved_pipe(solver, edge_by_side, Coord(x, y))
			for x, cell in enumerate(row)
		]
		for y, row in enumerate(board)
	]


def tile_position_factor(c: Coord) -> int:
	return 1 + c.y + 1000 * c.x


def board_duration(board: Board) -> int:
	duration = 0
	for y in range(len(board)):
		for x in range(len(board[0])):
			pipe = board[y][x]
			if pipe in duration_by_pipe:
				duration += duration_by_pipe[pipe] * tile_position_factor(Coord(x, y))
	return duration


def solve(data: str) -> tuple[int, int]:
	board = recover_board(data)
	p1 = board_duration(board)
	p2 = board_duration(fully_connect_board(board))

	return (p1, p2)


test_recover_board = """\
..........
.|.F..|...
..|....-..
...L.F-..J
L...#...-.
.....-...|
..7#L..|..
|.........
..||..-.-.
.........."""
expected_recover_board = """\
F7F-.....7
|||F..|L..
..||FJL-..
...LJF-..J
L..7#L..-7
F..JF-.F7|
|F7#L..|||
|||F...JLJ
||||..---7
LJLJL----J"""
raw_got = recover_board(test_recover_board)
got = "\n".join("".join(row) for row in raw_got)
assert got == expected_recover_board, (
	f"recover_board test failed\nexpected:\n{expected_recover_board}\ngot:\n{got}"
)

test_fully_connect_board = (
	(
		"""\
F-7#F7
L.....
F..JF.
L..7..
F.....
L-J#LJ""",
		"""\
F-7#F7
L7|FJ|
FJLJFJ
L7F7L7
FJ|L7|
L-J#LJ""",
	),
	(
		expected_recover_board,
		"""\
F7F-7F7F-7
|||FJ||L7|
||||FJL-J|
|LJLJF---J
L--7#L---7
F--JF-7F7|
|F7#L7||||
|||F7|LJLJ
|||||L---7
LJLJL----J""",
	),
)
for data, expected in test_fully_connect_board:
	raw_got = fully_connect_board([list(line) for line in data.splitlines()])
	got = "\n".join("".join(row) for row in raw_got)
	assert got == expected, (
		f"fully_connect_board test failed for:\n{data}\n"
		f"expected:\n{expected}\ngot:\n{got}"
	)

test = (
	(
		"""\
F-7
|#|
L-J""",
		50104,
		50104,
	),
	(
		"""\
...#..
......
F...F.
L..7..
......
...#..""",
		290521,
		662985,
	),
	(
		"""\
..........
.|.F..|...
..|....-..
...L.F-..J
L...#...-.
.....-...|
..7#L..|..
|.........
..||..-.-.
..........""",
		1853455,
		2663193,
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
