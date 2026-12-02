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


cc_dist = compute_cc_dist()


def compute_ordered_best_cc_dist() -> dict[str, list[tuple[str, int]]]:
	ordered_best_cc_dist = {}
	for c1 in checkpoints:
		ordered_best_cc_dist[c1] = sorted(
			[(c2, cc_dist[c1][c2]) for c2 in checkpoints],
			key=lambda x: x[1],
			reverse=True,
		)
	return ordered_best_cc_dist


ordered_best_cc_dist = compute_ordered_best_cc_dist()


def solve(data: str) -> tuple[int, int]:
	data = data.strip()

	p1 = 0
	p1_data = "r" + data
	for i in range(len(p1_data) - 1):
		p1 += cc_dist[p1_data[i]][p1_data[i + 1]]

	p2 = 0
	p2_data = "r"
	while data:
		last_c = p2_data[-1]
		for c, d in ordered_best_cc_dist[last_c]:
			if c in data:
				p2_data += c
				p2 += d
				data = data.replace(c, "", 1)
				break

	return (p1, p2)


p1_test = [
	("roygbv", 11),
	("vbgyor", 30),
	("vvvvvv", 35),
]
for input_str, expected in p1_test:
	got_p1, _ = solve(input_str)
	assert expected == got_p1, (
		f"part 1 test failed for {input_str}: expected {expected}, got {got_p1}"
	)

p2_test = [
	("rybryb", 32),
	("vrvbvg", 33),
	("groovyyoyo", 55),
	("roygbvroygbvroygbv", 103),
]
for input_str, expected in p2_test:
	_, got_p2 = solve(input_str)
	assert expected == got_p2, (
		f"part 2 test failed for {input_str}: expected {expected}, got {got_p2}"
	)


sys.path.append("../..")
from get_data import get_data

p1, p2 = solve(get_data())
print(f"part 1:\t{p1}")
print(f"part 2:\t{p2}")
