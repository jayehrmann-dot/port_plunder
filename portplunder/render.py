"""Curses renderer: HUD, the harbor, the fort and its closing gate, overlays."""
import curses

from .constants import (
    VIEW_COLS, VIEW_ROWS, PLAY_ROWS, PLAY_TOP, MSG_TOP, FIELD_W, FIELD_H, FPS,
    FORT_X, FORT_W, PALETTE, RAINBOW, FONT, BOAT, PIRATE, WRECK, CHEST, BALL,
    SHOT, LIFE, MAX_LIVES,
)

HELP = [
    "ARROWS / WASD ..... steer the boat (it faces the way you go)",
    "SPACE / F ......... fire the cannon the way you face",
    "P pause   ? help   M bell   Q quit",
    "",
    "Every shot KICKS your boat backward. Shoot to clear a path,",
    "but don't shoot yourself away from the fort.",
    "",
    "Grab [$] chests. The fort only opens its door when you carry",
    "enough loot (the LOOT count in the HUD). Extra chests are bonus.",
    "Be inside the doorway before the GATE bar runs out: the gap",
    "shrinks from top and bottom as the clock burns down.",
    "",
    "Shoot burning wreckage (10), cannonballs (5) and pirate ships",
    "(50). Get hit and the boat sinks with everything it carried.",
]


