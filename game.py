#!/usr/bin/env python3
"""
Dungeon Adventure Game - Entry Point
A terminal-based roguelike game using curses library.
"""

import curses
import sys

from src.game import Game


def init_curses() -> curses.window:
    """Initialize curses environment."""
    import os
    os.environ.setdefault('TERM', 'xterm-256color')
    stdscr = curses.initscr()
    curses.noecho()
    try:
        curses.cbreak()
    except curses.error:
        try:
            curses.raw()
        except curses.error:
            pass
    stdscr.keypad(True)
    return stdscr


def shutdown_curses(stdscr: curses.window) -> None:
    """Cleanup curses environment."""
    curses.nocbreak()
    stdscr.keypad(False)
    curses.echo()
    curses.endwin()


def main(stdscr: curses.window) -> None:
    """Main game entry point."""
    try:
        curses.curs_set(0)
    except curses.error:
        pass

    stdscr.nodelay(False)
    stdscr.keypad(True)

    game = Game(stdscr)
    game.run()


if __name__ == "__main__":
    try:
        stdscr = init_curses()
        main(stdscr)
    except Exception as e:
        try:
            curses.endwin()
        except Exception:
            pass
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)
    finally:
        try:
            curses.endwin()
        except Exception:
            pass
