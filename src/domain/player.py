"""Player entity with per-type inventory (max 9 per type)."""
from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from .entity import Entity
from .item import Item, ItemType, Weapon

if TYPE_CHECKING:
    from .level import Level


# types that go into inventory bags (Treasure excluded — goes to gold)
_INV_TYPES = {ItemType.FOOD, ItemType.ELIXIR, ItemType.SCROLL, ItemType.WEAPON}
_PER_TYPE_MAX = 9


@dataclass
class Player(Entity):
    max_hp: int = 100
    hp: int = 100
    agility: int = 10
    strength: int = 15
    weapon: Weapon | None = None
    # per-type inventory: each list capped at _PER_TYPE_MAX (9)
    inventory: dict[int, list[Item]] = field(default_factory=dict)
    gold: int = 0
    experience: int = 0
    level: int = 1
    armor: int = 0
    hits_landed: int = 0
    hits_missed: int = 0
    steps_taken: int = 0
    enemies_defeated: int = 0
    items_used: defaultdict[str, int] = field(default_factory=lambda: defaultdict(int))
    active_effects: list = field(default_factory=list)
    is_sleeping: int = 0

    def __post_init__(self) -> None:
        self.char = "@"
        self.color = 2
        # ensure every inv-type has a list
        for t in _INV_TYPES:
            if t.value not in self.inventory:
                self.inventory[t.value] = []

    # ------------------------------------------------------------------ inventory helpers
    def _bag(self, item_type: ItemType) -> list[Item]:
        return self.inventory.setdefault(item_type.value, [])

    def _bag_count(self, item_type: ItemType) -> int:
        return len(self._bag(item_type))

    def items_of_type(self, item_type: ItemType) -> list[Item]:
        return list(self._bag(item_type))

    def add_to_inventory(self, item: Item) -> bool:
        if item.item_type not in _INV_TYPES:
            return False   # Treasure goes to gold, not bag
        bag = self._bag(item.item_type)
        if len(bag) >= _PER_TYPE_MAX:
            return False
        bag.append(item)
        return True

    def remove_from_inventory(self, item: Item) -> bool:
        bag = self._bag(item.item_type)
        if item in bag:
            bag.remove(item)
            return True
        return False

    def is_inventory_full(self) -> bool:
        return all(len(self._bag(t)) >= _PER_TYPE_MAX for t in _INV_TYPES)

    # ------------------------------------------------------------------ weapon
    def equip_weapon(self, weapon: Weapon) -> None:
        if self.weapon is not None:
            # put old weapon back into its bag
            bag = self._bag(ItemType.WEAPON)
            if len(bag) < _PER_TYPE_MAX:
                bag.append(self.weapon)
            # if bag is full, old weapon is lost
        self.weapon = weapon

    def unequip_weapon(self) -> bool:
        """Stow weapon. Returns False if bag full."""
        if self.weapon is None:
            return True
        bag = self._bag(ItemType.WEAPON)
        if len(bag) < _PER_TYPE_MAX:
            bag.append(self.weapon)
            self.weapon = None
            return True
        return False

    # ------------------------------------------------------------------ combat
    def is_alive(self) -> bool:
        return self.hp > 0

    def take_damage(self, damage: int) -> None:
        actual = max(0, damage - self.armor)
        self.hp = max(0, self.hp - actual)

    def heal(self, amount: int) -> None:
        self.hp = min(self.max_hp, self.hp + amount)

    # ------------------------------------------------------------------ movement
    def move(self, dx: int, dy: int, level: Level | None = None) -> bool:
        new_x = self.x + dx
        new_y = self.y + dy
        if level is not None:
            if not (0 <= new_x < level.width and 0 <= new_y < level.height):
                return False
            if not level.is_walkable(new_x, new_y):
                return False
        super().move(dx, dy)
        self.steps_taken += 1
        return True

    # ------------------------------------------------------------------ experience
    def exp_to_next_level(self) -> int:
        return self.level * 10

    def add_experience(self, amount: int) -> bool:
        self.experience += amount
        leveled = False
        while self.experience >= self.exp_to_next_level():
            self.level += 1
            self.max_hp += 5
            # self.hp = self.max_hp <- Хп не восстанавливается после лвлапа
            self.agility += 1
            self.strength += 1
            leveled = True
        return leveled

    # ------------------------------------------------------------------ elixir effects
    def tick_effects(self) -> None:
        """Decrease durations, revert expired. If HP ≤ 0 after revert → set to 1."""
        remaining = []
        for stat, amount, turns in self.active_effects:
            turns -= 1
            if turns > 0:
                remaining.append((stat, amount, turns))
            else:
                if stat == 'agility':
                    self.agility -= amount
                elif stat == 'strength':
                    self.strength -= amount
                elif stat == 'max_hp':
                    self.max_hp -= amount
                    self.hp = min(self.hp, self.max_hp)
        self.active_effects = remaining
        # README: если после окончания эликсира HP ≤ 0 → минимальное значение
        if self.hp <= 0:
            self.hp = 1

    def tick_sleep(self) -> bool:
        if self.is_sleeping > 0:
            self.is_sleeping -= 1
            return True
        return False
