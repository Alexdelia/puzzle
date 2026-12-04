#!/usr/bin/env python3

import sys


def solve_barcode(barcode: str) -> int:
	for size in range(1, len(barcode) + 1):
		for index in range(size):
			slot = None
			for i in range(index, len(barcode), size):
				if barcode[i] == "?":
					continue

				if slot is None:
					slot = barcode[i]
				elif slot != barcode[i]:
					break
			else:
				continue
			break
		else:
			return size

	raise ValueError(f"no instruction found for barcode {barcode}")


def solve(data: str) -> tuple[int, int]:
	lines = data.splitlines()

	p1 = 0
	for line in lines:
		p1 += solve_barcode(line)

	final_boss_barcode = data.replace("\n", "")
	p2 = solve_barcode(final_boss_barcode)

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
	got = solve_barcode(barcode)
	assert len(expected) == got, (
		f"solve_barcode test failed for {barcode}: "
		f"expected len({expected}) == {len(expected)}, got {got}"
	)

test_p1 = """\
rgbrgbrgbr
?rv
o??v???y
??bg?v??
??b?????
???
"""
expected_p1 = 16
got_p1, _ = solve(test_p1)
assert expected_p1 == got_p1, (
	f"part 1 test failed: expected {expected_p1}, got {got_p1}"
)

test_p2 = """\
rro??
?g
?g???
??r?????
??g?
??
yy?v?o
???v
b?g??
?y??v?or
????r?o
??
?????
?r??v?r
"""
expected_p2 = 16
_, got_p2 = solve(test_p2)
assert expected_p2 == got_p2, (
	f"part 2 test failed: expected {expected_p2}, got {got_p2}"
)


sys.path.append("../..")
from get_data import get_data

p1, p2 = solve(get_data())
print(f"part 1:\t{p1}")
print(f"part 2:\t{p2}")
