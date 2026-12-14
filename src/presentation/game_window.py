"""GameWindow: thin curses wrapper. Always use via curses.wrapper, never initscr directly."""
from __future__ import annotations

import curses


class GameWindow:
    """Wraps a curses stdscr provided by curses.wrapper."""

    # Color pair IDs (must match _init_colors)
    COLOR_DEFAULT  = 0
    COLOR_RED      = 1
    COLOR_GREEN    = 2
    COLOR_YELLOW   = 3
    COLOR_BLUE     = 4
    COLOR_MAGENTA  = 5
    COLOR_CYAN     = 6
    COLOR_WHITE    = 7
    COLOR_REVERSE  = 8

    def __init__(self, stdscr) -> None:
        self.stdscr = stdscr
        self.has_colors = False
        self._setup()

    def _setup(self) -> None:
        curses.noecho()
        curses.cbreak()
        curses.curs_set(0)
        self.stdscr.keypad(True)
        if curses.has_colors():
            curses.start_color()
            curses.use_default_colors()
            self._init_colors()
            self.has_colors = True

    def _init_colors(self) -> None:
        curses.init_pair(self.COLOR_RED,     curses.COLOR_RED,     curses.COLOR_BLACK)
        curses.init_pair(self.COLOR_GREEN,   curses.COLOR_GREEN,   curses.COLOR_BLACK)
        curses.init_pair(self.COLOR_YELLOW,  curses.COLOR_YELLOW,  curses.COLOR_BLACK)
        curses.init_pair(self.COLOR_BLUE,    curses.COLOR_BLUE,    curses.COLOR_BLACK)
        curses.init_pair(self.COLOR_MAGENTA, curses.COLOR_MAGENTA, curses.COLOR_BLACK)
        curses.init_pair(self.COLOR_CYAN,    curses.COLOR_CYAN,    curses.COLOR_BLACK)
        curses.init_pair(self.COLOR_WHITE,   curses.COLOR_WHITE,   curses.COLOR_BLACK)
        curses.init_pair(self.COLOR_REVERSE, curses.COLOR_BLACK,   curses.COLOR_WHITE)

    def attr(self, pair: int) -> int:
        if self.has_colors and pair > 0:
            return curses.color_pair(pair)
        return 0

    def size(self) -> tuple[int, int]:
        return self.stdscr.getmaxyx()   # (rows, cols)

    def clear(self) -> None:
        self.stdscr.clear()

    def refresh(self) -> None:
        self.stdscr.refresh()

    def addch(self, y: int, x: int, ch: str, pair: int = 0) -> None:
        rows, cols = self.stdscr.getmaxyx()
        if 0 <= y < rows and 0 <= x < cols:
            try:
                self.stdscr.addch(y, x, ch, self.attr(pair))
            except curses.error:
                pass

    def addstr(self, y: int, x: int, text: str, pair: int = 0) -> None:
        rows, cols = self.stdscr.getmaxyx()
        if 0 <= y < rows and 0 <= x < cols:
            text = text[:cols - x]
            try:
                self.stdscr.addstr(y, x, text, self.attr(pair))
            except curses.error:
                pass

    def getch(self) -> int:
        return self.stdscr.getch()

    def nodelay(self, flag: bool) -> None:
        self.stdscr.nodelay(flag)
