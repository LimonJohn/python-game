"""Enemy AI: movement patterns per enemy type."""
from __future__ import annotations

import random
from collections import deque
from typing import TYPE_CHECKING

from .enemy import Enemy, Ghost, Mimic, Ogre, SnakeMage

if TYPE_CHECKING:
    from .level import Level
    from .player import Player


Pos = tuple[int, int]


class EnemyAI:

    @staticmethod
    def get_move(enemy: Enemy, player: Player,
                 walkable: list[list[bool]], rooms) -> Pos:
        match enemy:
            case Ghost():
                return EnemyAI._ghost_move(enemy, player, walkable, rooms)
            case Ogre():
                return EnemyAI._ogre_move(enemy, player, walkable)
            case SnakeMage():
                return EnemyAI._snake_move(enemy, player, walkable)
            case Mimic():
                return EnemyAI._mimic_move(enemy, player, walkable)
            case _:
                return EnemyAI._default_move(enemy, player, walkable)

    # ------------------------------------------------------------------ helpers
    @staticmethod
    def _in_range(enemy: Enemy, player: Player, mult: float = 1.0) -> bool:
        dist = abs(enemy.x - player.x) + abs(enemy.y - player.y)
        return dist <= enemy.hostility * mult

    @staticmethod
    def _find_shortest_path(
        sx: int, sy: int, tx: int, ty: int, walkable: list[list[bool]]
    ) -> Pos | None:
        """Возвращает (dx, dy) первого шага по кратчайшему пути от (sx, sy) к (tx, ty)."""
        if sx == tx and sy == ty:
            return 0, 0

        height = len(walkable)
        width = len(walkable[0]) if height > 0 else 0
        if width == 0:
            return None

        queue = deque([(sx, sy)])
        parent = {}
        visited = {(sx, sy)}
        found = False

        while queue:
            cx, cy = queue.popleft()
            if cx == tx and cy == ty:
                found = True
                break

            # 4 соседние клетки
            for dx, dy in [(0, 1), (0, -1), (1, 0), (-1, 0)]:
                nx, ny = cx + dx, cy + dy
                if 0 <= nx < width and 0 <= ny < height:
                    if walkable[ny][nx] and (nx, ny) not in visited:
                        visited.add((nx, ny))
                        parent[(nx, ny)] = (cx, cy)
                        queue.append((nx, ny))

        if not found:
            return None

        # Восстанавливаем путь обратно, чтобы найти самый первый шаг
        curr = (tx, ty)
        while parent[curr] != (sx, sy):
            curr = parent[curr]

        return curr[0] - sx, curr[1] - sy

    @staticmethod
    def _toward(enemy: Enemy, player: Player, walkable: list[list[bool]]) -> Pos:
        step = EnemyAI._find_shortest_path(enemy.x, enemy.y, player.x, player.y, walkable)
        if step is not None:
            return step
        # Если игрок в радиусе агро, но пути физически нет — монстр ходит случайно
        return EnemyAI._random_walk(enemy, walkable)

    @staticmethod
    def _random_walk(enemy: Enemy, walkable: list[list[bool]]) -> Pos:
        dirs = [(0, 1), (0, -1), (1, 0), (-1, 0)]
        random.shuffle(dirs)
        for dx, dy in dirs:
            if EnemyAI._ok(enemy.x + dx, enemy.y + dy, walkable):
                return dx, dy
        return 0, 0

    @staticmethod
    def _ok(x: int, y: int, walkable: list[list[bool]]) -> bool:
        if not walkable:
            return False
        if y < 0 or y >= len(walkable):
            return False
        if x < 0 or x >= len(walkable[0]):
            return False
        return walkable[y][x]

    # ------------------------------------------------------------------ patterns
    @staticmethod
    def _default_move(enemy: Enemy, player: Player,
                      walkable: list[list[bool]]) -> Pos:
        if EnemyAI._in_range(enemy, player):
            return EnemyAI._toward(enemy, player, walkable)
        return EnemyAI._random_walk(enemy, walkable)

    @staticmethod
    def _ghost_move(enemy: Ghost, player: Player,
                    walkable: list[list[bool]], rooms) -> Pos:
        # 30% teleport to random room
        if random.random() < 0.3 and rooms:
            room = random.choice(rooms)
            cx, cy = room.get_center()
            enemy.x, enemy.y = cx, cy
            enemy.is_invisible = True
            return 0, 0
        # toggle visibility when not chasing
        if not EnemyAI._in_range(enemy, player):
            enemy.is_invisible = not enemy.is_invisible
            if enemy.is_invisible:
                return 0, 0
        enemy.is_invisible = False
        return EnemyAI._toward(enemy, player, walkable) \
            if EnemyAI._in_range(enemy, player) \
            else EnemyAI._random_walk(enemy, walkable)

    @staticmethod
    def _ogre_move(enemy: Ogre, player: Player,
                   walkable: list[list[bool]]) -> Pos:
        # cooldown: resting after attack
        if enemy.attack_cooldown > 0:
            enemy.attack_cooldown -= 1
            return 0, 0
        if not EnemyAI._in_range(enemy, player):
            return EnemyAI._random_walk(enemy, walkable)
        # move up to 2 tiles
        dx, dy = EnemyAI._toward(enemy, player, walkable)
        if dx == 0 and dy == 0:
            return 0, 0
        # try second step
        nx, ny = enemy.x + dx, enemy.y + dy
        if EnemyAI._ok(nx + dx, ny + dy, walkable):
            return dx * 2, dy * 2
        return dx, dy

    @staticmethod
    def _snake_move(enemy: SnakeMage, player: Player,
                    walkable: list[list[bool]]) -> Pos:
        # diagonal movement, flipping side each turn
        if EnemyAI._in_range(enemy, player):
            dx, dy = EnemyAI._toward(enemy, player, walkable)
        else:
            dx = enemy.diagonal_dir
            dy = enemy.diagonal_dir
        enemy.diagonal_dir *= -1  # flip
        # try diagonal, fallback to straight
        if EnemyAI._ok(enemy.x + dx, enemy.y + dy, walkable):
            return dx, dy
        return EnemyAI._random_walk(enemy, walkable)

    @staticmethod
    def _mimic_move(enemy: Mimic, player: Player,
                    walkable: list[list[bool]]) -> Pos:
        if enemy.is_disguised:
            # reveal when very close
            if EnemyAI._in_range(enemy, player, mult=0.4):
                enemy.is_disguised = False
                enemy.char = 'm'
            else:
                return 0, 0  # stays still while disguised
        return EnemyAI._toward(enemy, player, walkable) \
            if EnemyAI._in_range(enemy, player) \
            else EnemyAI._random_walk(enemy, walkable)

    # ------------------------------------------------------------------ level update
    @staticmethod
    def build_walkable(level: Level) -> list[list[bool]]:
        w = [[False] * level.width for _ in range(level.height)]
        for (x, y) in level.floors:
            if 0 <= y < level.height and 0 <= x < level.width:
                w[y][x] = True
        return w

    @staticmethod
    def update_all(level: Level, player: Player) -> list[tuple[Enemy, bool, int]]:
        """
        Move all enemies. Returns list of (enemy, hit, damage) for enemies
        that collide with the player (combat resolved by caller).
        """
        walkable = EnemyAI.build_walkable(level)
        events = []

        for room in list(level.rooms):
            for entity in list(room.entities):
                if not isinstance(entity, Enemy) or not entity.is_alive():
                    continue
                dx, dy = EnemyAI.get_move(entity, player, walkable, level.rooms)
                nx, ny = entity.x + dx, entity.y + dy
                # collision with player → signal combat
                if nx == player.x and ny == player.y:
                    events.append((entity, True, 0))
                else:
                    if 0 <= nx < level.width and 0 <= ny < level.height:
                        entity.x, entity.y = nx, ny
                        # move entity to correct room list
                        new_room = level.get_room_at(nx, ny)
                        if new_room is not room and new_room is not None:
                            room.remove_entity(entity)
                            new_room.add_entity(entity)

        return events
