"""Level generator: 3x3 grid of sections, random rooms, connected corridors."""
from __future__ import annotations

import random

from .corridor import Corridor
from .room import Room

GRID_COLS = 3
GRID_ROWS = 3
ROOM_MIN_W = 5
ROOM_MIN_H = 4
ROOM_MAX_W = 12
ROOM_MAX_H = 8


class GeneratedLevel:
    """Raw result returned by LevelGenerator (no auto-generation loop)."""
    def __init__(self, width: int, height: int, level_number: int):
        self.width = width
        self.height = height
        self.level_number = level_number
        self.rooms: list[Room] = []
        self.corridors: list[Corridor] = []
        self.start_room: Room | None = None
        self.end_room: Room | None = None
        self.walls: set[tuple[int, int]] = set()
        self.floors: set[tuple[int, int]] = set()
        self.doors: list[tuple[int, int]] = []


class LevelGenerator:
    def __init__(self, width: int = 80, height: int = 24, seed: int | None = None):
        self.width = width
        self.height = height
        self._seed = seed

    def generate_level(self, level_number: int) -> GeneratedLevel:
        if self._seed is not None:
            random.seed(self._seed + level_number * 1000)
        result = GeneratedLevel(self.width, self.height, level_number)

        # 1. generate rooms in 3x3 grid sections
        result.rooms = self._generate_rooms()

        # 2. connect rooms (spanning tree → all extra edges for connectivity)
        result.corridors = self._connect_rooms(result.rooms)

        # 3. pick start / end rooms (opposite corners)
        result.start_room = result.rooms[0]
        result.start_room.is_start = True
        result.end_room = result.rooms[-1]
        result.end_room.is_end = True

        # 4. build floor / wall sets
        self._build_tile_sets(result)

        return result

    # ------------------------------------------------------------------ rooms
    def _generate_rooms(self) -> list[Room]:
        sec_w = self.width // GRID_COLS
        sec_h = self.height // GRID_ROWS
        rooms: list[Room] = []

        for row in range(GRID_ROWS):
            for col in range(GRID_COLS):
                ox = col * sec_w
                oy = row * sec_h
                # random size within section
                rw = random.randint(ROOM_MIN_W, min(ROOM_MAX_W, sec_w - 2))
                rh = random.randint(ROOM_MIN_H, min(ROOM_MAX_H, sec_h - 2))
                # random position within section (1-cell margin)
                rx = ox + random.randint(1, sec_w - rw - 1)
                ry = oy + random.randint(1, sec_h - rh - 1)
                rooms.append(Room(x=rx, y=ry, width=rw, height=rh))

        return rooms

    # ------------------------------------------------------------------ corridors
    def _connect_rooms(self, rooms: list[Room]) -> list[Corridor]:
        """Build spanning tree with BFS, then add 1-2 extra edges."""
        n = len(rooms)
        adj: list[list[int]] = [[] for _ in range(n)]

        # grid neighbours (horizontal + vertical in 3x3 grid)
        for i in range(n):
            row_i, col_i = divmod(i, GRID_COLS)
            for di, dj in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                row_j = row_i + di
                col_j = col_i + dj
                if 0 <= row_j < GRID_ROWS and 0 <= col_j < GRID_COLS:
                    j = row_j * GRID_COLS + col_j
                    adj[i].append(j)

        # spanning tree via random BFS/DFS
        visited = {0}
        edges: list[tuple[int, int]] = []
        stack = [0]
        while stack and len(visited) < n:
            cur = stack.pop()
            neighbours = adj[cur][:]
            random.shuffle(neighbours)
            for nb in neighbours:
                if nb not in visited:
                    visited.add(nb)
                    edges.append((cur, nb))
                    stack.append(nb)

        # add 1-2 random extra edges for loops
        all_pairs = [(i, j) for i in range(n) for j in adj[i] if i < j]
        extra = [p for p in all_pairs if p not in edges and (p[1], p[0]) not in edges]
        random.shuffle(extra)
        for pair in extra[:random.randint(1, 2)]:
            edges.append(pair)

        corridors = []
        for a, b in edges:
            path = self._make_path(rooms[a], rooms[b])
            corridor = Corridor(room_a=rooms[a], room_b=rooms[b], path=path)
            corridors.append(corridor)
        return corridors

    def _make_path(self, room_a: Room, room_b: Room) -> list[tuple[int, int]]:
        """L-shaped corridor between room centers."""
        ax, ay = room_a.get_center()
        bx, by = room_b.get_center()
        path: list[tuple[int, int]] = []

        # horizontal segment then vertical (or vice-versa, random)
        if random.random() < 0.5:
            path += [(x, ay) for x in self._range(ax, bx)]
            path += [(bx, y) for y in self._range(ay, by)]
        else:
            path += [(ax, y) for y in self._range(ay, by)]
            path += [(x, by) for x in self._range(ax, bx)]

        # deduplicate while preserving order
        seen: set[tuple[int, int]] = set()
        unique: list[tuple[int, int]] = []
        for p in path:
            if p not in seen:
                seen.add(p)
                unique.append(p)
        return unique

    @staticmethod
    def _range(a: int, b: int) -> range:
        return range(a, b + 1) if a <= b else range(a, b - 1, -1)

    # ------------------------------------------------------------------ tiles
    def _build_tile_sets(self, result: GeneratedLevel) -> None:
        for room in result.rooms:
            for y in range(room.y, room.y + room.height):
                for x in range(room.x, room.x + room.width):
                    # border = wall, interior = floor
                    if (y == room.y or y == room.y + room.height - 1 or
                            x == room.x or x == room.x + room.width - 1):
                        result.walls.add((x, y))
                    else:
                        result.floors.add((x, y))

        for corridor in result.corridors:
            for (x, y) in corridor.get_path():
                # corridor tile breaks through room walls → floor/door
                if (x, y) in result.walls:
                    result.walls.remove((x, y))
                    result.doors.append((x, y))
                result.floors.add((x, y))

        # add exit marker position to floors (center of end_room)
        if result.end_room:
            cx, cy = result.end_room.get_center()
            result.floors.add((cx, cy))
