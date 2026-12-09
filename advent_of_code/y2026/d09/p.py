#!/usr/bin/env python3

import sys
from typing import NamedTuple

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

opening_by_pipe = {
	top_bot_char: {UP, DOWN},
	left_right_char: {LEFT, RIGHT},
	right_bot_char: {RIGHT, DOWN},
	left_bot_char: {LEFT, DOWN},
	right_top_char: {RIGHT, UP},
	left_top_char: {LEFT, UP},
}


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
	return all(neighbor_allows(board, c, d, pipe) for d in (UP, DOWN, LEFT, RIGHT))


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

	return (p1, 0)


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

test = (
	(
		"""\
F-7
|#|
L-J""",
		50104,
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
	),
)
for data, expected in test:
	got_p1, _ = solve(data)
	assert expected == got_p1, (
		f"test failed for:\n{data}\nexpected {expected}, got {got_p1}"
	)


sys.path.append("../..")
from get_data import get_data

p1, p2 = solve(get_data())
print(f"part 1:\t{p1}")
print(f"part 2:\t{p2}")
