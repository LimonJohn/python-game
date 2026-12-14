# Враги и AI

## Типы врагов (enemy.py)

| Тип | Char | Color | Базовые статы (HP/AGI/STR/HOST) | Особенность |
|-----|------|-------|--------------------------------|-------------|
| Zombie | `z` | green | 70 / 2 / 7 / 5 | Default AI |
| Vampire | `v` | red | 100 / 15 / 10 / 15 | Первая атака всегда промах; drain max_hp |
| Ghost | `g` | white | 30 / 20 / 5 / 3 | 30% телепорт; невидимость |
| Ogre | `O` | yellow | 150 / 4 / 20 / 8 | Guaranteed hit с cooldown 1; ходит на 2 клетки |
| SnakeMage | `s` | white | 50 / 25 / 8 / 18 | Диагональное движение; 30% усыпление |
| Mimic | `m` | white | 120 / 18 / 4 / 2 | Маскируется под `$` до приближения |

### Enemy scaling при спавне

```python
scale = 1 + 0.02 * (level_num - 1) ** 2
```

Все статы умножаются на scale. Agility дополнительно `// 2`.

### Доступность по уровням

| Уровень | Появляется |
|---------|-----------|
| 1+ | Zombie |
| 2+ | Vampire |
| 4+ | Ghost |
| 6+ | Ogre |
| 8+ | SnakeMage |
| 10+ | Mimic |

## AI паттерны (enemy_ai.py)

### Общая логика

```python
EnemyAI.get_move(enemy, player, walkable, rooms) → (dx, dy)
```

- `walkable: list[list[bool]]` — карта проходимости
- `rooms: list[Room]` — для Ghost teleport

### BFS pathfinding (`_find_shortest_path`)

Поиск кратчайшего пути от (sx, sy) к (tx, ty) через walkable.
- Использует `collections.deque` (BFS)
- Возвращает `(dx, dy)` первого шага
- При отсутствии пути → `_random_walk`

### Паттерны

#### Default (Zombie, Vampire)
```
Если в радиусе hostility → BFS к игроку
Иначе → random walk
```

#### Ghost
```
30% шанс: телепорт в центр случайной комнаты + невидимость
Иначе:
  Если не в радиусе → toggle visibility (invisible = not invisible)
  Если в радиусе → visible + BFS к игроку
```

#### Ogre
```
Если cooldown > 0 → отдых (cooldown--)
Если не в радиусе → random walk
Иначе → BFS к игроку, может пройти 2 клетки за ход
```

#### SnakeMage
```
Если в радиусе → BFS к игроку
Иначе → диагональное движение (flip direction каждый ход)
Fallback: random walk
```

#### Mimic
```
Если disguised:
  Если игрок очень близко (hostility*0.4) → раскрыться (char='m')
  Иначе → стоит на месте
Иначе → BFS к игроку или random walk
```

### update_all

`EnemyAI.update_all(level, player) → list[(Enemy, hit, damage)]`

- Строит walkable из `level.floors`
- Для каждого живого врага: get_move + коллизия с игроком
- При перемещении переносит entity между room.entities

## Враги как сущности (enemy.py)

```python
@dataclass
class Enemy(Entity):
    enemy_type: EnemyType
    health: int
    max_health: int
    agility: int
    strength: int
    hostility: int
```

- `is_alive() → health > 0`
- `take_damage(damage)` — уменьшает health
- `scale_stats(level_num)` — квадратичный скейлинг
