"""Entry point. Run: python src/main.py"""
from __future__ import annotations

import curses
import os
import sys

# Allow 'python src/main.py' from project root
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.datalayer.records import GameRecord, RecordManager
from src.datalayer.session_store import SessionStore
from src.domain.game_session import GameSession
from src.domain.item import ItemType
from src.domain.player import Player
from src.presentation.game_window import GameWindow
from src.presentation.renderer import Renderer

# Key mappings
MOVE_KEYS = {
    ord('w'): 'w', ord('W'): 'w',
    ord('s'): 's', ord('S'): 's',
    ord('a'): 'a', ord('A'): 'a',
    ord('d'): 'd', ord('D'): 'd',
}
USE_KEYS = {
    ord('h'): ItemType.WEAPON,
    ord('j'): ItemType.FOOD,
    ord('k'): ItemType.ELIXIR,
    ord('e'): ItemType.SCROLL,
}


# ------------------------------------------------------------------ game loop
def run_game(win: GameWindow, session: GameSession,
             renderer: Renderer, store: SessionStore) -> GameRecord | None:
    rows, cols = win.size()
    win.nodelay(False)

    while not session.is_over:
        renderer.draw(session)
        key = win.getch()

        if key in MOVE_KEYS:
            session.do_move(MOVE_KEYS[key])
            if session.current_level_num > 0 and not session.is_over:
                store.save(session)

        elif key in USE_KEYS:
            item_type = USE_KEYS[key]
            items = session.player.items_of_type(item_type)
            if not items:
                session.messages = [f"No {item_type.name} in bag."]
                continue
            renderer.draw_inventory_menu(session, item_type, rows, cols)
            choice = win.getch() - ord('0')
            if item_type == ItemType.WEAPON and choice == 0:
                session.unequip_weapon()
            elif 1 <= choice <= len(items):
                msg = session.do_use_item(item_type, choice - 1)
                session.messages = [msg]
            else:
                session.messages = ["Cancelled."]
            if not session.is_over:
                store.save(session)

        elif key == ord('q') or key == ord('Q'):
            store.save(session)
            return None

    return GameRecord.from_session(session)


# ------------------------------------------------------------------ main menu
def main_menu(win: GameWindow, renderer: Renderer,
              records: RecordManager, store: SessionStore) -> None:
    rows, cols = win.size()

    while True:
        renderer.draw_main_menu(store.has_save(), rows, cols)
        key = win.getch()

        if key in (ord('n'), ord('N')):
            store.delete()
            session = GameSession()
            session.new_game()
            record = run_game(win, session, renderer, store)
            if record is not None:
                records.add(record)
                store.delete()
                _show_game_over(win, renderer, session, rows, cols)

        elif key in (ord('c'), ord('C')) and store.has_save():
            session = GameSession()
            session.player = Player()
            if store.load(session):
                record = run_game(win, session, renderer, store)
                if record is not None:
                    records.add(record)
                    store.delete()
                    _show_game_over(win, renderer, session, rows, cols)

        elif key in (ord('r'), ord('R')):
            renderer.draw_records(records.best(), rows, cols)
            win.getch()

        elif key in (ord('q'), ord('Q')):
            break


def _show_game_over(win: GameWindow, renderer: Renderer,
                    session: GameSession, rows: int, cols: int) -> None:
    renderer.draw_game_over(
        session.is_won,
        session.player.gold if session.player else 0,
        session.current_level_num,
        rows, cols,
    )
    win.getch()


# ------------------------------------------------------------------ entry
def _curses_main(stdscr) -> None:
    win = GameWindow(stdscr)
    renderer = Renderer(win)
    records = RecordManager()
    store = SessionStore()
    main_menu(win, renderer, records, store)


if __name__ == "__main__":
    curses.wrapper(_curses_main)
