#!/usr/bin/env python3

import sys


def solve(data: str) -> tuple[str, int]:
	lines = data.splitlines()

	seed = lines[0].split(": ")[1]
	password_start = int(lines[1].split(": ")[1])
	password_length = int(lines[2].split(": ")[1])

	i = 0
	while len(seed) < password_start + password_length:
		substring = seed[i : i + i + 1]
		seed += substring[::-1]

		i += 1

	p1 = seed[password_start - 1 : password_start - 1 + password_length]

	return (p1, 0)


test = """\
Seed: abcde
Password start: 60
Password length: 8
"""
expected = ("dceacbed", 0)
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
