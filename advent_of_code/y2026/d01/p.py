#!/usr/bin/env python3

import math
import sys

sys.path.append("../..")
from get_data import get_data

DATA: str = get_data()

lines = DATA.splitlines()

DIAL_SIZE = 100


def parse(lines: list[str]) -> list[int]:
	return [int(line) for line in lines]


def three_most_common(num_list: list[int]) -> tuple[int, int, int]:
	c: dict[int, int] = {}

	for n in num_list:
		if n not in c:
			c[n] = 0
		c[n] += 1

	s = sorted(c.items(), key=lambda x: (-x[1], x[0]))[:3]

	return (s[0][0], s[1][0], s[2][0])


def three_least_common(num_list: list[int]) -> tuple[int, int, int]:
	c: dict[int, int] = {}

	for n in num_list:
		if n not in c:
			c[n] = 0
		c[n] += 1

	s = sorted(c.items(), key=lambda x: (x[1], x[0]))[:3]

	return (s[0][0], s[1][0], s[2][0])


def solve(lines: list[str]) -> tuple[int, int]:
	num_list = parse(lines)

	p1 = math.prod(three_most_common(num_list))
	p2 = math.prod(three_least_common(num_list))

	return (p1, p2)


test_lines = [
	"57",
	"57",
	"55",
	"57",
	"76",
	"78",
	"57",
	"45",
	"43",
	"78",
	"43",
	"76",
	"43",
	"78",
	"57",
	"45",
	"57",
	"76",
	"43",
	"43",
	"76",
]

three_most_common_expected = (76, 57, 43)
three_most_common_got = three_most_common(parse(test_lines))
assert sorted(three_most_common_expected) == sorted(three_most_common_got), (
	f"three_most_common test failed: expected {three_most_common_expected}"
	f" got {three_most_common_got}"
)

three_least_common_expected = (45, 78, 55)
three_least_common_got = three_least_common(parse(test_lines))
assert sorted(three_least_common_expected) == sorted(three_least_common_got), (
	f"three_least_common test failed: expected {three_least_common_expected}"
	f" got {three_least_common_got}"
)

expected = (186276, 193050)
got = solve(test_lines)
assert expected[0] == got[0], (
	f"part 1 test failed: expected {expected[0]}, got {got[0]}"
)
assert expected[1] == got[1], (
	f"part 2 test failed: expected {expected[1]}, got {got[1]}"
)


p1, p2 = solve(lines)
print(f"part 1:\t{p1}")
print(f"part 2:\t{p2}")
