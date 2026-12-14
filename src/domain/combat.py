"""Combat system: hit/damage/special abilities."""
from __future__ import annotations

import random
from typing import TYPE_CHECKING

from .enemy import Enemy, Ogre, SnakeMage, Vampire
from .item import Weapon
from .player import Player

if TYPE_CHECKING:
    pass


def roll_for_hit(attacker_agility: int, defender_agility: int) -> bool:
    """hit = random(0,100) < (att_agi - def_agi + 50)"""
    chance = max(0, min(100, attacker_agility - defender_agility + 50))
    return random.randint(0, 99) < chance


def resolve_combat(attacker, defender, is_player_attacking: bool = True) -> tuple[bool, bool, int]:
    """
    Returns (hit_occurred, defender_died, damage_dealt).
    FIX: /Tmp/ doubled strength — base_damage=strength AND strength_modifier=strength.
    Correct: damage = strength + weapon_bonus.
    """
    att_agi = getattr(attacker, 'agility', 10)
    def_agi = getattr(defender, 'agility', 10)

    match attacker:
        case Vampire(first_attack_miss=True):
            attacker.first_attack_miss = False
            return False, False, 0
        case Ogre(attack_cooldown=0):
            hit = True
        case _:
            hit = roll_for_hit(att_agi, def_agi)

    if not hit:
        return False, False, 0

    strength = getattr(attacker, 'strength', 1)
    weapon_bonus = 0
    if is_player_attacking and isinstance(attacker, Player):
        if attacker.weapon and isinstance(attacker.weapon, Weapon):
            weapon_bonus = attacker.weapon.value

    damage = max(1, strength + weapon_bonus)

    if hasattr(defender, 'take_damage'):
        defender.take_damage(damage)
    died = _is_dead(defender)
    match attacker:
        case Ogre(attack_cooldown=0):
            handle_ogre_cooldown(attacker)

    return True, died, damage


def _is_dead(entity) -> bool:
    if hasattr(entity, 'hp'):
        return entity.hp <= 0
    if hasattr(entity, 'health'):
        return entity.health <= 0
    return False


def handle_vampire_drain(vampire: Vampire, player: Player) -> int:
    """Drains 5-15 max_hp on hit. Returns drain amount."""
    drain = random.randint(5, 15)
    player.max_hp = max(1, player.max_hp - drain)
    player.hp = min(player.hp, player.max_hp)
    return drain


def handle_snake_sleep(snake: SnakeMage, player: Player) -> bool:
    """30% chance to sleep player 1 turn. Returns True if slept."""
    if random.random() < snake.sleep_chance:
        player.is_sleeping = max(player.is_sleeping, 1)
        return True
    return False


def handle_ogre_cooldown(ogre: Ogre) -> None:
    """After ogre attacks — rest 1 turn, then guaranteed counter."""
    ogre.attack_cooldown = 1


def get_treasure_drop(enemy: Enemy) -> int:
    base = (enemy.hostility + enemy.strength + enemy.agility + enemy.max_health) // 4
    variance = random.randint(-base // 2, base // 2)
    return max(1, base + variance)
