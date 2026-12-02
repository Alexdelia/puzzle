#!/usr/bin/env python3

import sys

checkpoints = "roygbv"


def solve(data: str) -> tuple[int, int]:
	data = data.strip()

	d = 0
	i = 0

	for c in data:
		d += 1
		i = (i + 1) % len(checkpoints)
		while checkpoints[i] != c:
			d += 1
			i = (i + 1) % len(checkpoints)

	return (d, 0)


test = [
	("roygbv", (11, 0)),
	("vbgyor", (30, 0)),
	("vvvvvv", (35, 0)),
]
for input_str, expected in test:
	got = solve(input_str)
	assert expected[0] == got[0], (
		f"part 1 test failed for {input_str}: expected {expected[0]}, got {got[0]}"
	)
	assert expected[1] == got[1], (
		f"part 2 test failed for {input_str}: expected {expected[1]}, got {got[1]}"
	)


sys.path.append("../..")
from get_data import get_data

p1, p2 = solve(get_data())
print(f"part 1:\t{p1}")
print(f"part 2:\t{p2}")
