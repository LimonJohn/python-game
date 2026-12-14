# Боевая система и баланс

## Формулы (README_RUS.md: 187-189)

### Попадание

```
hit = random(0, 99) < (attacker_agility - defender_agility + 50)
```

- chance `clamp(0, 100)`
- при равной ловкости (10 vs 10): 50% шанс

### Урон

```
damage = max(1, strength + weapon_bonus)
```

- **Исправлено:** в /Tmp/ было `strength + strength * random` (двойной strength)
- weapon_bonus = `weapon.value` (только если атакующий — Player с оружием)

### Treasure drop

```
base = (hostility + strength + agility + max_health) // 4
gold = base ± random(0, base//2)
```

## resolve_combat (combat.py)

```python
resolve_combat(attacker, defender, is_player_attacking) → (hit, died, damage)
```

### Специальные механики

| Механика | Условие | Эффект |
|----------|---------|--------|
| Vampire miss | `isinstance(attacker, Vampire)` + `first_attack_miss` | Первая атака всегда промах (сбрасывается после) |
| Ogre auto-hit | `isinstance(attacker, Ogre)` + `attack_cooldown == 0` | Гарантированное попадание, после атаки cooldown=1 |
| Ogre rest | `attack_cooldown > 0` | Отдыхает (хода нет), cooldown-- |

### Vampire drain

```
drain = random(5, 15)
player.max_hp -= drain
player.hp = min(hp, max_hp)
```

### SnakeMage sleep

```
30% шанс → player.is_sleeping = max(sleeping, 1)
```

Проснувшийся игрок пропускает ход.

### Ogre cooldown

```
После авто-атаки → attack_cooldown = 1
На следующем ходу → cooldown > 0, отдыхает (не двигается)
Когда cooldown == 0 → снова гарантированное попадание
```

## XP система

```
xp_gain = max(1, 7 + 0.1 * (enemy.max_health - player.max_hp))
```

Level-up:
- `exp_to_next = level * 10`
- +5 max_hp, +1 agility, +1 strength
- **HP не восстанавливается** после level-up

## Баланс (Elinor's rework)

### Player стартовые stats

| Стат | Значение |
|------|----------|
| max_hp | 100 |
| hp | 100 |
| agility | 10 |
| strength | 15 |

### Enemy scaling (quadratic)

```
scale = 1 + 0.02 * (level_number - 1) ** 2
max_health *= scale
strength *= scale
agility = max(1, agility * scale // 2)    # agi растёт медленнее
hostility *= scale
```

### Scaling предметов

```
value = int(base_value * (0.5 + 1.5 * level_number))
```

### Auto-balance (bonus item effect, task 7)

Food/Elixir/Scroll: эффект ×2 при `player.hp * 2 < player.max_hp`.
