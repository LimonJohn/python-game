"""Renderer: draws level, actors, HUD, fog of war using curses."""
from __future__ import annotations

from typing import TYPE_CHECKING

from ..domain.enemy import Ghost, Mimic
from ..domain.item import ItemType
from .game_window import GameWindow

if TYPE_CHECKING:
    from ..domain.game_session import GameSession
    from ..domain.level import Level
    from ..domain.player import Player


# Tile characters
CH_WALL      = '#'
CH_FLOOR     = '.'
CH_CORRIDOR  = ' '
CH_EXIT      = '>'
CH_PLAYER    = '@'


class FogState:
    HIDDEN  = 0
    VISITED = 1
    VISIBLE = 2


class Renderer:
    def __init__(self, window: GameWindow) -> None:
        self.win = window
        self._fog: dict[tuple[int, int], int] = {}

    # ------------------------------------------------------------------ main draw
    def draw(self, session: GameSession) -> None:
        self.win.clear()
        if session.level is None or session.player is None:
            self.win.refresh()
            return

        rows, cols = self.win.size()
        level = session.level
        player = session.player

        self._update_fog(level, player)
        self._draw_map(level, rows, cols)
        self._draw_entities(level, player, rows, cols)
        self._draw_player(player, rows, cols)
        self._draw_hud(session, rows, cols)
        self._draw_messages(session.messages, rows, cols)
        self.win.refresh()

    # ------------------------------------------------------------------ fog
    def _update_fog(self, level: Level, player: Player) -> None:
        px, py = player.x, player.y
        room = level.get_room_at(px, py)

        if room:
            # reveal entire current room
            for ry in range(room.y, room.y + room.height):
                for rx in range(room.x, room.x + room.width):
                    self._fog[(rx, ry)] = FogState.VISIBLE
            # downgrade previously visible other rooms to VISITED
            for r in level.rooms:
                if r is room:
                    continue
                if self._fog.get(r.get_center()) == FogState.VISIBLE:
                    for ry in range(r.y, r.y + r.height):
                        for rx in range(r.x, r.x + r.width):
                            if self._fog.get((rx, ry)) == FogState.VISIBLE:
                                self._fog[(rx, ry)] = FogState.VISITED
        else:
            # in corridor: Bresenham line-of-sight, short radius
            self._reveal_corridor(level, px, py)

    def _reveal_corridor(self, level: Level, px: int, py: int,
                          radius: int = 5) -> None:
        for dx in range(-radius, radius + 1):
            for dy in range(-radius, radius + 1):
                tx, ty = px + dx, py + dy
                if level.is_walkable(tx, ty) and self._has_los(level, px, py, tx, ty):
                    state = self._fog.get((tx, ty), FogState.HIDDEN)
                    if state < FogState.VISIBLE:
                        self._fog[(tx, ty)] = FogState.VISIBLE

    @staticmethod
    def _has_los(level: Level, x0: int, y0: int, x1: int, y1: int) -> bool:
        """Bresenham line visibility."""
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        cx, cy = x0, y0
        while (cx, cy) != (x1, y1):
            if level.is_wall(cx, cy):
                return False
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                cx += sx
            if e2 < dx:
                err += dx
                cy += sy
        return True

    # ------------------------------------------------------------------ map draw
    def _draw_map(self, level: Level, rows: int, cols: int) -> None:
        for (x, y), state in self._fog.items():
            if state == FogState.HIDDEN or y >= rows - 3 or x >= cols:
                continue
            if (x, y) in level.walls:
                ch = CH_WALL
                pair = GameWindow.COLOR_WHITE if state == FogState.VISIBLE else 0
            elif (x, y) in level.doors:
                ch = '+'
                pair = GameWindow.COLOR_YELLOW if state == FogState.VISIBLE else 0
            elif level.is_exit(x, y):
                ch = CH_EXIT
                pair = GameWindow.COLOR_YELLOW
            elif (x, y) in level.floors:
                if state == FogState.VISITED:
                    ch = CH_WALL   # visited rooms show only walls
                    pair = 0
                else:
                    ch = CH_FLOOR
                    pair = 0
            else:
                continue
            self.win.addch(y, x, ch, pair)

    # ------------------------------------------------------------------ entities
    def _draw_entities(self, level: Level, player: Player,
                        rows: int, cols: int) -> None:
        for room in level.rooms:
            for entity in room.entities:
                ex, ey = entity.x, entity.y
                if ey >= rows - 3 or ex >= cols:
                    continue
                if self._fog.get((ex, ey), FogState.HIDDEN) < FogState.VISIBLE:
                    continue
                # Ghost invisible logic
                if isinstance(entity, Ghost) and entity.is_invisible:
                    continue
                # Mimic disguised shows as item char
                if isinstance(entity, Mimic) and entity.is_disguised:
                    self.win.addch(ey, ex, '$', GameWindow.COLOR_YELLOW)
                    continue
                self.win.addch(ey, ex, entity.char, entity.color)

    def _draw_player(self, player: Player, rows: int, cols: int) -> None:
        if 0 <= player.y < rows - 3 and 0 <= player.x < cols:
            self.win.addch(player.y, player.x, CH_PLAYER, GameWindow.COLOR_GREEN)

    # ------------------------------------------------------------------ HUD
    def _draw_hud(self, session: GameSession, rows: int, cols: int) -> None:
        p = session.player
        hud_y = rows - 3
        bar = (
            f"HP:{p.hp}/{p.max_hp} "
            f"STR:{p.strength} AGI:{p.agility} "
            f"LVL:{p.level} XP:{p.experience} "
            f"GOLD:{p.gold} "
            f"Lv:{session.current_level_num}/21"
        )
        self.win.addstr(hud_y, 0, bar[:cols], GameWindow.COLOR_CYAN)

        # inventory summary row (per-type bag counts)
        bag_counts = {}
        for it_val, bag in p.inventory.items():
            bag_counts[ItemType(it_val).name[0]] = len(bag)
        parts = " ".join(f"{k}:{v}" for k, v in bag_counts.items())
        inv_str = f"Bag: {parts}" if bag_counts else "Bag: empty"
        wpn = f"  Wpn:{p.weapon.char}+{p.weapon.value}" if p.weapon else ""
        self.win.addstr(hud_y + 1, 0, (inv_str + wpn)[:cols], GameWindow.COLOR_WHITE)

    def _draw_messages(self, messages: list, rows: int, cols: int) -> None:
        msg = " | ".join(messages[-3:]) if messages else ""
        self.win.addstr(rows - 1, 0, msg[:cols], GameWindow.COLOR_YELLOW)

    # ------------------------------------------------------------------ menus
    def draw_inventory_menu(self, session: GameSession, item_type,
                             rows: int, cols: int) -> None:
        """Draw item selection sub-menu. item_type: ItemType enum."""
        items = session.player.items_of_type(item_type)
        self.win.clear()
        title = f"Select {item_type.name}: 1-{len(items)} | Cancel: Q, 0"
        if item_type.name == 'WEAPON':
            title = f"Equip&Drop WEAPON: 1-{len(items)} | Cancel: Q"
        self.win.addstr(0, 0, title, GameWindow.COLOR_CYAN)
        for idx, item in enumerate(items):
            label = f" {idx + 1}. {item.item_type.name} val={item.value}"
            if hasattr(item, 'stat'):
                label += f" [{item.stat}]"
            if hasattr(item, 'duration') and item.duration:
                label += f" dur={item.duration}"
            self.win.addstr(idx + 1, 2, label[:cols - 2], GameWindow.COLOR_WHITE)
        if item_type == ItemType.WEAPON:
            self.win.addstr(len(items) + 1, 2, " 0. Unequip weapon",
                            GameWindow.COLOR_WHITE)
        self.win.refresh()

    def draw_records(self, records: list, rows: int, cols: int) -> None:
        self.win.clear()
        self.win.addstr(0, 0, "=== RECORDS (sorted by gold) ===", GameWindow.COLOR_CYAN)
        hdr = (f"{'#':>3} {'Gold':>6} {'Lv':>4} {'Kills':>5}"
               f" {'Food':>4} {'Elix':>4} {'Scrl':>4}"
               f" {'Hits':>5} {'Miss':>5} {'Steps':>5}")
        self.win.addstr(1, 0, hdr, GameWindow.COLOR_YELLOW)
        for i, r in enumerate(records[:max(0, rows - 5)]):
            iu = r.items_used or {}
            line = (f"{i+1:>3} {r.treasure_collected:>6} {r.level_reached:>4}"
                    f" {r.enemies_defeated:>5}"
                    f" {iu.get('food',0):>4} {iu.get('elixir',0):>4} {iu.get('scroll',0):>4}"
                    f" {r.hits_landed:>5} {r.hits_missed:>5} {r.steps_taken:>5}")
            self.win.addstr(i + 2, 0, line[:cols], GameWindow.COLOR_WHITE)
        self.win.addstr(rows - 1, 0, "Press any key…", GameWindow.COLOR_WHITE)
        self.win.refresh()

    def draw_main_menu(self, has_save: bool, rows: int, cols: int) -> None:
        self.win.clear()
        title = "=== ROGUE ==="
        self.win.addstr(rows // 3, (cols - len(title)) // 2, title, GameWindow.COLOR_YELLOW)
        options = ["[N] New game"]
        if has_save:
            options.append("[C] Continue")
        options += ["[R] Records", "[Q] Quit"]
        for i, opt in enumerate(options):
            self.win.addstr(rows // 3 + 2 + i, (cols - len(opt)) // 2,
                            opt, GameWindow.COLOR_WHITE)
        self.win.refresh()

    def draw_game_over(self, won: bool, gold: int,
                        level: int, rows: int, cols: int) -> None:
        self.win.clear()
        msg = "YOU WIN!" if won else "GAME OVER"
        self.win.addstr(rows // 2 - 1, (cols - len(msg)) // 2, msg,
                        GameWindow.COLOR_RED if not won else GameWindow.COLOR_YELLOW)
        sub = f"Reached level {level} | Gold: {gold}"
        self.win.addstr(rows // 2, (cols - len(sub)) // 2, sub, GameWindow.COLOR_WHITE)
        self.win.addstr(rows // 2 + 1, (cols - 20) // 2, "Press any key to continue",
                        GameWindow.COLOR_WHITE)
        self.win.refresh()
