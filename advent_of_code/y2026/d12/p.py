#!/usr/bin/env python3

from __future__ import annotations

import heapq
import itertools
import sys
from collections import deque
from dataclasses import dataclass
from enum import Enum
from typing import TYPE_CHECKING, NamedTuple

if TYPE_CHECKING:
	from collections.abc import Callable

EXPANSION = 8
TOP_ROOM = "T"
FLOOR = "."

Grid = list[str]
Cell = tuple[int, int]
RoomName = str
DoorTable = dict["Side", dict["Side", int]]
TableMap = dict[RoomName, DoorTable]


class Side(Enum):
	N = (-1, 0)
	E = (0, 1)
	S = (1, 0)
	W = (0, -1)

	@property
	def opposite(self) -> Side:
		dr, dc = self.value
		return Side((-dr, -dc))

	def step(self, cell: Cell, count: int = 1) -> Cell:
		dr, dc = self.value
		return (cell[0] + dr * count, cell[1] + dc * count)

	def door_cell(self, size: int) -> Cell:
		mid = size // 2
		return self.step((mid, mid), mid)


class Door(NamedTuple):
	cell: Cell
	side: Side


@dataclass(frozen=True)
class Room:
	layout: Grid
	floor: Grid


def parse(data: str) -> dict[RoomName, Room]:
	room_map = {}
	for block in data.split('Room "')[1:]:
		header, body = block.split("\n", 1)
		layout, floor = (grid.split() for grid in body.strip().split("\n\n"))
		room_map[header[0]] = Room(layout, floor)
	return room_map


def inside(cell: Cell, size: int) -> bool:
	return 0 <= cell[0] < size and 0 <= cell[1] < size


def door_table(side_distance: Callable[[Side], dict[Side, int]]) -> DoorTable:
	return {a: {b: d for b, d in side_distance(a).items() if b != a} for a in Side}


def floor_distance(floor: Grid, start: Cell) -> dict[Cell, int]:
	size = len(floor)
	dist = {start: 0}
	queue = deque([start])
	while queue:
		cell = queue.popleft()
		for side in Side:
			nxt = side.step(cell)
			if inside(nxt, size) and floor[nxt[0]][nxt[1]] == FLOOR and nxt not in dist:
				dist[nxt] = dist[cell] + 1
				queue.append(nxt)
	return dist


def room_side_distance(floor: Grid, start: Side) -> dict[Side, int]:
	size = len(floor)
	reach = floor_distance(floor, start.door_cell(size))
	return {b: reach[b.door_cell(size)] for b in Side if b.door_cell(size) in reach}


def neighbour(layout: Grid, table_map: TableMap, door: Door) -> list[tuple[Door, int]]:
	(r, c), side = door
	result = [(Door((r, c), b), d) for b, d in table_map[layout[r][c]][side].items()]
	nxt = side.step((r, c))
	if inside(nxt, len(layout)):
		result.append((Door(nxt, side.opposite), 1))
	return result


def shortest(
	layout: Grid,
	table_map: TableMap,
	source_list: list[Door],
) -> dict[Door, int]:
	dist = dict.fromkeys(source_list, 0)
	tie_break = itertools.count()
	heap = [(0, next(tie_break), door) for door in source_list]
	while heap:
		d, _, door = heapq.heappop(heap)
		if d > dist[door]:
			continue
		for nxt, w in neighbour(layout, table_map, door):
			if d + w < dist.get(nxt, sys.maxsize):
				dist[nxt] = d + w
				heapq.heappush(heap, (d + w, next(tie_break), nxt))
	return dist


def block_door(size: int, side: Side) -> Door:
	return Door(side.door_cell(size), side)


def block_side_distance(
	layout: Grid,
	table_map: TableMap,
	start: Side,
) -> dict[Side, int]:
	size = len(layout)
	reach = shortest(layout, table_map, [block_door(size, start)])
	return {b: reach[block_door(size, b)] for b in Side if block_door(size, b) in reach}


def crossing(layout: Grid, table_map: TableMap) -> int:
	size = len(layout)
	entry_list = [Door((r, 0), Side.W) for r in range(size)]
	exit_list = [Door((r, size - 1), Side.E) for r in range(size)]
	reach = shortest(layout, table_map, entry_list)
	return min(reach[door] for door in exit_list if door in reach)


def expand(room_map: dict[RoomName, Room], table_map: TableMap) -> TableMap:
	return {
		name: door_table(
			lambda side, layout=room.layout: block_side_distance(
				layout, table_map, side
			)
		)
		for name, room in room_map.items()
	}


def solve(data: str, expansion: int = EXPANSION) -> tuple[int, int]:
	room_map = parse(data)
	table_map = {
		name: door_table(lambda side, floor=room.floor: room_side_distance(floor, side))
		for name, room in room_map.items()
	}
	for _ in range(expansion):
		table_map = expand(room_map, table_map)
	return (crossing(room_map[TOP_ROOM].layout, table_map), 0)


test = """\
Room "T":

92tt9
2929t
TTt2T
ttt29
99t9t

##.##
##..#
..#..
#...#
##.##


Room "t":

t9tt9
9t2tt
t9t9t
tt22t
9tt29

##.##
##..#
..#..
#..##
##.##


Room "9":

92229
ttt9t
t2ttt
t9t29
9tt9t

##.##
###.#
..#..
#.###
##.##


Room "2":

92299
222t2
222t2
9t222
29229

##.##
#..##
..#..
##..#
##.##
"""
expected = (19472200, 0)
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
