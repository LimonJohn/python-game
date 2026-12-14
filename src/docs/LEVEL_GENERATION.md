# Генерация уровня

## LevelGenerator (level_generator.py)

Генерирует уровень на сетке 3×3 секций с комнатами, соединёнными L-коридорами.

### Параметры

```python
LevelGenerator(width=80, height=24, seed=None)
```

- `seed` — для детерминированной генерации (передаётся из GameSession.level_seed)
- Генератор использует `random.seed(seed + level_number * 1000)`

### Алгоритм

#### 1. Сетка 3×3 секций

```
+-------+-------+-------+
| sec 0 | sec 1 | sec 2 |
+-------+-------+-------+
| sec 3 | sec 4 | sec 5 |
+-------+-------+-------+
| sec 6 | sec 7 | sec 8 |
+-------+-------+-------+
```

- `section_width = width // 3`, `section_height = height // 3`
- В каждой секции: случайный размер комнаты `(5-12) × (4-8)`
- Случайная позиция в секции (margin 1 клетка)

#### 2. Spanning tree + extra edges

```
Соседи по сетке: горизонтальные + вертикальные
Spanning tree: random BFS/DFS (старт с комнаты 0)
Extra edges: 1-2 случайных ребра (для циклов)
```

#### 3. L-коридоры

```
Соединение центров комнат:
  случайно: H→V или V→H
  path = [(x1, y1), ..., (x2, y2)]
  дедупликация с сохранением порядка
```

#### 4. Start / End room

- `start_room = rooms[0]` (первая, левый верхний угол)
- `end_room = rooms[8]` (последняя, правый нижний)
- `is_start`, `is_end` флаги

#### 5. Tiles

- Стены: border клетки комнат (`#`)
- Пол: interior клетки комнат (`.`)
- Двери: точки пересечения коридора со стенами (`+`)
- Коридоры: добавляются в floors
- Выход: центр end_room (`>`)

## Level (level.py)

```python
@dataclass
class Level:
    level_number: int
    width: int = 80
    height: int = 24
    seed: int | None = None
    rooms: list[Room]
    corridors: list[Corridor]
    start_room: Room | None
    end_room: Room | None
    walls: set[tuple[int, int]]
    floors: set[tuple[int, int]]
    doors: list[tuple[int, int]]
```

- `is_walkable(x, y) → (x,y) in floors`
- `is_wall(x, y) → (x,y) in walls`
- `get_room_at(x, y) → Room | None`
- `get_exit_pos() → (x, y) | None`
- `mark_explored(x, y)` — устанавливает `room.is_explored = True`

## EntitySpawner (entity_spawner.py)

```python
spawner = EntitySpawner(level)
spawner.spawn_all()  # враги + предметы
```

- Враги: от 1 до `max(1, difficulty//2)` на комнату (кроме start)
- Предметы: `max(2, 6 - level//5)` штук на уровень
- Свободная позиция: random в комнате, не на занятой клетке

## Seed и детерминизм

```python
level_seed = random.randint(0, 2**31 - 1)  # при new_game
Level(level_number=N, seed=level_seed)      # детерминированно
```

При save/load seed сохраняется, уровень восстанавливается идентично.
