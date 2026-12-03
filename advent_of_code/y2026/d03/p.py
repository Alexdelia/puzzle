#!/usr/bin/env python3

import sys


def build_matrix(data: str) -> list[list[bool]]:
	return [[c == "#" for c in line] for line in data.splitlines()]


def solve(data: str) -> tuple[int, int]:
	m = build_matrix(data)

	p1 = 0

	for size in range(2, min(len(m), len(m[0])) + 1):
		for y in range(len(m) - size + 1):
			for x in range(len(m[0]) - size + 1):
				if (
					m[y][x]
					and m[y][x + size - 1]
					and m[y + size - 1][x]
					and m[y + size - 1][x + size - 1]
				):
					p1 += 1

	return (p1, 0)


p1_test_list = (
	(
		"""\
#...#
.....
.....
.....
#...#""",
		1,
	),
	(
		"""\
.#..#
.....
.....
.#..#
.....""",
		1,
	),
	(
		"""\
.....
.....
.##..
.##..
.....""",
		1,
	),
	(
		"""\
#.###
.##.#
##.##
.#.#.
.##.#""",
		1,
	),
	(
		"""\
#..#
.##.
.##.
#..#""",
		2,
	),
	(
		"""\
#...#
.....
..#.#
.....
#.#.#""",
		2,
	),
	(
		"""\
#...#..
.......
..#...#
.......
#...#..
.......
..#...#""",
		2,
	),
	(
		"""\
.##..
.##.#
.....
#.##.
..##.""",
		2,
	),
	(
		"""\
#.#.#
.....
#.#.#
.....
#.#.#""",
		5,
	),
	(
		"""\
#####
#####
#####
#####
#####""",
		30,
	),
)
for test, expected in p1_test_list:
	got = solve(test)
	assert expected == got[0], (
		f"part 1 test failed for\n{test}\nexpected {expected}, got {got[0]}"
	)


sys.path.append("../..")
from get_data import get_data

p1, p2 = solve(get_data())
print(f"part 1:\t{p1}")
print(f"part 2:\t{p2}")
