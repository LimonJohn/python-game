"""Entity spawner: place enemies and items in level rooms."""
from __future__ import annotations

import random
from typing import TYPE_CHECKING

from .enemy import Ghost, Mimic, Ogre, SnakeMage, Vampire, Zombie
from .item import Elixir, Food, Scroll, Weapon

if TYPE_CHECKING:
    from .level import Level


class EntitySpawner:
    def __init__(self, level: Level):
        self.level = level
        self.lv = level.level_number

    def spawn_all(self) -> None:
        self._spawn_enemies()
        self._spawn_items()

    # ------------------------------------------------------------------ enemies
    def _spawn_enemies(self) -> None:
        pool = [Zombie]
        if self.lv >= 2:
            pool.append(Vampire)
        if self.lv >= 4:
            pool.append(Ghost)
        if self.lv >= 6:
            pool.append(Ogre)
        if self.lv >= 8:
            pool.append(SnakeMage)
        if self.lv >= 10:
            pool.append(Mimic)

        difficulty = min(10, 1 + self.lv // 3)

        for room in self.level.rooms:
            if room.is_start:
                continue
            count = random.randint(1, max(1, difficulty // 2))
            for _ in range(count):
                x, y = self._free_pos(room)
                if x is None:
                    continue
                cls = random.choice(pool)
                enemy = cls(x=x, y=y)
                enemy.scale_stats(self.lv)
                room.add_entity(enemy)

    # ------------------------------------------------------------------ items
    def _spawn_items(self) -> None:
        # fewer items on deeper levels
        count = max(2, 6 - self.lv // 5)
        for _ in range(count):
            room = random.choice(self.level.rooms)
            if room.is_start:
                continue
            x, y = self._free_pos(room)
            if x is None:
                continue
            item = self._random_item()
            item.x, item.y = x, y
            room.add_entity(item)

    def _random_item(self):
        roll = random.random()
        if roll < 0.45:
            return Food(value=random.randint(5 * self.lv, 15 * self.lv))
        elif roll < 0.65:
            stat = random.choice(['agility', 'strength', 'max_hp'])
            item = Elixir(value=random.randint(self.lv, 3 * self.lv), stat=stat)
            item.duration = random.randint(10, 30)
            return item
        elif roll < 0.80:
            stat = random.choice(['agility', 'strength', 'max_hp'])
            return Scroll(value=random.randint(self.lv, 2 * self.lv), stat=stat)
        else:
            return Weapon(value=random.randint(self.lv, 10 * self.lv))

    # ------------------------------------------------------------------ utils
    def _free_pos(self, room):
        occupied = {(e.x, e.y) for r in self.level.rooms for e in r.entities}
        for _ in range(50):
            x = random.randint(room.x + 1, room.x + room.width - 2)
            y = random.randint(room.y + 1, room.y + room.height - 2)
            if (x, y) in self.level.floors and (x, y) not in occupied:
                occupied.add((x, y))
                return x, y
        return None, None