class Renderer:
    def __init__(self, stdscr):
        self.scr = stdscr
        self.pairs = {}
        self.colors_ok = curses.has_colors()
        if self.colors_ok:
            curses.start_color()
            try:
                curses.use_default_colors()
            except curses.error:
                pass
        self.many = self.colors_ok and curses.COLORS >= 256
        self.max_pairs = curses.COLOR_PAIRS if self.colors_ok else 0
        self.oy = self.ox = 0

    # ------------------------------------------------------------ colours
    def attr(self, fg, bg="bg", bold=False):
        if not self.colors_ok:
            return curses.A_BOLD if bold else 0
        i = 0 if self.many else 1
        key = (PALETTE[fg][i], PALETTE[bg][i])
        if key not in self.pairs:
            n = len(self.pairs) + 1
            if n >= self.max_pairs:
                return 0
            try:
                curses.init_pair(n, key[0], key[1])
            except curses.error:
                return 0
            self.pairs[key] = n
        a = curses.color_pair(self.pairs[key])
        return a | curses.A_BOLD if bold else a

    # ------------------------------------------------------------ primitives
    def put(self, y, x, s, attr=0):
        try:
            self.scr.addstr(y, x, s, attr)
        except curses.error:
            pass

    def center(self, y, text, attr=0):
        self.put(y, self.ox + (VIEW_COLS - len(text)) // 2, text, attr)

    def big(self, y, text, attr):
        w = len(text) * 4 - 1
        x0 = self.ox + (VIEW_COLS - w) // 2
        for i, ch in enumerate(text):
            for r, row in enumerate(FONT.get(ch, FONT[" "])):
                a = attr(r) if callable(attr) else attr
                for c, px in enumerate(row):
                    if px == "█":
                        self.put(y + r, x0 + i * 4 + c, "█", a)

    def cell(self, fx, fy, ch, fg, bold=False, bg="water"):
        if not (-1 <= fx < FIELD_W + 1):
            return
        ix = int(round(fx))
        if not (0 <= ix < FIELD_W) or not (0 <= fy < FIELD_H + 0.5):
            return
        iy = min(FIELD_H - 1, max(0, int(round(fy))))
        self.put(self.oy + PLAY_TOP + iy, self.ox + 1 + ix, ch, self.attr(fg, bg, bold))

    def sprite(self, cx, cy, text, fg, bold=False):
        x0 = int(round(cx)) - len(text) // 2
        for i, ch in enumerate(text):
            if ch != " ":
                self.cell(x0 + i, cy, ch, fg, bold)

    # ------------------------------------------------------------ frame
    def draw(self, g):
        self.scr.erase()
        rows, cols = self.scr.getmaxyx()
        if rows < VIEW_ROWS or cols < VIEW_COLS:
            self.put(0, 0, "Port Plunder needs at least %dx%d (you have %dx%d)." % (VIEW_COLS, VIEW_ROWS, cols, rows))
            self.scr.refresh()
            return
        self.oy, self.ox = (rows - VIEW_ROWS) // 2, (cols - VIEW_COLS) // 2
        self.draw_hud(g)
        self.draw_border()
        self.draw_water(g)
        self.draw_fort(g)
        if g.mode in ("title", "help") and g.prev_mode == "title" or g.mode == "title":
            self.draw_title(g)
        else:
            self.draw_world(g)
        self.draw_msg(g)
        if g.mode == "help":
            self.draw_help()
        elif g.mode == "pause":
            self.box(["PAUSED", "", "P to resume"])
        elif g.mode == "quit":
            self.box(["Abandon the raid?", "", "Y = quit    N = keep sailing"])
        elif g.mode == "clear":
            self.box([g.banner, "", "On to the next harbor..."], "gate_ok")
        elif g.mode == "gameover":
            self.draw_gameover(g)
        self.scr.refresh()

    def draw_hud(self, g):
        y, x = self.oy, self.ox
        gold, dim, hud = self.attr("gold", bold=True), self.attr("hud_dim"), self.attr("hud", bold=True)
        self.put(y, x + 1, "PORT PLUNDER", gold)
        self.put(y, x + 16, "SCORE %06d" % g.score, hud)
        self.put(y, x + 30, "HI %06d" % g.high, dim)
        self.put(y, x + 43, "BOATS", dim)
        self.put(y, x + 49, (LIFE + " ") * max(0, min(g.lives, MAX_LIVES)), self.attr("boat", bold=True))
        self.put(y, x + 57, "HBR %d" % g.level, dim)
        ok = g.loot >= g.quota
        self.put(y + 1, x + 1, "LOOT %d/%d" % (g.loot, g.quota), self.attr("gate_ok" if ok else "chest", bold=True))
        f = g.gate_frac()
        w = 26
        n = int(round(f * w))
        col = "bar_ok" if f > 0.4 else "bar_low" if f > 0.18 else "bar_crit"
        if f <= 0.18 and (g.tick // 5) % 2 == 0 and g.mode == "play":
            col = "hud"
        self.put(y + 1, x + 14, "GATE", dim)
        self.put(y + 1, x + 19, "█" * n, self.attr(col))
        self.put(y + 1, x + 19 + n, "░" * (w - n), self.attr("bar_bg"))
        self.put(y + 1, x + 46, "%2ds" % (g.time_left // FPS + (1 if g.time_left % FPS else 0)), hud)

    def draw_border(self):
        a = self.attr("border")
        y0, y1 = self.oy + PLAY_TOP - 1, self.oy + PLAY_TOP + PLAY_ROWS
        self.put(y0, self.ox, "┏" + "━" * (VIEW_COLS - 2) + "┓", a)
        self.put(y1, self.ox, "┗" + "━" * (VIEW_COLS - 2) + "┛", a)
        for r in range(PLAY_ROWS):
            self.put(y0 + 1 + r, self.ox, "┃", a)
            self.put(y0 + 1 + r, self.ox + VIEW_COLS - 1, "┃", a)

    def draw_water(self, g):
        wave = self.attr("wave", "water")
        t = g.tick // 8
        for y in range(FIELD_H):
            row = "".join("~" if (x + y * 5 + t) % 11 == 0 else " " for x in range(FIELD_W))
            self.put(self.oy + PLAY_TOP + y, self.ox + 1, row, wave)

    def draw_fort(self, g):
        gap = g.gap() if g.mode != "title" else (0, FIELD_H - 1)
        f = g.gate_frac() if g.mode != "title" else 1.0
        for y in range(FIELD_H):
            sy = self.oy + PLAY_TOP + y
            sx = self.ox + 1 + FORT_X
            if gap and gap[0] <= y <= gap[1]:
                self.put(sy, sx, "·····", self.attr("dock_fg", "dock"))
            else:
                edge = gap is not None and (y == gap[0] - 1 or y == gap[1] + 1)
                if gap is None or (edge and f < 0.3 and (g.tick // 4) % 2 == 0):
                    self.put(sy, sx, "▓▓▓▓▓", self.attr("gate", "brick2", bold=True))
                else:
                    pat = "█▓█▓█" if y % 2 == 0 else "▓█▓█▓"
                    self.put(sy, sx, pat, self.attr("brick", "brick2"))
        if g.mode != "title":
            self.put(self.oy + PLAY_TOP, self.ox + 1 + FORT_X + 1, "FORT",
                     self.attr("gold", "brick2", bold=True))

    def draw_world(self, g):
        t = g.tick
        for c in g.chests:
            if not c.got:
                self.sprite(c.x, c.y, CHEST, "chest" if (t // 6) % 2 else "chest_dim", bold=(t // 6) % 2 == 0)
        for p in g.pirates:
            if p.dead_t == 0:
                warn = p.cd <= 20 and (t // 2) % 2 == 0
                self.sprite(p.x, p.y, PIRATE, "pirate_w" if warn else "pirate", bold=True)
        for w in g.wrecks:
            self.sprite(w.x, w.y, WRECK[(t // 4) % 2], "fire1" if (t // 3) % 2 else "fire3", bold=True)
            self.cell(w.x, w.y - 1, "^" if (t // 3 + int(w.x)) % 2 else "*", "fire2", bold=True)
        for b in g.balls:
            self.cell(b.x, b.y, BALL, "ball", bold=True)
        for s in g.shots:
            self.cell(s.x, s.y, SHOT, "shot", bold=True)
        if g.mode in ("play", "pause", "help", "quit", "clear") and not (g.boat.inv > 0 and (t // 3) % 2 and g.mode == "play"):
            b = g.boat
            self.sprite(b.x, b.y, BOAT[b.dir], "boat", bold=True)
            if b.flash:
                dx = (0, 3, 0, -3)[b.dir]
                dy = (-1, 0, 1, 0)[b.dir]
                self.cell(b.x + dx, b.y + dy, "*", "fire2", bold=True)
        for s in g.sparks:
            self.cell(s.x, s.y, "*" if s.life > 5 else "·", ("spark0", "spark1", "spark2")[s.k], bold=True)

    def draw_title(self, g):
        y = self.oy + PLAY_TOP + 1
        self.big(y, "PORT", lambda r: RAINBOW[(r + g.tick // 6) % len(RAINBOW)] and self.attr(RAINBOW[(r + g.tick // 6) % len(RAINBOW)], "water", True))
        self.big(y + 6, "PLUNDER", lambda r: self.attr(RAINBOW[(r + 2 + g.tick // 6) % len(RAINBOW)], "water", True))
        row = self.oy + PLAY_TOP + 13
        self.put(row, self.ox + 12, BOAT[1], self.attr("boat", "water", True))
        self.put(row, self.ox + 18, CHEST, self.attr("chest", "water", True))
        self.put(row, self.ox + 26, WRECK[(g.tick // 4) % 2], self.attr("fire1", "water", True))
        self.put(row, self.ox + 32, PIRATE, self.attr("pirate", "water", True))
        self.put(row, self.ox + 38, BALL, self.attr("ball", "water", True))
        if (g.tick // 12) % 2 == 0:
            self.center(self.oy + PLAY_TOP + 15, " PRESS SPACE TO SET SAIL ", self.attr("gold", "water", True))
        self.center(self.oy + PLAY_TOP + 16, " SHOTS KICK YOU BACKWARD ", self.attr("hud", "water"))
        self.center(self.oy + PLAY_TOP + 17, " ? HELP   Q QUIT   HI %06d " % g.high, self.attr("hud_dim", "water"))

    def draw_msg(self, g):
        if g.msg_t > 0 and g.mode != "title":
            col = {"good": "msg_good", "alert": "msg_alert"}.get(g.msg_kind, "msg")
            self.center(self.oy + MSG_TOP, g.msg[:VIEW_COLS - 2], self.attr(col, bold=True))
        if g.mode == "play":
            self.center(self.oy + MSG_TOP + 1, "ARROWS steer   SPACE fire (kicks you back)   P pause",
                        self.attr("hud_dim"))

    def box(self, lines, col="gold"):
        w = max(len(s) for s in lines) + 4
        h = len(lines) + 2
        y0 = self.oy + PLAY_TOP + (PLAY_ROWS - h) // 2
        x0 = self.ox + (VIEW_COLS - w) // 2
        a = self.attr(col, "bg", True)
        self.put(y0, x0, "┏" + "━" * (w - 2) + "┓", a)
        for i, s in enumerate(lines):
            self.put(y0 + 1 + i, x0, "┃" + s.center(w - 2) + "┃", self.attr("hud", "bg", True))
            self.put(y0 + 1 + i, x0, "┃", a)
            self.put(y0 + 1 + i, x0 + w - 1, "┃", a)
        self.put(y0 + h - 1, x0, "┗" + "━" * (w - 2) + "┛", a)

    def draw_help(self):
        self.box(HELP + ["", "press any key"])

    def draw_gameover(self, g):
        y = self.oy + PLAY_TOP + 3
        self.big(y, "GAME", self.attr("gate", "water", True))
        self.big(y + 6, "OVER", self.attr("gate", "water", True))
        self.center(y + 12, " SCORE %06d   HI %06d " % (g.score, g.high), self.attr("hud", "bg", True))
        if g.new_high:
            self.center(y + 13, " NEW HIGH SCORE ", self.attr("gold", "bg", True))
        if (g.tick // 12) % 2 == 0:
            self.center(y + 14, " SPACE for the title ", self.attr("msg", "bg", True))
