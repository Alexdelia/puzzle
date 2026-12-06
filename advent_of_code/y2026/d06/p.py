#!/usr/bin/env python3

import sys


def build_graph(lines: list[str]) -> dict[int, list[int]]:
	g = {}

	for line in lines:
		a, b_concat = line.split("-")
		b = b_concat.split(",")

		a = int(a)
		b = [int(x) for x in b]

		if a not in g:
			g[a] = []
		g[a].extend(b)

		for b_node in b:
			if b_node not in g:
				g[b_node] = []
			g[b_node].append(a)

	return g


def build_grid(graph: dict[int, list[int]]) -> list[list[int]]:
	grid_corner_list = []
	grid_edge_list = []
	grid_center_list = []
	for node, edge_list in graph.items():
		if len(edge_list) == 2:
			grid_corner_list.append(node)
		elif len(edge_list) == 3:
			grid_edge_list.append(node)
		elif len(edge_list) == 4:
			grid_center_list.append(node)
		else:
			raise ValueError(
				f"node {node} has {len(edge_list)} edges, which is invalid for a grid."
			)

	size = (len(grid_edge_list) // 4) + 2
	grid = [[-1 for _ in range(size)] for _ in range(size)]

	grid[0][0] = grid_corner_list.pop()
	# grid[0][1] = graph[grid[0][0]][0]
	# grid[1][0] = graph[grid[0][0]][1]
	# grid_edge_list.remove(grid[0][1])
	# grid_edge_list.remove(grid[1][0])

	# fill all edge until corner on x = 0
	for y in range(1, size):
		left_node = grid[y - 1][0]
		for edge in graph[left_node]:
			if edge in grid_edge_list:
				grid[y][0] = edge
				grid_edge_list.remove(edge)
				break
			if edge in grid_corner_list:
				grid[y][0] = edge
				grid_corner_list.remove(edge)
				break
		else:
			raise ValueError(f"no edge found for node {left_node} on x = 0")

	# fill all edge until corner on y = 0
	for x in range(1, size):
		top_node = grid[0][x - 1]
		for edge in graph[top_node]:
			if edge in grid_edge_list:
				grid[0][x] = edge
				grid_edge_list.remove(edge)
				break
			if edge in grid_corner_list:
				grid[0][x] = edge
				grid_corner_list.remove(edge)
				break
		else:
			raise ValueError(f"no edge found for node {top_node} on y = 0")

	# iterate over grid [(1, 1), (1, 2), (2, 1), (2, 2), ...] and fill in the rest of the grid
	for y in range(1, size):
		for x in range(1, size):
			top_node = grid[y - 1][x]
			left_node = grid[y][x - 1]
			for edge in graph[top_node]:
				if edge in graph[left_node]:
					if edge in grid_edge_list:
						grid[y][x] = edge
						grid_edge_list.remove(edge)
						break
					if edge in grid_center_list:
						grid[y][x] = edge
						grid_center_list.remove(edge)
						break
					if edge in grid_corner_list:
						grid[y][x] = edge
						grid_corner_list.remove(edge)
						break
			else:
				raise ValueError(
					f"no edge found for node {top_node} and {left_node} at ({y}, {x})"
				)

	return grid


def solve(data: str) -> tuple[int, int]:
	lines = data.splitlines()

	graph = build_graph(lines)
	grid = build_grid(graph)

	grid_size = len(grid)
	grid_center = grid[(grid_size - 1) // 2][(grid_size - 1) // 2]
	p1 = grid_center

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
