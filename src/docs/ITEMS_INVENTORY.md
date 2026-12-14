# Предметы и инвентарь

## Типы предметов (item.py)

```python
class ItemType(Enum):
    TREASURE = auto()  # $
    FOOD     = auto()  # %
    ELIXIR   = auto()  # !
    SCROLL   = auto()  # ?
    WEAPON   = auto()  # )
```

| Тип | Char | Color | Назначение |
|-----|------|-------|-----------|
| TREASURE | `$` | yellow | Увеличивает gold (не идёт в инвентарь) |
| FOOD | `%` | green | Восстанавливает HP |
| ELIXIR | `!` | magenta | Временный/+постоянный бафф stat |
| SCROLL | `?` | blue | Постоянный бафф stat |
| WEAPON | `)` | cyan | Экипируется, увеличивает урон |

## Инвентарь (player.py)

### Структура

```python
inventory: dict[int, list[Item]] = {
    ItemType.FOOD.value:    [Food, ...],   # макс 9
    ItemType.ELIXIR.value:  [Elixir, ...], # макс 9
    ItemType.SCROLL.value:  [Scroll, ...], # макс 9
    ItemType.WEAPON.value:  [Weapon, ...], # макс 9
}
```

- `Treasure` → сразу в `player.gold`, не в инвентарь
- Максимум **9 предметов на тип** (не 9 всего)
- При попытке добавить в полный bag → сообщение "Backpack full"

### Использование предметов

| Клавиша | Тип | Эффект |
|---------|-----|--------|
| `h` | WEAPON | Выбор оружия (меню 1-9), `0` = снять |
| `j` | FOOD | `heal(value)` ×2 при HP<50%max |
| `k` | ELIXIR | Бафф stat на `duration` ходов или постоянный |
| `e` | SCROLL | Постоянный бафф stat |

### Weapon equip

```python
equip_weapon(weapon):
    if есть старое оружие:
        положить в bag WEAPON (или потерять, если bag полон)
    self.weapon = new_weapon

unequip_weapon() → bool:
    if bag WEAPON не полон:
        положить weapon в bag, self.weapon = None
        return True
    return False  # bag полон
```

### Auto-balance (task 7)

Food/Elixir/Scroll: эффект ×2 при `player.hp * 2 < player.max_hp`.

### Items Used tracking

```python
player.items_used = {"food": 0, "elixir": 0, "scroll": 0}
```

Увеличивается при успешном использовании (consumed = True, Weapon не consumed).

## Спавн предметов (entity_spawner.py)

```python
count = max(2, 6 - level // 5)   # меньше на глубоких уровнях
```

Распределение:
| Тип | Шанс | Value |
|-----|------|-------|
| Food | 45% | `random(5*lv, 15*lv)` |
| Elixir | 20% | `random(lv, 3*lv)` + stat + duration |
| Scroll | 15% | `random(lv, 2*lv)` + stat |
| Weapon | 20% | `random(lv, 10*lv)` |

## Treasure drop с врага

```python
base = (hostility + strength + agility + max_health) // 4
gold = max(1, base ± random(0, base//2))
```
