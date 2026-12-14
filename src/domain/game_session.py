"""GameSession: turn-based game loop logic (domain layer)."""
from __future__ import annotations

import random

from .combat import (
    get_treasure_drop,
    handle_ogre_cooldown,
    handle_snake_sleep,
    handle_vampire_drain,
    resolve_combat,
)
from .enemy import Enemy, Ogre, SnakeMage, Vampire
from .enemy_ai import EnemyAI
from .entity_spawner import EntitySpawner
from .item import Item, ItemType, Treasure
from .level import Level
from .player import Player

MAX_LEVELS = 21
_DIRS = {'w': (0, -1), 's': (0, 1), 'a': (-1, 0), 'd': (1, 0)}


class GameSession:
    def __init__(self):
        self.current_level_num: int = 1
        self.level: Level | None = None
        self.player: Player | None = None
        self.is_over: bool = False
        self.is_won: bool = False
        self.messages: list[str] = []
        self.level_seed: int = random.randint(0, 2**31 - 1)  # for deterministic save/restore

    # ------------------------------------------------------------------ init
    def new_game(self) -> None:
        self.player = Player(x=0, y=0)
        self.current_level_num = 1
        self.is_over = False
        self.is_won = False
        self.messages = []
        self.level_seed = random.randint(0, 2**31 - 1)
        self._load_level(self.current_level_num)

    def _load_level(self, num: int, spawn: bool = True) -> None:
        self.level = Level(level_number=num, seed=self.level_seed)
        spawner = EntitySpawner(self.level)
        if self.level_seed is not None:
            random.seed(self.level_seed + num * 1000 + 1)
        if spawn:
            spawner.spawn_all()
        random.seed()  # reset seed back to system entropy
        if self.level.start_room:
            cx, cy = self.level.start_room.get_center()
            self.player.set_position(cx, cy)
        self.level.mark_explored(self.player.x, self.player.y)
        self.messages = [f"Level {num}"]

    # ------------------------------------------------------------------ turn / move
    def do_move(self, direction: str) -> None:
        if self.is_over or direction not in _DIRS:
            return
        if self.player.tick_sleep():
            self.messages = ["Sleeping…"]
            self._enemy_turn()
            return

        dx, dy = _DIRS[direction]
        nx, ny = self.player.x + dx, self.player.y + dy

        enemy = self._enemy_at(nx, ny)
        if enemy:
            self._player_attacks(enemy)
        elif self.player.move(dx, dy, self.level):
            self.level.mark_explored(self.player.x, self.player.y)
            self._pick_up_items()
            self._check_exit()
        else:
            return  # wall → no turn consumed

        self.player.tick_effects()
        if not self.is_over:
            self._enemy_turn()

    # ------------------------------------------------------------------ use items
    def do_use_item(self, item_type: ItemType, index: int) -> str:
        items = self.player.items_of_type(item_type)
        if not (0 <= index < len(items)):
            return "No such item."
        item = items[index]

        if item_type == ItemType.WEAPON:
            self._drop_current_weapon()
            item.use(self.player)
            self.player.remove_from_inventory(item)
            # weapon stays in inventory (equipped, not consumed)
            msg = f"Equipped {item.char}+{item.value}"
        else:
            consumed = item.use(self.player)
            if consumed:
                self.player.remove_from_inventory(item)
                self.player.items_used[item_type.name.lower()] += 1
            msg = f"Used {item_type.name}"

        self.player.tick_effects()
        if not self.is_over:
            self._enemy_turn()
        return msg

    def unequip_weapon(self) -> None:
        if self.player.unequip_weapon():
            self.messages = ["Weapon stowed."]
        else:
            self.messages = ["Weapon bag full!"]
        self._enemy_turn()

    # ------------------------------------------------------------------ combat
    def _player_attacks(self, enemy: Enemy) -> None:
        hit, died, dmg = resolve_combat(self.player, enemy, is_player_attacking=True)
        if hit:
            self.player.hits_landed += 1
            self.messages = [f"Hit {enemy.char} for {dmg}"]
            if died:
                self._on_enemy_death(enemy)
        else:
            self.player.hits_missed += 1
            self.messages = [f"Missed {enemy.char}"]

    def _enemy_attacks_player(self, enemy: Enemy) -> None:
        hit, died, dmg = resolve_combat(enemy, self.player, is_player_attacking=False)
        if hit:
            self.messages.append(f"{enemy.char} hit you for {dmg}")
            if isinstance(enemy, Vampire):
                drain = handle_vampire_drain(enemy, self.player)
                self.messages.append(f"Vampire drained {drain} max HP")
            if isinstance(enemy, SnakeMage):
                if handle_snake_sleep(enemy, self.player):
                    self.messages.append("You fall asleep!")
            if isinstance(enemy, Ogre):
                handle_ogre_cooldown(enemy)
        else:
            self.messages.append(f"{enemy.char} missed you")

        if self.player.hp <= 0:
            self.is_over = True
            self.messages.append("You died!")

    def _on_enemy_death(self, enemy: Enemy) -> None:
        treasure = get_treasure_drop(enemy)
        self.player.gold += treasure
        self.player.enemies_defeated += 1
        self.player.add_experience(max(1, int(7 + 0.1 * (enemy.max_health - self.player.max_hp))))
        self.messages.append(f"{enemy.char} dies! +{treasure} gold")
        for room in self.level.rooms:
            if enemy in room.entities:
                room.remove_entity(enemy)
                break

    # ------------------------------------------------------------------ enemy turn
    def _enemy_turn(self) -> None:
        if self.is_over:
            return
        events = EnemyAI.update_all(self.level, self.player)
        for enemy, collide, _ in events:
            if collide and enemy.is_alive():
                self._enemy_attacks_player(enemy)
            if self.is_over:
                break

    # ------------------------------------------------------------------ items / pickups
    def _pick_up_items(self) -> None:
        room = self.level.get_room_at(self.player.x, self.player.y)
        if not room:
            return
        to_pick = [e for e in room.entities
                   if isinstance(e, Item) and e.x == self.player.x and e.y == self.player.y]
        for item in to_pick:
            if isinstance(item, Treasure):
                self.player.gold += item.value
                room.remove_entity(item)
                self.messages.append(f"Found treasure +{item.value}")
            elif self.player.add_to_inventory(item):
                room.remove_entity(item)
                self.messages.append(f"Picked up {item.item_type.name}")
            else:
                self.messages.append(f"Backpack full for {item.item_type.name}!")
                break

    def _drop_current_weapon(self) -> None:
        if not self.player.weapon:
            return
        w = self.player.weapon
        for dx, dy in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
            nx, ny = self.player.x + dx, self.player.y + dy
            if self.level.is_walkable(nx, ny) and not self._entity_at(nx, ny):
                w.x, w.y = nx, ny
                room = self.level.get_room_at(nx, ny)
                if room:
                    room.add_entity(w)
                break
        self.player.weapon = None

    # ------------------------------------------------------------------ helpers
    def _enemy_at(self, x: int, y: int) -> Enemy | None:
        for room in self.level.rooms:
            for e in room.entities:
                if isinstance(e, Enemy) and e.x == x and e.y == y and e.is_alive():
                    return e
        return None

    def _entity_at(self, x: int, y: int) -> bool:
        for room in self.level.rooms:
            for e in room.entities:
                if e.x == x and e.y == y:
                    return True
        return False

    def _check_exit(self) -> None:
        if self.level.is_exit(self.player.x, self.player.y):
            if self.current_level_num >= MAX_LEVELS:
                self.is_won = True
                self.is_over = True
                self.messages.append("You win!")
            else:
                self.current_level_num += 1
                self.messages.append(f"Descending to level {self.current_level_num}…")
                self._load_level(self.current_level_num)
                self.player.hp = self.player.max_hp
