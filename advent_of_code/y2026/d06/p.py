#!/usr/bin/env python3

import math
import sys
from collections import defaultdict


def build_graph(lines: list[str]) -> dict[int, set[int]]:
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
				f"node {node} has {len(neighbour_set)} edges, which is invalid for a grid."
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


def solve(data: str) -> tuple[int, int]:
	grid = build_grid(build_graph(data.splitlines()))

	middle = len(grid) // 2
	p1 = grid[middle][middle]

	return (p1, 0)


test_build_graph = """\
7-8
6-9,8
1-4,6
5-7,6,2
9-2,4
3-1
8-3"""
got_graph = build_graph(test_build_graph.splitlines())
expected_node = 9
expected_edge = 12
assert expected_node == len(got_graph), (
	f"build_graph test failed: expected {expected_node} nodes, got {len(got_graph)}"
)
got_edges = sum(len(v) for v in got_graph.values()) / 2
assert expected_edge == got_edges, (
	f"build_graph test failed: expected {expected_edge} edges, got {got_edges}"
)

test = """\
7-8
6-9,8
1-4,6
5-7,6,2
9-2,4
3-1
8-3
"""
expected = (6, 0)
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
