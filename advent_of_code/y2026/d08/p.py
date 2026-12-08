#!/usr/bin/env python3

import sys
from math import isqrt

p2_offset = 100000000000000


def char_at(seed: str, p: int) -> str:
	if p < len(seed):
		return seed[p]

	m = p - len(seed)
	k = (isqrt(8 * m + 1) - 1) // 2
	o = m - k * (k + 1) // 2

	return char_at(seed, 2 * k - o)


def solve(data: str) -> tuple[str, str]:
	lines = data.splitlines()

	seed = lines[0].split(": ")[1]
	password_start = int(lines[1].split(": ")[1])
	password_length = int(lines[2].split(": ")[1])

	p1 = "".join(char_at(seed, password_start - 1 + i) for i in range(password_length))
	p2 = "".join(
		char_at(seed, password_start + p2_offset - 1 + i)
		for i in range(password_length)
	)

	return (p1, p2)


test = """\
Seed: abcde
Password start: 60
Password length: 8
"""
expected = ("dceacbed", "edebcaac")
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
print(f"part 1:\t{p1}")
print(f"part 2:\t{p2}")
