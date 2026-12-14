# Domain-слой — справочник

## Entity (`entity.py`)

Базовый класс всех игровых объектов.

```python
@dataclass
class Entity:
    x: int = 0
    y: int = 0
    char: str = "?"
    color: int = 7
```

Методы: `move(dx, dy)`, `set_position(x, y)`, `get_position() → (x, y)`.

## Room (`room.py`)

Прямоугольная комната на уровне.

```python
@dataclass
class Room:
    x, y, width, height: int
    entities: list[Entity]        # все сущности в комнате
    is_explored: bool             # посещена ли игроком
    is_start: bool                # стартовая комната
    is_end: bool                  # комната с выходом
```

Методы: `add_entity`, `remove_entity`, `is_point_inside(x, y)`, `get_center()`.

## Corridor (`corridor.py`)

Соединяет две комнаты.

```python
@dataclass
class Corridor:
    room_a: Room
    room_b: Room
    path: list[tuple[int, int]]   # список клеток коридора
```

Методы: `get_path()`, `is_point_on_corridor(x, y)`.

## Player (`player.py`)

Игрок с per-type инвентарём (словарь `int → list[Item]` по `ItemType.value`).

### Battle stats

| Поле | Старт | Описание |
|------|-------|----------|
| `max_hp` | 100 | Максимальное HP |
| `hp` | 100 | Текущее HP |
| `agility` | 10 | Ловкость (hit chance) |
| `strength` | 15 | Сила (базовый урон) |
| `weapon` | None | Экипированное оружие |
| `armor` | 0 | Броня |

### Inventory

- `inventory: dict[int, list[Item]]` — по `ItemType.value`, макс 9/тип
- `Treasure` → в `Player.gold`, не в инвентарь
- `items_of_type(type) → list[Item]`
- `add_to_inventory(item) → bool` (False если full)
- `remove_from_inventory(item) → bool`
- `is_inventory_full() → bool`

### Weapon equip

- `equip_weapon(weapon)` — старое оружие → в инвентарь (или теряется)
- `unequip_weapon() → bool` — снять оружие (False если bag full)

### Level-up

- `exp_to_next_level() → level * 10`
- `add_experience(amount) → leveled` — добавляет XP, level-up: `max_hp+=5, agi+=1, str+=1` (HP не восстанавливается)

### Effects

- `tick_effects()` — уменьшает длительность активных эликсиров, ревертит статы
- `tick_sleep() → bool` — true если спит (ход пропускается)

## GameSession (`game_session.py`)

Центральный класс, управляющий игровым циклом.

```python
class GameSession:
    current_level_num: int      # 1-21
    level: Level | None
    player: Player | None
    is_over: bool
    is_won: bool
    messages: list[str]
    level_seed: int              # для детерминированной генерации
```

### Основные методы

- `new_game()` — создаёт Player и загружает уровень 1
- `do_move(direction)` — ход игрока: движение / атака, затем enemy_turn
- `do_use_item(item_type, index)` — использовать предмет
- `unequip_weapon()` — снять оружие

### Игровой цикл

1. `do_move`: проверка сна → движение или атака → подбор предметов → проверка выхода → tick_effects → enemy_turn
2. `do_use_item`: использование → tick_effects → enemy_turn
3. enemy_turn: `EnemyAI.update_all()` → resolve_combat для коллизий

**Полное HP** при входе на новый уровень (`player.hp = player.max_hp`).

### Максимум уровней

`MAX_LEVELS = 21` — после 21-го выхода победа.
