#!/usr/bin/env python3

import re
import sys
from typing import NamedTuple

import numpy as np


class Coord(NamedTuple):
	x: int
	y: int


class Equation(NamedTuple):
	coefficients: dict[str, int]
	constant: Coord


class System(NamedTuple):
	column: dict[str, int]
	matrix: np.ndarray
	constants: np.ndarray


is_at_re = re.compile(r"^(\w+) is at (-?\d+),(-?\d+)$")
is_from_re = re.compile(r"^(\w+) is ([+-]\d+),([+-]\d+) from (\w+)$")
is_between_re = re.compile(r"^(\w+) is between (\w+) and (\w+)$")

target_p1 = "SHOVEL"
target_p2 = "X"

integer_tolerance = 1e-6


def summed(*terms: tuple[str, int]) -> dict[str, int]:
	coefficients: dict[str, int] = {}
	for name, coefficient in terms:
		coefficients[name] = coefficients.get(name, 0) + coefficient
	return coefficients


def parse_equation(line: str) -> Equation:
	if m := is_at_re.match(line):
		name, x, y = m.groups()
		return Equation(summed((name, 1)), Coord(int(x), int(y)))

	if m := is_from_re.match(line):
		name, dx, dy, other = m.groups()
		return Equation(summed((name, 1), (other, -1)), Coord(int(dx), int(dy)))

	if m := is_between_re.match(line):
		name, a, b = m.groups()
		return Equation(summed((name, 2), (a, -1), (b, -1)), Coord(0, 0))

	raise ValueError(f"invalid line: {line}")


def build_system(data: str) -> System:
	equations = [parse_equation(line) for line in data.splitlines()]
	names = sorted({name for equation in equations for name in equation.coefficients})
	column = {name: index for index, name in enumerate(names)}

	matrix = np.zeros((len(equations), len(names)))
	constants = np.zeros((len(equations), 2))
	for row, equation in enumerate(equations):
		for name, coefficient in equation.coefficients.items():
			matrix[row, column[name]] += coefficient
		constants[row] = equation.constant

	return System(column, matrix, constants)


def is_determined(matrix: np.ndarray, index: int) -> bool:
	selector = np.zeros((1, matrix.shape[1]))
	selector[0, index] = 1
	with_selector = np.vstack([matrix, selector])
	return np.linalg.matrix_rank(with_selector) == np.linalg.matrix_rank(matrix)


def to_coord(value: np.ndarray) -> Coord:
	rounded = np.rint(value)
	if not np.allclose(value, rounded, rtol=0, atol=integer_tolerance):
		raise ValueError(f"non integer coordinate: {value}")
	return Coord(int(rounded[0]), int(rounded[1]))


def locate(system: System, solution: np.ndarray, target: str) -> Coord:
	if target not in system.column:
		raise ValueError(f"{target} not found in input")

	index = system.column[target]
	if not is_determined(system.matrix, index):
		raise ValueError(f"{target} is not determined by the input")

	return to_coord(solution[index])


def solve(data: str) -> tuple[Coord, Coord]:
	system = build_system(data)
	solution, *_ = np.linalg.lstsq(system.matrix, system.constants, rcond=None)

	return (
		locate(system, solution, target_p1),
		locate(system, solution, target_p2),
	)


def check(name: str, data: str, expected: tuple[Coord, Coord]) -> None:
	got = solve(data)
	assert expected[0] == got[0], (
		f"{name} part 1 failed: expected {expected[0]}, got {got[0]}"
	)
	assert expected[1] == got[1], (
		f"{name} part 2 failed: expected {expected[1]}, got {got[1]}"
	)


check(
	"sample",
	"""\
A is at 10606,13707
B is +17,-161 from A
C is -91,+60 from D
E is at 10379,13888
G is +0,-0 from H
SHOVEL is between F and C
F is at 9960,13817
D is between E and B
Y is +5,-3 from X
Y is between F and C
""",
	(Coord(10185, 13797), Coord(10180, 13800)),
)

check(
	"mutual between",
	"""\
A is at 0,0
B is at 30,60
P is between A and Q
Q is between P and B
SHOVEL is between P and Q
SHOVEL is +1,+2 from X
G is +0,-0 from H
""",
	(Coord(15, 30), Coord(14, 28)),
)


sys.path.append("../..")
from get_data import get_data

p1, p2 = solve(get_data())
print(f"part 1:\t{p1.x},{p1.y}")
print(f"part 2:\t{p2.x},{p2.y}")
