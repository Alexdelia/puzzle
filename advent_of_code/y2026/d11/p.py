#!/usr/bin/env python3

import re
import sys

OP_RE = re.compile(
	r"acc\s*=\s*(acc|[+-]?\d+)\s*([+-])\s*(acc|[+-]?\d+)\s*(if\s*acc\s*[<>]=?\s*-?\d+)?"
)
COND_RE = re.compile(r"if\s*acc\s*([<>]=?)\s*(-?\d+)")

ITEM_NUMBER = 2026
UNBOUNDED = 1 << 256

Interval = tuple[int, int]
WHOLE_LINE: Interval = (-UNBOUNDED, UNBOUNDED)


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


def cond_interval(cond: str) -> Interval:
	cond_match = COND_RE.match(cond)
	if not cond_match:
		raise ValueError(f"Invalid condition: {cond}")
	cond_op, cond_val = cond_match.groups()
	cond_val = int(cond_val)

	match cond_op:
		case "<":
			return (-UNBOUNDED, cond_val - 1)
		case "<=":
			return (-UNBOUNDED, cond_val)
		case ">":
			return (cond_val + 1, UNBOUNDED)
		case ">=":
			return (cond_val, UNBOUNDED)
	raise ValueError(f"Invalid condition operator: {cond_op}")


def intersect(a: Interval, b: Interval) -> Interval | None:
	low, high = max(a[0], b[0]), min(a[1], b[1])
	return (low, high) if low <= high else None


def complement(interval: Interval) -> list[Interval]:
	low, high = interval
	part_list = [(-UNBOUNDED, low - 1), (high + 1, UNBOUNDED)]
	return [part for part in part_list if part[0] <= part[1]]


def merge(interval_list: list[Interval]) -> list[Interval]:
	merged: list[Interval] = []
	for low, high in sorted(interval_list):
		if merged and low <= merged[-1][1] + 1:
			merged[-1] = (merged[-1][0], max(merged[-1][1], high))
		else:
			merged.append((low, high))
	return merged


def operand_form(operand: str) -> tuple[int, int]:
	return (1, 0) if operand == "acc" else (0, int(operand))


def linear_form(a: str, sign: str, b: str) -> tuple[int, int]:
	a_slope, a_offset = operand_form(a)
	b_slope, b_offset = operand_form(b)
	match sign:
		case "+":
			return (a_slope + b_slope, a_offset + b_offset)
		case "-":
			return (a_slope - b_slope, a_offset - b_offset)
	raise ValueError(f"Invalid operator: {sign}")


def inverse_image(interval: Interval, slope: int, offset: int) -> Interval:
	low, high = interval
	match slope:
		case 1:
			return (low - offset, high - offset)
		case -1:
			return (offset - high, offset - low)
	raise NotImplementedError(f"non invertible slope: {slope}")


def preimage(interval: Interval, op: str) -> list[Interval]:
	match = OP_RE.fullmatch(op)
	if not match:
		raise ValueError(f"Invalid operation: {op}")

	a, sign, b, cond = match.groups()
	applied = cond_interval(cond) if cond else WHOLE_LINE
	skipped = complement(applied) if cond else []

	part_list = [intersect(interval, part) for part in skipped]
	inverse = inverse_image(interval, *linear_form(a, sign, b))
	part_list.append(intersect(inverse, applied))
	return [part for part in part_list if part]


def count_location_list(lines: list[str], item_number: int) -> int:
	interval_list = [(item_number, item_number)]
	for line in reversed(lines):
		interval_list = merge(
			[part for interval in interval_list for part in preimage(interval, line)]
		)

	if any(abs(bound) >= UNBOUNDED for interval in interval_list for bound in interval):
		raise ValueError("infinitely many locations produce the item number")
	return sum(high - low + 1 for low, high in interval_list)


def solve(data: str) -> tuple[int, int]:
	lines = data.splitlines()

	acc = ITEM_NUMBER
	for line in lines:
		acc = exec_op(acc, line)

	return (acc, count_location_list(lines, ITEM_NUMBER))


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
expected = (3545, 40)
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
