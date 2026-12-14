# Архитектура

## Трёхслойная архитектура

Строгое разделение по слоям: **domain** не импортирует presentation или datalayer.

```
src/main.py  ← точка входа (оркестратор)
     ├── domain/        # бизнес-логика
     ├── presentation/  # curses (только импорт domain)
     └── datalayer/     # JSON (только импорт domain)
```

## Слой domain (src/domain/)

Чистая бизнес-логика, никаких зависимостей на curses или файловую систему.

### Ключевые классы

| Класс | Файл | Роль |
|-------|------|------|
| `Entity` | `entity.py` | Базовый датакласс (x, y, char, color) |
| `Room` | `room.py` | Комната: координаты, список entities |
| `Corridor` | `corridor.py` | Коридор между двумя комнатами |
| `Item`, `Treasure`, `Food`, `Elixir`, `Scroll`, `Weapon` | `item.py` | Предметы, каждый с методом `use(player)` |
| `ItemType` | `item.py` | Enum: TREASURE, FOOD, ELIXIR, SCROLL, WEAPON |
| `Player` | `player.py` | Игрок: stats, per-type инвентарь, level-up |
| `Enemy`, `Zombie`, `Vampire`, `Ghost`, `Ogre`, `SnakeMage`, `Mimic` | `enemy.py` | Враги с уникальными характеристиками |
| `EnemyType` | `enemy.py` | Enum типов врагов |
| `resolve_combat` | `combat.py` | Функция боя: hit formula, damage, specials |
| `EnemyAI` | `enemy_ai.py` | Статические методы AI + BFS pathfinding |
| `LevelGenerator` | `level_generator.py` | Генерация 3x3 + spanning tree + L-коридоры |
| `Level` | `level.py` | Уровень: комнаты, коридоры, стены, пол |
| `EntitySpawner` | `entity_spawner.py` | Размещение врагов/предметов в комнатах |
| `GameSession` | `game_session.py` | Игровой цикл: turn, combat, level transition |

### Зависимости внутри domain

```
Entity
  ├── Player (has inventory, weapon, stats)
  ├── Item → Treasure, Food, Elixir, Scroll, Weapon
  └── Enemy → Zombie, Vampire, Ghost, Ogre, SnakeMage, Mimic

Room: содержит list[Entity]
Corridor: соединяет 2 Room

Level: содержит list[Room], list[Corridor]
  ├── LevelGenerator: создаёт Level
  ├── EntitySpawner: наполняет Level сущностями
  └── EnemyAI: двигает врагов по Level

GameSession: оркеструет Player + Level + EnemyAI + combat
```

## Слой presentation (src/presentation/)

Только curses, получает данные из domain через GameSession.

| Класс | Роль |
|-------|------|
| `GameWindow` | Тонкая обёртка над curses.stdscr (color pairs, addch/addstr safe) |
| `Renderer` | Отрисовка: карта, туман войны, HUD, меню, рекорды |

**Важно:** `curses.wrapper()` — единственный корректный способ инициализации.
`curses.initscr()` напрямую НЕ используется.

## Слой datalayer (src/datalayer/)

JSON-файлы в рабочей директории.

| Класс | Файл | Роль |
|-------|------|------|
| `SessionStore` | `session_store.py` | Save/load полного состояния GameSession |
| `GameRecord` | `records.py` | Датакласс записи рекорда |
| `RecordManager` | `records.py` | CRUD для таблицы рекордов (JSON, sorted by gold) |

## Точка входа (src/main.py)

`curses.wrapper(_curses_main)` → `main_menu()` → `run_game()`.

Основной цикл: `key → session.do_move() / do_use_item() → renderer.draw()`.
