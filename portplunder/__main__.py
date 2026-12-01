"""Entry point: python3 -m portplunder [--sound]"""
import curses
import locale
import os
import sys
import time

from .constants import TICK


KEYMAP = {
    curses.KEY_UP: "up", ord("w"): "up", ord("W"): "up", ord("k"): "up",
    curses.KEY_DOWN: "down", ord("s"): "down", ord("S"): "down", ord("j"): "down",
    curses.KEY_LEFT: "left", ord("a"): "left", ord("A"): "left", ord("h"): "left",
    curses.KEY_RIGHT: "right", ord("d"): "right", ord("D"): "right", ord("l"): "right",
    ord(" "): "fire", ord("f"): "fire", ord("F"): "fire", ord("\n"): "fire", curses.KEY_ENTER: "fire",
    ord("p"): "pause", ord("P"): "pause",
    ord("?"): "help", ord("/"): "help",
    ord("q"): "quit", ord("Q"): "quit", 27: "quit",
    ord("y"): "yes", ord("Y"): "yes", ord("n"): "no", ord("N"): "no",
    ord("m"): "sound", ord("M"): "sound",
}


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if "-h" in argv or "--help" in argv:
        print("usage: python3 -m portplunder [--sound]\n\n  --sound   ring the terminal bell on shots, loot and hits")
        return 0
    locale.setlocale(locale.LC_ALL, "")
    os.environ.setdefault("ESCDELAY", "25")
    if not os.environ.get("TERM"):
        os.environ["TERM"] = "xterm-256color"
    from .engine import Game
    from .render import Renderer

    game = Game()
    game.sound = "--sound" in argv or "-s" in argv

    def run(scr):
        scr.nodelay(True)
        scr.keypad(True)
        try:
            curses.curs_set(0)
        except curses.error:
            pass
        r = Renderer(scr)
        next_t = time.time()
        while game.running:
            for _ in range(64):
                k = scr.getch()
                if k == -1:
                    break
                a = KEYMAP.get(k)
                if a:
                    game.act(a)
                elif game.mode in ("help", "gameover"):
                    game.act("help")
            game.step()
            if game.sound and game.events:
                if set(game.events) & {"hit", "clear", "chest", "fire"}:
                    try:
                        curses.beep()
                    except curses.error:
                        pass
            game.events.clear()
            r.draw(game)
            next_t += TICK
            delay = next_t - time.time()
            if delay > 0:
                time.sleep(delay)
            else:
                next_t = time.time()

    try:
        curses.wrapper(run)
    except KeyboardInterrupt:
        pass
    game.save_high() if game.score >= game.high and game.score else None
    print("Anchors aweigh. High score: %d." % game.high if game.high else "Anchors aweigh.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
