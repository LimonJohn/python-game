# Presentation-слой (curses)

## GameWindow (game_window.py)

Тонкая обёртка над `curses.stdscr`. Всегда используется через `curses.wrapper`.

```python
win = GameWindow(stdscr)  # stdscr приходит из curses.wrapper
```

### Color pairs

| ID | Name | FG | BG |
|----|------|----|----|
| 0 | Default | default | default |
| 1 | RED | RED | BLACK |
| 2 | GREEN | GREEN | BLACK |
| 3 | YELLOW | YELLOW | BLACK |
| 4 | BLUE | BLUE | BLACK |
| 5 | MAGENTA | MAGENTA | BLACK |
| 6 | CYAN | CYAN | BLACK |
| 7 | WHITE | WHITE | BLACK |
| 8 | REVERSE | BLACK | WHITE |

### Методы

- `attr(pair) → curses.color_pair(pair)` — безопасно, без цветов если не поддерживается
- `size() → (rows, cols)`
- `clear()`, `refresh()`
- `addch(y, x, ch, pair)` — с bounds check + try/except curses.error
- `addstr(y, x, text, pair)` — с обрезкой `text[:cols-x]`
- `getch() → int`, `nodelay(flag)`

## Renderer (renderer.py)

### Основной цикл отрисовки

```python
renderer.draw(session):
    1. _update_fog(level, player)
    2. _draw_map(level, rows, cols)
    3. _draw_entities(level, player, rows, cols)
    4. _draw_player(player, rows, cols)
    5. _draw_hud(session, rows, cols)
    6. _draw_messages(session.messages, rows, cols)
```

### Туман войны (FogState)

```python
HIDDEN  = 0  # не отображается
VISITED = 1  # только стены (#)
VISIBLE = 2  # стены + пол + акторы
```

#### update_fog

- Если игрок **в комнате**: вся комната VISIBLE, остальные комнаты → VISITED
- Если игрок **в коридоре**: Bresenham LOS в радиусе 5 клеток

#### Bresenham LOS

```python
_has_los(level, x0, y0, x1, y1) → bool
```

Стандартный алгоритм Брезенхэма. Если на линии есть стена → LOS blocked.

### Отрисовка карты (_draw_map)

| Tile | Hidden | Visited | Visible |
|------|--------|---------|---------|
| Wall `#` | — | `#` white | `#` white |
| Floor `.` | — | `#` white | `.` |
| Door `+` | — | — | `+` yellow |
| Exit `>` | — | — | `>` yellow |
| Corridor ` ` | — | — | ` ` |

### Отрисовка сущностей (_draw_entities)

- Обходит все комнаты, все entity
- Показывает только если клетка VISIBLE
- Ghost: скрыт если `is_invisible`
- Mimic: показывается как `$` (yellow) если `is_disguised`

### HUD

```
HP:80/100 STR:15 AGI:10 LVL:1 XP:0 GOLD:50 Lv:1/21
Bag: F:2 E:1 S:0 W:1  Wpn:)+5
```

### Меню и экраны

- `draw_main_menu(has_save, rows, cols)` — N/C/R/Q
- `draw_inventory_menu(session, item_type, rows, cols)` — выбор предмета 1-9
- `draw_records(records, rows, cols)` — таблица рекордов
- `draw_game_over(won, gold, level, rows, cols)` — YOU WIN / GAME OVER

### Специальные возможности

- Ghost invisible: не рисуется, но может атаковать
- Mimic disguised: рисуется как `$` (желтый), не двигается, раскрывается при приближении

## Управление (main.py)

| Клавиша | Действие |
|---------|----------|
| `W A S D` | Движение / атака |
| `h` | Выбор оружия (1-9 = equip, 0 = unequip) |
| `j` | Еда (лечение) |
| `k` | Эликсир (бафф) |
| `e` | Свиток (бафф) |
| `Q` | Save & Quit |
| `N` | Новая игра |
| `C` | Продолжить |
| `R` | Рекорды |

## Важные ограничения

- `curses.wrapper(main)` — **единственный** способ инициализации
- `GameWindow.addch/addstr` — не кидают исключения при выходе за границы
- HUD резервирует 3 нижних строки экрана (rows - 3)
