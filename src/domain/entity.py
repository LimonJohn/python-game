"""Base Entity for all game objects."""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(slots=True)
class Entity:
    x: int = 0
    y: int = 0
    char: str = "?"
    color: int = 7

    def move(self, dx: int, dy: int) -> None:
        self.x += dx
        self.y += dy

    def set_position(self, x: int, y: int) -> None:
        self.x = x
        self.y = y

    def get_position(self) -> tuple[int, int]:
        return self.x, self.y
