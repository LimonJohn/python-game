# Сохранение, загрузка и рекорды

## SessionStore (session_store.py)

```python
store = SessionStore(path="game_session.json")
```

### Методы

| Метод | Описание |
|-------|----------|
| `has_save() → bool` | Проверяет существование файла |
| `save(session)` | Сериализует GameSession в JSON |
| `load(session) → bool` | Восстанавливает GameSession из JSON |
| `delete()` | Удаляет файл сохранения |

### Сохраняемые данные

- `current_level_num`, `level_seed`
- Player: position, stats, gold, experience, level, inventory, weapon
- Entities: position, stats для каждого врага/предмета (по комнатам)

### Формат JSON

```json
{
  "current_level_num": 5,
  "level_seed": 123456789,
  "player": {
    "x": 10, "y": 5,
    "max_hp": 120, "hp": 80,
    "agility": 14, "strength": 18,
    "gold": 250, "experience": 45, "level": 3,
    "hits_landed": 15, "hits_missed": 8,
    "steps_taken": 120, "enemies_defeated": 7,
    "items_used": {"food": 2, "elixir": 1, "scroll": 0},
    "inventory": [...],
    "weapon": {...} | null
  },
  "entities": [
    {"room_idx": 2, "kind": "enemy", "type": "ZOMBIE", ...},
    {"room_idx": 5, "kind": "item", "type": "FOOD", ...}
  ]
}
```

### Детерминированное восстановление

`level_seed` сохраняется, при `_load_level` уровень генерируется идентично, затем восстанавливаются позиции и состояния всех сущностей.

### Автосохранение

- После каждого хода (движение / использование предмета), если `not is_over`
- При `Q` (Save & Quit): сохраняется без записи рекорда, без удаления сейва
- При победе/смерти: рекорд записывается, сейв удаляется

## Records (records.py)

### GameRecord

```python
@dataclass
class GameRecord:
    date: str                       # ISO timestamp
    level_reached: int              # последний уровень
    treasure_collected: int         # всего золота
    enemies_defeated: int           # убито врагов
    items_used: dict[str, int]      # {"food": N, "elixir": N, "scroll": N}
    hits_landed: int
    hits_missed: int
    steps_taken: int
    player_max_hp: int
    player_agility: int
    player_strength: int
```

Создаётся из завершённой сессии: `GameRecord.from_session(session)`.

### RecordManager

```python
manager = RecordManager(path="game_records.json")
```

- `records: list[GameRecord]` — все записи в памяти
- `add(record)` — добавляет и сохраняет в JSON
- `best(count=10)` — top-10 по treasure (сортировка: gold DESC, level DESC)
- `save()` / `_load()` — чтение/запись JSON

### Формат records.json

```json
[
  {
    "date": "2026-06-25T22:30:00",
    "level_reached": 12,
    "treasure_collected": 1450,
    "enemies_defeated": 34,
    "items_used": {"food": 5, "elixir": 3, "scroll": 1},
    "hits_landed": 68,
    "hits_missed": 23,
    "steps_taken": 450,
    "player_max_hp": 180,
    "player_agility": 18,
    "player_strength": 22
  }
]
```

### Обработка ошибок

- OSError при save: `print(f"Warning: failed to save ...", file=sys.stderr)`
- JSONDecodeError / OSError при load: пустой список / False
