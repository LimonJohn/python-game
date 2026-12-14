# Roguelike (Python + curses) — документация

Консольный roguelike на Python 3.10+ с использованием curses.
Архитектура: **domain / presentation / datalayer**. Domain не зависит от верхних слоёв; datalayer и presentation зависят от domain.

## Навигация

| Документ | Описание |
|----------|---------|
| [ARCHITECTURE.md](ARCHITECTURE.md) | Общая архитектура, слои, зависимости |
| [DOMAIN.md](DOMAIN.md) | Domain-слой: все сущности и бизнес-логика |
| [COMBAT_BALANCE.md](COMBAT_BALANCE.md) | Боевая система, формулы, баланс опыта |
| [ENEMIES_AI.md](ENEMIES_AI.md) | Типы врагов, AI-паттерны, BFS-поиск пути |
| [ITEMS_INVENTORY.md](ITEMS_INVENTORY.md) | Предметы, инвентарь (per-type, 9/тип) |
| [LEVEL_GENERATION.md](LEVEL_GENERATION.md) | Генерация уровня: 3x3, spanning tree, L-коридоры |
| [SAVE_LOAD.md](SAVE_LOAD.md) | Сериализация, сохранение/загрузка, таблица рекордов |
| [PRESENTATION.md](PRESENTATION.md) | curses-рендер, туман войны, HUD, меню |

## Быстрый старт

```bash
# Установка
python -m venv .venv
source .venv/bin/activate    # Linux/macOS
.venv\Scripts\activate       # Windows
pip install -r requirements.txt -r requirements-dev.txt

# Запуск
python src/main.py

# Тесты
pytest src/tests/ -v

# Линтер
ruff check src/
```

## Структура проекта

```
src/
  __init__.py
  main.py                     # Точка входа, curses.wrapper
  domain/                     # Бизнес-логика
    entity.py                 # Базовый класс Entity
    room.py                   # Комната
    corridor.py               # Коридор
    item.py                   # Предметы (5 типов)
    player.py                 # Игрок (per-type инвентарь)
    enemy.py                  # Враги (6 типов)
    combat.py                 # Боевая система
    enemy_ai.py               # AI врагов (BFS, 5 паттернов)
    level_generator.py        # Генератор уровня
    level.py                  # Уровень
    entity_spawner.py         # Спавнер сущностей
    game_session.py           # Игровая сессия (turn-based loop)
  presentation/               # curses-рендер
    game_window.py            # Тонкая обёртка curses
    renderer.py               # Рендер, туман войны, HUD, меню
  datalayer/                  # JSON-сохранение
    session_store.py          # Сохранение/загрузка сессии
    records.py                # Таблица рекордов
  docs/                       # Документация (текущая папка)
tests/
  test_smoke.py               # 11 smoke-тестов
pyproject.toml                # ruff + pytest
```

## Системные требования

- Python **3.10+** (PEP 604: `X | None`, `list[X]`, `dict[K,V]`)
- **Linux/macOS**: curses встроен
- **Windows**: `windows-curses==2.4.2` (в `requirements.txt`)
