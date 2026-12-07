#!/usr/bin/env python3

import re
import sys
from typing import NamedTuple


class Coord(NamedTuple):
	x: int
	y: int


is_at_re = re.compile(r"^(\w+) is at (-?\d+),(-?\d+)$")
is_from_re = re.compile(r"^(\w+) is ([+-]\d+),([+-]\d+) from (\w+)$")
is_between_re = re.compile(r"^(\w+) is between (\w+) and (\w+)$")

target = "SHOVEL"


def resolve(data: str) -> dict[str, Coord]:  # noqa: C901
	lines = data.splitlines()

	known: dict[str, Coord] = {}
	unknown_from: dict[str, tuple[Coord, str]] = {}
	unknown_between: dict[str, tuple[str, str]] = {}

	def resolve_from(name: str, by: Coord, to: str) -> Coord | None:
		if to in known:
			known[name] = Coord(known[to].x + by.x, known[to].y + by.y)
			if name in unknown_from:
				unknown_from.pop(name)
			return known[name]
		return None

	def resolve_between(name: str, a: str, b: str) -> Coord | None:
		if a in known and b in known:
			known[name] = Coord(
				(known[a].x + known[b].x) // 2, (known[a].y + known[b].y) // 2
			)
			if name in unknown_between:
				unknown_between.pop(name)
			return known[name]
		return None

	for line in lines:
		if m := is_at_re.match(line):
			name, x, y = m.groups()
			known[name] = Coord(int(x), int(y))

		elif m := is_from_re.match(line):
			name, dx, dy, other = m.groups()
			by = Coord(int(dx), int(dy))

			if resolve_from(name, by, other) is None:
				unknown_from[name] = (by, other)

		elif m := is_between_re.match(line):
			name, a, b = m.groups()

			if resolve_between(name, a, b) is None:
				unknown_between[name] = (a, b)

		else:
			raise ValueError(f"invalid line: {line}")

	while unknown_from or unknown_between:
		known_size = len(known)

		for unknown_name, (by, other) in list(unknown_from.items()):
			resolve_from(unknown_name, by, other)

		for unknown_name, (a, b) in list(unknown_between.items()):
			resolve_between(unknown_name, a, b)

		if len(known) == known_size:
			print("could not resolve all coordinates")
			break

	return known


def solve(data: str) -> tuple[Coord, int]:
	known = resolve(data)

	if target not in known:
		raise ValueError(f"{target} not found in known coordinates")

	return (known[target], 0)


test = """\
A is at 10606,13707
B is +17,-161 from A
C is -91,+60 from D
E is at 10379,13888
G is +0,-0 from H
SHOVEL is between F and C
F is at 9960,13817
D is between E and B
"""
expected = (Coord(10185, 13797), 0)
got = solve(test)
assert expected[0] == got[0], (
	f"part 1 test failed: expected {expected[0]}, got {got[0]}"
)
assert expected[1] == got[1], (
	f"part 2 test failed: expected {expected[1]}, got {got[1]}"
)


sys.path.append("../..")
from get_data import get_data

p1, p2 = solve(get_data())
print(f"part 1:\t{p1.x},{p1.y}")
print(f"part 2:\t{p2}")
