"""Enemy entities: Zombie, Vampire, Ghost, Ogre, SnakeMage, Mimic."""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum, auto
from typing import override

from .entity import Entity


class EnemyType(Enum):
    ZOMBIE = auto()
    VAMPIRE = auto()
    GHOST = auto()
    OGRE = auto()
    SNAKE_MAGE = auto()
    MIMIC = auto()


_ENEMY_CHAR = {
    EnemyType.ZOMBIE: 'z',
    EnemyType.VAMPIRE: 'v',
    EnemyType.GHOST: 'g',
    EnemyType.OGRE: 'O',
    EnemyType.SNAKE_MAGE: 's',
    EnemyType.MIMIC: 'm',
}
_ENEMY_COLOR = {
    EnemyType.ZOMBIE: 2,     # green
    EnemyType.VAMPIRE: 1,    # red
    EnemyType.GHOST: 7,      # white
    EnemyType.OGRE: 3,       # yellow
    EnemyType.SNAKE_MAGE: 7, # white
    EnemyType.MIMIC: 7,      # white
}


@dataclass
class Enemy(Entity):
    enemy_type: EnemyType = EnemyType.ZOMBIE
    health: int = 0
    max_health: int = 0
    agility: int = 0
    strength: int = 0
    hostility: int = 0

    def __post_init__(self) -> None:
        if self.health == 0:
            self.health = self.max_health
        self.char = _ENEMY_CHAR.get(self.enemy_type, '?')
        self.color = _ENEMY_COLOR.get(self.enemy_type, 7)

    def is_alive(self) -> bool:
        return self.health > 0

    def take_damage(self, damage: int) -> None:
        self.health = max(0, self.health - damage)

    def scale_stats(self, level_num: int) -> None:
        scale = (1 + 0.02 * (level_num - 1) ** 2)
        self.max_health = max(1, int(self.max_health * scale))
        self.health = self.max_health
        self.strength = max(1, int(self.strength * scale))
        self.agility = max(1, int(self.agility * scale // 2))
        self.hostility = max(1, int(self.hostility * scale))


@dataclass
class Zombie(Enemy):
    @override
    def __post_init__(self) -> None:
        self.enemy_type = EnemyType.ZOMBIE
        self.max_health = 70
        self.health = 70
        self.agility = 2
        self.strength = 7
        self.hostility = 5
        super().__post_init__()


@dataclass
class Vampire(Enemy):
    first_attack_miss: bool = True

    @override
    def __post_init__(self) -> None:
        self.enemy_type = EnemyType.VAMPIRE
        self.max_health = 100
        self.health = 100
        self.agility = 15
        self.strength = 10
        self.hostility = 15
        super().__post_init__()


@dataclass
class Ghost(Enemy):
    is_invisible: bool = False

    @override
    def __post_init__(self) -> None:
        self.enemy_type = EnemyType.GHOST
        self.max_health = 30
        self.health = 30
        self.agility = 20
        self.strength = 5
        self.hostility = 3
        super().__post_init__()


@dataclass
class Ogre(Enemy):
    attack_cooldown: int = 0   # >0 = resting; when hits 0 — counterattack guaranteed

    @override
    def __post_init__(self) -> None:
        self.enemy_type = EnemyType.OGRE
        self.max_health = 150
        self.health = 150
        self.agility = 4
        self.strength = 20
        self.hostility = 8
        super().__post_init__()


@dataclass
class SnakeMage(Enemy):
    sleep_chance: float = 0.3
    diagonal_dir: int = 1      # toggles sign each move

    @override
    def __post_init__(self) -> None:
        self.enemy_type = EnemyType.SNAKE_MAGE
        self.max_health = 50
        self.health = 50
        self.agility = 25
        self.strength = 8
        self.hostility = 18
        super().__post_init__()


@dataclass
class Mimic(Enemy):
    is_disguised: bool = True

    @override
    def __post_init__(self) -> None:
        self.enemy_type = EnemyType.MIMIC
        self.max_health = 120
        self.health = 120
        self.agility = 18
        self.strength = 4
        self.hostility = 2
        super().__post_init__()
