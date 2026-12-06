#!/usr/bin/env python3

import math
import sys
from collections import defaultdict
from collections.abc import Iterable


def build_graph(lines: Iterable[str]) -> dict[int, set[int]]:
	graph: dict[int, set[int]] = defaultdict(set)

	for line in lines:
		node_text, neighbour_text = line.split("-")
		node = int(node_text)
		for neighbour in map(int, neighbour_text.split(",")):
			graph[node].add(neighbour)
			graph[neighbour].add(node)

	return dict(graph)


def validate_degree(graph: dict[int, set[int]]) -> None:
	for node, neighbour_set in graph.items():
		if len(neighbour_set) not in (2, 3, 4):
			raise ValueError(
				f"node {node} has {len(neighbour_set)} edges, "
				"which is invalid for a grid."
			)


def place(candidate_set: set[int], unplaced: set[int], y: int, x: int) -> int:
	match = candidate_set & unplaced
	if not match:
		raise ValueError(f"no node found for ({y}, {x})")
	node = match.pop()
	unplaced.remove(node)
	return node


def build_grid(graph: dict[int, set[int]]) -> list[list[int]]:
	validate_degree(graph)

	size = math.isqrt(len(graph))
	corner_set = {
		node for node, neighbour_set in graph.items() if len(neighbour_set) == 2
	}
	border_set = {
		node for node, neighbour_set in graph.items() if len(neighbour_set) < 4
	}
	unplaced = set(graph)
	grid = [[-1] * size for _ in range(size)]

	grid[0][0] = place(corner_set, unplaced, 0, 0)
	for y in range(1, size):
		grid[y][0] = place(graph[grid[y - 1][0]] & border_set, unplaced, y, 0)
	for x in range(1, size):
		grid[0][x] = place(graph[grid[0][x - 1]] & border_set, unplaced, 0, x)

	for y in range(1, size):
		for x in range(1, size):
			top_neighbour_set = graph[grid[y - 1][x]]
			left_neighbour_set = graph[grid[y][x - 1]]
			grid[y][x] = place(top_neighbour_set & left_neighbour_set, unplaced, y, x)

	return grid


def solve_p1(data: str) -> int:
	grid = build_grid(build_graph(data.splitlines()))

	middle = len(grid) // 2
	return grid[middle][middle]


def all_grid_rot_and_flip(grid: list[list[int]]) -> list[list[list[int]]]:
	rotations = [grid]
	for _ in range(3):
		rotations.append(list(zip(*rotations[-1][::-1], strict=True)))

	flips = []
	for r in rotations:
		flips.append(r)
		flips.append(r[::-1])
		flips.append([row[::-1] for row in r])
		flips.append([list(reversed(col)) for col in zip(*r, strict=True)])

	return flips


def solve_p2(
	data: str,
	anchor: dict[int, tuple[int, int]],
	target_node: int,
) -> tuple[int, int]:
	graph = build_graph(data.splitlines())
	grid = build_grid(graph)

	for candidate in all_grid_rot_and_flip(grid):
		pos = {
			node: (y, x)
			for y, row in enumerate(candidate)
			for x, node in enumerate(row)
		}
		offset = anchor[1][0] - pos[1][0], anchor[1][1] - pos[1][1]
		if all(
			pos[node][0] + offset[0] == anchor[node][0]
			and pos[node][1] + offset[1] == anchor[node][1]
			for node in anchor
		):
			return pos[target_node][0] + offset[0], pos[target_node][1] + offset[1]

	raise ValueError("no valid grid orientation found")


test = """\
7-8
6-9,8
1-4,6
5-7,6,2
9-2,4
3-1
8-3
"""
got_graph = build_graph(test.splitlines())
expected_node = 9
expected_edge = 12
assert expected_node == len(got_graph), (
	f"build_graph test failed: expected {expected_node} nodes, got {len(got_graph)}"
)
got_edges = sum(len(v) for v in got_graph.values()) / 2
assert expected_edge == got_edges, (
	f"build_graph test failed: expected {expected_edge} edges, got {got_edges}"
)

p1_expected = 6
p1_got = solve_p1(test)
assert p1_expected == p1_got, (
	f"part 1 test failed: expected {p1_expected}, got {p1_got}"
)

test_anchor = {1: (11, 20), 2: (10, 22), 3: (12, 20)}
p2_expected = (12, 22)
p2_got = solve_p2(test, test_anchor, 7)
assert p2_expected == p2_got, (
	f"part 2 test failed: expected {p2_expected}, got {p2_got}"
)


sys.path.append("../..")
from get_data import get_data

p2_anchor = {1: (47, 30), 2: (29, 59), 3: (56, 35)}
p2_target_node = 2026

data = get_data()
p1, p2 = (solve_p1(data), solve_p2(data, p2_anchor, p2_target_node))
print(f"part 1:\t{p1}")
print(f"part 2:\t{p2[0]},{p2[1]}")
