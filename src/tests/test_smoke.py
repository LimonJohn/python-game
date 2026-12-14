"""Smoke tests: level generation, combat, save/load."""
from __future__ import annotations
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.domain.game_session import GameSession
from src.domain.combat import roll_for_hit, get_treasure_drop
from src.domain.level_generator import LevelGenerator
from src.datalayer.session_store import SessionStore
from src.datalayer.records import GameRecord
from src.domain.player import Player
from src.domain.enemy import Zombie, Enemy


class TestLevelGeneration:
    def test_generates_9_rooms(self):
        gen = LevelGenerator(80, 24)
        level = gen.generate_level(1)
        assert len(level.rooms) == 9

    def test_start_and_end_rooms(self):
        gen = LevelGenerator(80, 24)
        level = gen.generate_level(1)
        assert level.start_room is not None
        assert level.end_room is not None
        assert level.start_room.is_start
        assert level.end_room.is_end

    def test_corridors_connect_rooms(self):
        gen = LevelGenerator(80, 24)
        level = gen.generate_level(1)
        assert len(level.corridors) >= 8


class TestCombat:
    def test_roll_for_hit_range(self):
        for _ in range(100):
            result = roll_for_hit(10, 10)
            assert isinstance(result, bool)

    def test_treasure_drop_positive(self):
        enemy = Zombie(x=0, y=0)
        enemy.scale_stats(1)
        gold = get_treasure_drop(enemy)
        assert gold >= 1

    def test_enemy_stats_scale(self):
        enemy = Zombie(x=0, y=0)
        enemy.scale_stats(5)
        assert enemy.max_health > 70


class TestSession:
    def test_new_game_creates_player(self):
        session = GameSession()
        session.new_game()
        assert session.player is not None
        assert session.player.hp > 0
        assert session.level is not None

    def test_game_over_on_death(self):
        session = GameSession()
        session.new_game()
        session.player.hp = 0
        assert not session.player.is_alive()

    def test_save_roundtrip(self, tmp_path):
        session = GameSession()
        session.new_game()
        store = SessionStore(path=str(tmp_path / "test_save.json"))
        store.save(session)
        loaded = GameSession()
        loaded.player = Player()
        assert store.load(loaded)
        assert loaded.player.gold == session.player.gold


class TestRecords:
    def test_record_from_session(self):
        session = GameSession()
        session.new_game()
        session.current_level_num = 3
        session.player.gold = 50
        record = GameRecord.from_session(session)
        assert record.treasure_collected == 50
        assert record.level_reached == 3

    def test_record_from_empty_player(self):
        session = GameSession()
        record = GameRecord.from_session(session)
        assert record.treasure_collected == 0
