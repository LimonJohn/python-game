"""Corridor entity connecting two rooms."""
from __future__ import annotations

from dataclasses import dataclass, field

from .room import Room


@dataclass(slots=True)
class Corridor:
    room_a: Room
    room_b: Room
    path: list[tuple[int, int]] = field(default_factory=list)

    def get_path(self) -> list[tuple[int, int]]:
        return self.path.copy()

    def is_point_on_corridor(self, x: int, y: int) -> bool:
        return (x, y) in self.path
