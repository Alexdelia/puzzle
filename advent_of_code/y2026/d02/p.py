#!/usr/bin/env python3

import sys

checkpoints = "roygbv"


def compute_cc_dist() -> dict[str, dict[str, int]]:
	cc_dist = {}
	for i, c1 in enumerate(checkpoints):
		cc_dist[c1] = {}
		for j, c2 in enumerate(checkpoints):
			if i == j:
				cc_dist[c1][c2] = len(checkpoints)
			elif j > i:
				cc_dist[c1][c2] = j - i
			else:
				cc_dist[c1][c2] = len(checkpoints) - (i - j)
	return cc_dist


def solve(data: str) -> tuple[int, int]:
	data = data.strip()

	cc_dist = compute_cc_dist()

	d = 0
	data = "r" + data
	for i in range(len(data) - 1):
		d += cc_dist[data[i]][data[i + 1]]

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
