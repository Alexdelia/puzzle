#!/usr/bin/env python3

import itertools
import sys

from tqdm import tqdm

color = "roygbv"


def is_instruction_match_barcode(barcode: str, instruction: str) -> bool:
	size = len(barcode)
	instruction_size = len(instruction)

	for i in range(size):
		if barcode[i] != "?" and barcode[i] != instruction[i % instruction_size]:
			return False

	return True


def smallest_instruction(barcode: str) -> str:
	size = len(barcode)

	for perm in tqdm(
		itertools.chain.from_iterable(
			itertools.product(color, repeat=k) for k in range(1, size + 1)
		),
		total=sum(len(color) ** k for k in range(1, size + 1)),
	):
		instruction = "".join(perm)
		if is_instruction_match_barcode(barcode, instruction):
			return instruction

	raise ValueError(f"no instruction found for barcode {barcode}")


def solve(data: str) -> tuple[int, int]:
	lines = data.splitlines()

	p1 = 0
	for line in lines:
		p1 += len(smallest_instruction(line))

	final_boss_barcode = data.replace("\n", "")
	p2 = len(smallest_instruction(final_boss_barcode))

	return (p1, p2)


test_smallest_instruction = (
	("rgbrgbrgbr", "rgb"),
	("?rv", "vr"),
	# ("o??v???y", "ovyvo"),
	("o??v???y", "oryvr"),
	# ("??bg?v??", "bvbg"),
	("??bg?v??", "rvbg"),
	("??b?????", "b"),
	("???", "r"),
	(
		"rro???g?g?????r???????g???yy?v?o???vb?g???y??v?or????r?o????????r??v?r",
		"rrovbrgogryybvro",
	),
)
for barcode, expected in test_smallest_instruction:
	got = smallest_instruction(barcode)
	assert expected == got, (
		f"smallest_instruction test failed for {barcode}: "
		f"expected len({expected}) == {len(expected)}, got len({got}) == {len(got)}"
	)

test = """\
rgbrgbrgbr
?rv
o??v???y
??bg?v??
??b?????
???
"""
expected = (16, 16)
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
