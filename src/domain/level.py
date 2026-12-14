"""Level entity."""
from __future__ import annotations

from dataclasses import dataclass, field

from .corridor import Corridor
from .level_generator import LevelGenerator
from .room import Room


@dataclass
class Level:
    level_number: int
    width: int = 80
    height: int = 24
    seed: int | None = None  # deterministic generation when set
    rooms: list[Room] = field(default_factory=list)
    corridors: list[Corridor] = field(default_factory=list)
    start_room: Room | None = None
    end_room: Room | None = None
    is_complete: bool = False
    walls: set[tuple[int, int]] = field(default_factory=set)
    floors: set[tuple[int, int]] = field(default_factory=set)
    doors: list[tuple[int, int]] = field(default_factory=list)
    _generated: bool = field(default=False, init=False, repr=False)

    def __post_init__(self) -> None:
        if not self._generated:
            gen = LevelGenerator(self.width, self.height, seed=self.seed)
            gl = gen.generate_level(self.level_number)
            self.rooms = gl.rooms
            self.corridors = gl.corridors
            self.start_room = gl.start_room
            self.end_room = gl.end_room
            self.walls = gl.walls
            self.floors = gl.floors
            self.doors = gl.doors
            self._generated = True

    # ------------------------------------------------------------------ queries
    def is_walkable(self, x: int, y: int) -> bool:
        return (x, y) in self.floors

    def is_wall(self, x: int, y: int) -> bool:
        return (x, y) in self.walls

    def get_room_at(self, x: int, y: int) -> Room | None:
        for room in self.rooms:
            if room.is_point_inside(x, y):
                return room
        return None

    def get_exit_pos(self) -> tuple[int, int] | None:
        if self.end_room:
            return self.end_room.get_center()
        return None

    def is_exit(self, x: int, y: int) -> bool:
        pos = self.get_exit_pos()
        return pos is not None and pos == (x, y)

    def mark_explored(self, x: int, y: int) -> None:
        room = self.get_room_at(x, y)
        if room:
            room.is_explored = True

    def get_adjacent_rooms(self, room: Room) -> list[Room]:
        result = []
        for corridor in self.corridors:
            if corridor.room_a is room:
                result.append(corridor.room_b)
            elif corridor.room_b is room:
                result.append(corridor.room_a)
        return result
