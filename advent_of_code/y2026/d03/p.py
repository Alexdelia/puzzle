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

	p2 = 0
	for size in range(2, min(len(m), len(m[0])) + 1):
		for y in range(len(m) - size + 1):
			for x in range(len(m[0]) - size + 1):
				for i in range(size - 1):
					if (
						m[y][x + i]
						and m[y + i][x + size - 1]
						and m[y + size - 1 - i][x]
						and m[y + size - 1][x + size - 1 - i]
					):
						p2 += 1

	return (p1, p2)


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

p2_test_list = (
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
.#...
....#
.....
#....
...#.""",
		1,
	),
	(
		"""\
..#..
.....
#...#
.....
..#..""",
		1,
	),
	(
		"""\
....#..
.......
#......
.......
......#
.......
..#....""",
		1,
	),
	(
		"""\
#..#..#
.......
.......
#..#..#
.......
.......
#..#..#""",
		6,
	),
	(
		"""\
..#....
....#..
.#....#
...#...
#....#.
..#....
....#..""",
		6,
	),
	(
		"""\
#.###
.##.#
##.##
.#.#.
.##.#""",
		5,
	),
	(
		"""\
#######
#######
#######
#######
#######
#######
#######""",
		196,
	),
)
for test, expected in p2_test_list:
	got = solve(test)
	assert expected == got[1], (
		f"part 2 test failed for\n{test}\nexpected {expected}, got {got[1]}"
	)


sys.path.append("../..")
from get_data import get_data

p1, p2 = solve(get_data())
print(f"part 1:\t{p1}")
print(f"part 2:\t{p2}")
