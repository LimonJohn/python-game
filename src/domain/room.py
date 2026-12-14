"""Room entity."""
from __future__ import annotations

from dataclasses import dataclass, field

from .entity import Entity


@dataclass(slots=True)
class Room:
    x: int
    y: int
    width: int
    height: int
    entities: list[Entity] = field(default_factory=list)
    is_explored: bool = False
    is_start: bool = False
    is_end: bool = False

    def add_entity(self, entity: Entity) -> None:
        self.entities.append(entity)

    def remove_entity(self, entity: Entity) -> None:
        if entity in self.entities:
            self.entities.remove(entity)

    def is_point_inside(self, x: int, y: int) -> bool:
        return (self.x <= x < self.x + self.width) and (self.y <= y < self.y + self.height)

    def get_center(self) -> tuple[int, int]:
        return self.x + self.width // 2, self.y + self.height // 2
