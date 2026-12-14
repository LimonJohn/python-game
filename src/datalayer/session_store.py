"""SessionStore: full save/load of GameSession state to JSON."""
from __future__ import annotations

import json
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any

from ..domain.enemy import Enemy, EnemyType, Ghost, Mimic, Ogre, SnakeMage, Vampire, Zombie
from ..domain.item import Elixir, Food, Item, ItemType, Scroll, Treasure, Weapon

SESSION_FILE = "game_session.json"


class SessionStore:
    def __init__(self, path: str = SESSION_FILE) -> None:
        self.path = Path(path)

    def has_save(self) -> bool:
        return self.path.exists()

    def save(self, session) -> None:
        data = self._session_to_dict(session)
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            with self.path.open('w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
        except OSError:
            print(f"Warning: failed to save session to {self.path}", file=sys.stderr)

    def load(self, session) -> bool:
        if not self.has_save():
            return False
        try:
            with self.path.open('r', encoding='utf-8') as f:
                data = json.load(f)
            self._dict_to_session(data, session)
            return True
        except (OSError, json.JSONDecodeError, KeyError, TypeError):
            return False

    def delete(self) -> None:
        if self.has_save():
            self.path.unlink()

    # ------------------------------------------------------------------ serialize
    @staticmethod
    def _session_to_dict(session) -> dict[str, Any]:
        p = session.player
        # inventory: flatten per-type dict → list
        flat_inv = []
        for bag in p.inventory.values():
            for item in bag:
                flat_inv.append(SessionStore._item_to_dict(item))

        player_data = {
            "x": p.x, "y": p.y,
            "max_hp": p.max_hp, "hp": p.hp,
            "agility": p.agility, "strength": p.strength,
            "gold": p.gold, "experience": p.experience, "level": p.level,
            "hits_landed": p.hits_landed, "hits_missed": p.hits_missed,
            "steps_taken": p.steps_taken, "enemies_defeated": p.enemies_defeated,
            "items_used": dict(p.items_used),
            "inventory": flat_inv,
            "weapon": SessionStore._item_to_dict(p.weapon) if p.weapon else None,
        }
        return {
            "current_level_num": session.current_level_num,
            "level_seed": session.level_seed,
            "player": player_data,
            "entities": SessionStore._save_entities(session.level),
        }

    @staticmethod
    def _save_entities(level) -> list:
        """Save enemy+item states per room."""
        room_index = {id(r): i for i, r in enumerate(level.rooms)}
        entries = []
        for room in level.rooms:
            ridx = room_index[id(room)]
            for entity in room.entities:
                if isinstance(entity, Enemy):
                    entries.append({
                        "room_idx": ridx,
                        "kind": "enemy",
                        "type": entity.enemy_type.name,
                        "x": entity.x, "y": entity.y,
                        "health": entity.health, "max_health": entity.max_health,
                        "agility": entity.agility, "strength": entity.strength,
                        "hostility": entity.hostility,
                    })
                elif isinstance(entity, Item):
                    d = SessionStore._item_to_dict(entity)
                    d["room_idx"] = ridx
                    d["kind"] = "item"
                    entries.append(d)
        return entries

    # ------------------------------------------------------------------ deserialize
    @staticmethod
    def _dict_to_session(data: dict[str, Any], session) -> None:
        session.level_seed = data.get("level_seed", 0)
        session.current_level_num = data["current_level_num"]
        session._load_level(data["current_level_num"], spawn=False)

        pd = data["player"]
        p = session.player
        p.x, p.y = pd["x"], pd["y"]
        p.max_hp = pd["max_hp"]
        p.hp = pd["hp"]
        p.agility = pd["agility"]
        p.strength = pd["strength"]
        p.gold = pd["gold"]
        p.experience = pd["experience"]
        p.level = pd["level"]
        p.hits_landed = pd["hits_landed"]
        p.hits_missed = pd["hits_missed"]
        p.steps_taken = pd["steps_taken"]
        p.enemies_defeated = pd["enemies_defeated"]
        p.items_used = defaultdict(int, pd["items_used"])
        # restore inventory
        for i_data in pd.get("inventory", []):
            item = SessionStore._dict_to_item(i_data)
            if item:
                p.add_to_inventory(item)
        # restore weapon
        if pd.get("weapon"):
            p.weapon = SessionStore._dict_to_item(pd["weapon"])
        # restore entity states
        for ed in data.get("entities", []):
            SessionStore._restore_entity(session.level, ed)

    @staticmethod
    def _restore_entity(level, ed: dict) -> None:
        ri = ed.get("room_idx", 0)
        if ri >= len(level.rooms):
            return
        room = level.rooms[ri]

        match ed.get("kind"):
            case "enemy":
                match EnemyType[ed["type"]]:
                    case EnemyType.ZOMBIE:
                        cls = Zombie
                    case EnemyType.VAMPIRE:
                        cls = Vampire
                    case EnemyType.GHOST:
                        cls = Ghost
                    case EnemyType.OGRE:
                        cls = Ogre
                    case EnemyType.SNAKE_MAGE:
                        cls = SnakeMage
                    case EnemyType.MIMIC:
                        cls = Mimic
                enemy = cls(x=ed["x"], y=ed["y"])
                enemy.health = ed["health"]
                enemy.max_health = ed["max_health"]
                enemy.agility = ed["agility"]
                enemy.strength = ed["strength"]
                enemy.hostility = ed["hostility"]
                room.add_entity(enemy)
            case "item":
                item = SessionStore._dict_to_item(ed)
                if item:
                    item.x, item.y = ed["x"], ed["y"]
                    room.add_entity(item)

    # ------------------------------------------------------------------ item codec
    @staticmethod
    def _item_to_dict(item) -> dict[str, Any]:
        d: dict[str, Any] = {
            "type": item.item_type.name,
            "x": item.x, "y": item.y,
            "value": item.value,
        }
        if hasattr(item, 'stat'):
            d["stat"] = item.stat
        if hasattr(item, 'duration') and item.duration:
            d["duration"] = item.duration
        return d

    @staticmethod
    def _dict_to_item(d: dict[str, Any]):
        kwargs = {"x": d.get("x", 0), "y": d.get("y", 0), "value": d.get("value", 0)}
        match ItemType[d["type"]]:
            case ItemType.TREASURE:
                return Treasure(**kwargs)
            case ItemType.FOOD:
                return Food(**kwargs)
            case ItemType.ELIXIR:
                item = Elixir(stat=d.get("stat", "agility"), **kwargs)
                item.duration = d.get("duration", 0)
                return item
            case ItemType.SCROLL:
                return Scroll(stat=d.get("stat", "strength"), **kwargs)
            case ItemType.WEAPON:
                return Weapon(**kwargs)
            case _:
                return None
