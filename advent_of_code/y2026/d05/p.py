#!/usr/bin/env python3

import itertools
import re
import sys

op_append = re.compile(r"\[(\d+)\]")
op_mult = re.compile(r"\[\*(\d+)\]")
op_div = re.compile(r"\[\/(\d+)\]")
op_replace = re.compile(r"\[(\d+)->(\d+)\]")
op_oct = re.compile(r"\[oct\]")
op_bksp = re.compile(r"\[bksp\]")

max_button_press = 3


def execute_op(n: int, op: str) -> int:
	if m := op_append.match(op):
		return n * 10 + int(m.group(1))
	if m := op_mult.match(op):
		return n * int(m.group(1))
	if m := op_div.match(op):
		return n // int(m.group(1))
	if m := op_replace.match(op):
		return int(str(n).replace(m.group(1), m.group(2)))
	if m := op_oct.match(op):
		return int(f"{n:o}")
	if m := op_bksp.match(op):
		return n // 10

	raise ValueError(f"unknown operation: {op}")


def execute_microwave_op(n: int, op: str) -> int:
	new = execute_op(n, op)
	if new < 0 or new > 9999:
		return n
	return new


def solve(data: str) -> tuple[int, int]:
	op_list = data.split()

	p1_set: set[int] = set()

	for size in range(1, max_button_press + 1):
		for perm in itertools.product(op_list, repeat=size):
			n = 0
			for op in perm:
				n = execute_microwave_op(n, op)
			p1_set.add(n)

	p1 = sum(p1_set)

	p2_queue = [0]
	p2_seen: set[int] = set()
	while p2_queue:
		n = p2_queue.pop(0)
		for op in op_list:
			new = execute_microwave_op(n, op)
			if new not in p2_seen:
				p2_seen.add(new)
				p2_queue.append(new)

	p2 = sum(p2_seen)

	return (p1, p2)


test_execute_op = [
	(0, "[3]", 3),
	(3, "[3]", 33),
	(0, "[*11]", 0),
	(123, "[*11]", 1353),
	(118, "[/7]", 16),
	(16, "[/7]", 2),
	(101, "[1->8]", 808),
	(0, "[0->8]", 8),
	(123, "[oct]", 173),
	(173, "[oct]", 255),
	(26, "[bksp]", 2),
	(2, "[bksp]", 0),
]
for n, op, expected in test_execute_op:
	got = execute_op(n, op)
	assert expected == got, (
		f"execute_op({n}, {op}) failed: expected {expected}, got {got}"
	)

test = """\
[9] [*9] [/2] [1->9] [oct] [bksp]
"""
expected = (4268, 35332647)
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
