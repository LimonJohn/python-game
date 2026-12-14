"""Item entities: Treasure, Food, Elixir, Scroll, Weapon."""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum, auto
from typing import override

from .entity import Entity


class ItemType(Enum):
    TREASURE = auto()
    FOOD = auto()
    ELIXIR = auto()
    SCROLL = auto()
    WEAPON = auto()


_ITEM_CHAR = {
    ItemType.TREASURE: '$',
    ItemType.FOOD: '%',
    ItemType.ELIXIR: '!',
    ItemType.SCROLL: '?',
    ItemType.WEAPON: ')',
}
_ITEM_COLOR = {
    ItemType.TREASURE: 3,  # yellow
    ItemType.FOOD: 2,      # green
    ItemType.ELIXIR: 5,    # magenta
    ItemType.SCROLL: 4,    # blue
    ItemType.WEAPON: 6,    # cyan
}


@dataclass
class Item(Entity):
    item_type: ItemType = ItemType.TREASURE
    value: int = 0
    duration: int = 0  # turns (elixir)

    def __post_init__(self) -> None:
        self.char = _ITEM_CHAR.get(self.item_type, '*')
        self.color = _ITEM_COLOR.get(self.item_type, 7)


@dataclass
class Treasure(Item):
    @override
    def __post_init__(self) -> None:
        self.item_type = ItemType.TREASURE
        super().__post_init__()


@dataclass
class Food(Item):
    @override
    def __post_init__(self) -> None:
        self.item_type = ItemType.FOOD
        super().__post_init__()

    @override
    def use(self, player) -> bool:
        mult = 2.0 if player.hp * 2 < player.max_hp else 1.0
        player.heal(int(self.value * mult))
        return True


@dataclass
class Elixir(Item):
    stat: str = 'agility'  # agility | strength | max_hp

    @override
    def __post_init__(self) -> None:
        self.item_type = ItemType.ELIXIR
        super().__post_init__()

    @override
    def use(self, player) -> bool:
        _apply_stat(self, player, self.value)
        return True


@dataclass
class Scroll(Item):
    stat: str = 'strength'  # agility | strength | max_hp

    @override
    def __post_init__(self) -> None:
        self.item_type = ItemType.SCROLL
        super().__post_init__()

    @override
    def use(self, player) -> bool:
        _apply_stat(self, player, self.value)
        return True


def _apply_stat(item: Elixir | Scroll, player, base_value: int) -> None:
    mult = 2.0 if player.hp * 2 < player.max_hp else 1.0
    val = int(base_value * mult)
    match item.stat:
        case 'agility':
            player.agility += val
        case 'strength':
            player.strength += val
        case 'max_hp':
            player.max_hp += val
            player.hp = min(player.hp + val, player.max_hp)


@dataclass
class Weapon(Item):
    @override
    def __post_init__(self) -> None:
        self.item_type = ItemType.WEAPON
        super().__post_init__()

    @override
    def use(self, player) -> bool:
        player.equip_weapon(self)
        return False  # not consumed — equipped
