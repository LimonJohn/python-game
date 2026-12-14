"""Records: store and retrieve game history."""
from __future__ import annotations

import json
import sys
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

RECORDS_FILE = "game_records.json"


@dataclass
class GameRecord:
    date: str
    level_reached: int
    treasure_collected: int
    enemies_defeated: int
    items_used: dict[str, int]
    hits_landed: int
    hits_missed: int
    steps_taken: int
    player_max_hp: int
    player_agility: int
    player_strength: int

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, d: dict[str, Any]) -> GameRecord:
        return cls(**d)

    @classmethod
    def from_session(cls, session) -> GameRecord:
        """Build record from a finished GameSession."""
        p = session.player
        if p is None:
            return cls(date=datetime.now(timezone.utc).isoformat(), level_reached=0,
                       treasure_collected=0, enemies_defeated=0,
                       items_used={}, hits_landed=0, hits_missed=0,
                       steps_taken=0, player_max_hp=0, player_agility=0,
                       player_strength=0)
        return cls(
            date=datetime.now(timezone.utc).isoformat(),
            level_reached=session.current_level_num,
            treasure_collected=p.gold,
            enemies_defeated=p.enemies_defeated,
            items_used=dict(p.items_used),
            hits_landed=p.hits_landed,
            hits_missed=p.hits_missed,
            steps_taken=p.steps_taken,
            player_max_hp=p.max_hp,
            player_agility=p.agility,
            player_strength=p.strength,
        )


class RecordManager:
    def __init__(self, path: str = RECORDS_FILE) -> None:
        self.path = Path(path)
        self.records: list[GameRecord] = []
        self._load()

    def _load(self) -> None:
        if self.path.exists():
            try:
                with self.path.open('r', encoding='utf-8') as f:
                    self.records = [GameRecord.from_dict(r) for r in json.load(f)]
            except (OSError, json.JSONDecodeError, TypeError):
                self.records = []

    def save(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        try:
            with self.path.open('w', encoding='utf-8') as f:
                json.dump([r.to_dict() for r in self.records], f, indent=2, ensure_ascii=False)
        except OSError:
            print(f"Warning: failed to save records to {self.path}", file=sys.stderr)

    def add(self, record: GameRecord) -> None:
        self.records.append(record)
        self.save()

    def best(self, count: int = 10) -> list[GameRecord]:
        return sorted(self.records,
                      key=lambda r: (r.treasure_collected, r.level_reached),
                      reverse=True)[:count]
