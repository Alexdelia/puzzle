#!/usr/bin/env python3

import re
import sys

OP_RE = re.compile(
	r"acc\s*=\s*(acc|[+-]?\d+)\s*([+-])\s*(acc|[+-]?\d+)\s*(if\s*acc\s*[<>]=?\s*-?\d+)?"
)
COND_RE = re.compile(r"if\s*acc\s*([<>]=?)\s*(-?\d+)")

ACC_START = 2026


def check_cond(acc: int, cond: str) -> bool:
	cond_match = COND_RE.match(cond)
	if not cond_match:
		raise ValueError(f"Invalid condition: {cond}")
	cond_op, cond_val = cond_match.groups()
	cond_val = int(cond_val)

	match cond_op:
		case "<":
			return acc < cond_val
		case "<=":
			return acc <= cond_val
		case ">":
			return acc > cond_val
		case ">=":
			return acc >= cond_val
	raise ValueError(f"Invalid condition operator: {cond_op}")


def exec_op(acc: int, op: str) -> int:
	match = OP_RE.fullmatch(op)
	if not match:
		raise ValueError(f"Invalid operation: {op}")

	a, sign, b, cond = match.groups()
	a = acc if a == "acc" else int(a)
	b = acc if b == "acc" else int(b)

	if cond and not check_cond(acc, cond):
		return acc

	match sign:
		case "+":
			acc = a + b
		case "-":
			acc = a - b
		case _:
			raise ValueError(f"Invalid operator: {sign}")

	return acc


def solve(data: str) -> tuple[int, int]:
	lines = data.splitlines()

	acc = ACC_START
	for line in lines:
		acc = exec_op(acc, line)

	return (acc, 0)


test_exec_op = [
	(11, "acc = acc + -3", 8),
	(8, "acc = 93 - acc", 85),
	(90, "acc = acc + 10 if acc < 100", 100),
	(100, "acc = acc + 10 if acc < 100", 100),
	(0, "acc = acc + 10 if acc < -5", 0),
	(-10, "acc = acc + 10 if acc < -5", 0),
]
for acc, op, expected in test_exec_op:
	got = exec_op(acc, op)
	assert expected == got, (
		f"exec_op test failed: acc={acc}, op={op}, expected {expected}, got {got}"
	)


test = """\
acc = acc + 48 if acc < 460
acc = 1538 - acc
acc = 2109 - acc if acc > 1055
acc = acc + 513
acc = acc + -8 if acc > 1554
acc = 3937 - acc
acc = 4773 - acc if acc > 2385
acc = acc + 1 if acc > 2380
acc = 4765 - acc if acc < 2382
acc = acc + -1 if acc < 2384
acc = 4769 - acc if acc < 2385
acc = acc + -359
"""
expected = (3545, 0)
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
