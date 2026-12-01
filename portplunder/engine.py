"""Rules for Port Plunder. No curses in here, so it can be tested headless."""
import json
import math
import os
import random

from .constants import *   # noqa: F401,F403  (tuning constants)

HIGH_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "highscore.json")


class Obj:
    def __init__(self, **kw):
        self.__dict__.update(kw)


def near(a, b, r):
    dx = (a.x - b.x) / XS
    dy = a.y - b.y
    return dx * dx + dy * dy < r * r


class Game:
    def __init__(self, seed=None, save=True):
        self.rng = random.Random(seed)
        self.save = save
        self.high = self.load_high()
        self.mode = "title"
        self.prev_mode = "title"
        self.running = True
        self.sound = False
        self.tick = 0
        self.events = []
        self.msg = ""
        self.msg_kind = "msg"
        self.msg_t = 0
        self.banner = ""
        self.banner_t = 0
        self.dead_t = 0
        self.clear_t = 0
        self.why = ""
        self.reset_run()
        self.setup_level()

    # ------------------------------------------------------------ persistence
    def load_high(self):
        try:
            with open(HIGH_PATH) as f:
                return int(json.load(f).get("high", 0))
        except (OSError, ValueError, AttributeError):
            return 0

    def save_high(self):
        if not self.save:
            return
        try:
            with open(HIGH_PATH, "w") as f:
                json.dump({"high": self.high}, f)
        except OSError:
            pass

    # ------------------------------------------------------------ helpers
    def say(self, text, kind="msg", secs=4):
        self.msg, self.msg_kind, self.msg_t = text, kind, int(secs * FPS)

    def event(self, name):
        self.events.append(name)

    def add_score(self, n):
        self.score += n
        if self.score > self.high:
            self.high = self.score
            self.new_high = True

    # ------------------------------------------------------------ setup
    def reset_run(self):
        self.score = 0
        self.level = 1
        self.lives = START_LIVES
        self.new_high = False

    def setup_level(self):
        L = self.level
        rng = self.rng
        self.total = max(MIN_TIME, BASE_TIME - TIME_STEP * (L - 1)) * FPS
        self.time_left = self.total
        n = min(3 + L, 8)
        self.quota = min(1 + L, n)
        self.loot = 0
        self.blocked_t = 0
        self.flash_t = 0
        self.shots, self.balls, self.sparks, self.wrecks = [], [], [], []
        self.chests = []
        tries = 0
        while len(self.chests) < n and tries < 500:
            tries += 1
            c = Obj(x=rng.uniform(14, FORT_X - 9), y=float(rng.randint(1, FIELD_H - 2)), got=False)
            if all(math.hypot((c.x - o.x) / XS, c.y - o.y) > 3.0 for o in self.chests):
                self.chests.append(c)
        self.pirates = []
        for i in range(min(1 + L // 2, 3)):
            top = i % 2 == 0
            self.pirates.append(Obj(
                x=rng.uniform(14, FORT_X - 8), y=0.0 if top else FIELD_H - 1.0,
                top=top, dirx=rng.choice((-1, 1)), cd=rng.randint(50, 100), dead_t=0))
        self.wreck_t = 40
        for _ in range(3 + L):
            self.spawn_wreck(rng.uniform(14, FORT_X - 8))
        self.spawn_boat()
        self.say(rng.choice(MSG_START), "msg", 5)

    def spawn_boat(self):
        self.boat = Obj(x=START_X, y=(FIELD_H - 1) / 2.0, dir=1, hold=0, vx=0.0, vy=0.0,
                        rx=0.0, ry=0.0, cool=0, inv=INVULN, flash=0)

    def spawn_wreck(self, x=None):
        rng = self.rng
        sp = rng.uniform(WRECK_MIN, WRECK_MAX) + WRECK_LVL * (self.level - 1)
        self.wrecks.append(Obj(
            x=FORT_X - 3.0 if x is None else x, y=rng.uniform(1, FIELD_H - 2),
            vx=-sp * XS, vy=rng.uniform(-0.03, 0.03), alive=True))

    # ------------------------------------------------------------ gate
    def gate_frac(self):
        return max(0.0, self.time_left / self.total)

    def gap(self):
        """(first_row, last_row) of the open doorway, or None when closed."""
        if self.time_left <= 0:
            return None
        h = max(GATE_MIN_ROWS, math.ceil(self.gate_frac() * FIELD_H))
        h = min(h, FIELD_H)
        lo = (FIELD_H - h) // 2
        return lo, lo + h - 1

    # ------------------------------------------------------------ input
    def act(self, a):
        m = self.mode
        if a == "sound":
            self.sound = not self.sound
            return
        if m == "title":
            if a == "fire":
                self.start_game()
            elif a == "help":
                self.prev_mode, self.mode = "title", "help"
            elif a == "quit":
                self.running = False
        elif m == "help":
            self.mode = self.prev_mode
        elif m == "play":
            if a in ("up", "right", "down", "left"):
                d = ("up", "right", "down", "left").index(a)
                self.boat.dir = d
                self.boat.hold = HOLD
            elif a == "fire":
                self.fire()
            elif a == "pause":
                self.mode = "pause"
            elif a == "help":
                self.prev_mode, self.mode = "play", "help"
            elif a == "quit":
                self.prev_mode, self.mode = "play", "quit"
        elif m == "pause":
            if a in ("pause", "fire"):
                self.mode = "play"
            elif a == "quit":
                self.prev_mode, self.mode = "pause", "quit"
        elif m == "quit":
            if a == "yes":
                self.end_run(exit_app=True)
            elif a in ("no", "quit"):
                self.mode = self.prev_mode
        elif m == "gameover":
            if a == "fire":
                self.mode = "title"
            elif a == "quit":
                self.running = False
        elif m in ("dead", "clear"):
            if a == "quit":
                self.prev_mode, self.mode = m, "quit"

    def start_game(self):
        self.reset_run()
        self.setup_level()
        self.mode = "play"

    def end_run(self, exit_app=False):
        if self.score >= self.high and self.score > 0:
            self.save_high()
        if exit_app:
            self.running = False
        else:
            self.mode = "gameover"

    # ------------------------------------------------------------ actions
    def fire(self):
        b = self.boat
        if b.cool > 0 or len(self.shots) >= MAX_SHOTS:
            return
        d = b.dir
        self.shots.append(Obj(x=b.x + DX[d] * 3.0, y=b.y + DY[d] * 1.2,
                              vx=DX[d] * SHOT_SPEED * XS, vy=DY[d] * SHOT_SPEED, life=SHOT_LIFE))
        b.cool = FIRE_COOL
        b.flash = 3
        b.rx = max(-RECOIL_MAX * XS, min(RECOIL_MAX * XS, b.rx - DX[d] * RECOIL * XS))
        b.ry = max(-RECOIL_MAX, min(RECOIL_MAX, b.ry - DY[d] * RECOIL))
        self.event("fire")

    def explode(self, x, y, n=10):
        for _ in range(n):
            a = self.rng.uniform(0, math.tau)
            s = self.rng.uniform(0.05, 0.28)
            self.sparks.append(Obj(x=x, y=y, vx=math.cos(a) * s * XS, vy=math.sin(a) * s,
                                   life=self.rng.randint(8, 18), k=self.rng.randint(0, 2)))

    def kill_boat(self, why, texts):
        b = self.boat
        self.explode(b.x, b.y, 18)
        self.lives -= 1
        self.why = why
        self.say(self.rng.choice(texts), "alert", 3)
        self.event("hit")
        self.mode = "dead"
        self.dead_t = DEAD_TICKS

    def clear_level(self):
        secs = self.time_left // FPS
        bank = self.loot * SCORE_CHEST
        bonus = secs * SCORE_PER_SEC + self.level * SCORE_HARBOR
        self.add_score(bank + bonus)
        self.banner = "HARBOR %d CLEARED  +%d" % (self.level, bank + bonus)
        self.say("%d chests banked, %d seconds to spare." % (self.loot, secs), "good", 3)
        self.event("clear")
        self.mode = "clear"
        self.clear_t = CLEAR_TICKS

    # ------------------------------------------------------------ main step
    def step(self):
        self.tick += 1
        if self.msg_t > 0:
            self.msg_t -= 1
        if self.mode == "play":
            self.update()
        elif self.mode == "dead":
            self.update_sparks()
            self.dead_t -= 1
            if self.dead_t <= 0:
                self.after_death()
        elif self.mode == "clear":
            self.update_sparks()
            self.clear_t -= 1
            if self.clear_t <= 0:
                self.level += 1
                if self.level % 2 == 1 and self.lives < MAX_LIVES:
                    self.lives += 1
                self.banner = ""
                self.setup_level()
                self.mode = "play"

    def after_death(self):
        if self.lives <= 0:
            self.end_run()
            return
        if self.why == "gates":
            self.setup_level()
        else:
            for c in self.chests:
                c.got = False
            self.loot = 0
            self.balls.clear()
            self.shots.clear()
            self.wrecks = [w for w in self.wrecks if w.x > 14]
            self.spawn_boat()
        self.mode = "play"

    def update(self):
        self.time_left -= 1
        self.blocked_t = max(0, self.blocked_t - 1)
        self.update_boat()
        if self.mode != "play":
            return
        self.update_shots()
        self.update_pirates()
        self.update_wrecks()
        self.update_balls()
        self.update_sparks()
        self.collide()
        if self.mode == "play" and self.time_left <= 0:
            self.time_left = 0
            self.kill_boat("gates", MSG_GATES)

    def update_boat(self):
        b = self.boat
        if b.hold > 0:
            b.hold -= 1
            tx, ty = DX[b.dir] * SPEED * XS, DY[b.dir] * SPEED
        else:
            tx = ty = 0.0
        b.vx += (tx - b.vx) * ACCEL
        b.vy += (ty - b.vy) * ACCEL
        b.rx *= RECOIL_DECAY
        b.ry *= RECOIL_DECAY
        b.x += b.vx + b.rx
        b.y += b.vy + b.ry
        b.cool = max(0, b.cool - 1)
        b.inv = max(0, b.inv - 1)
        b.flash = max(0, b.flash - 1)
        if b.y < 0:
            b.y, b.vy, b.ry = 0.0, 0.0, 0.0
        if b.y > FIELD_H - 1:
            b.y, b.vy, b.ry = FIELD_H - 1.0, 0.0, 0.0
        if b.x < 1.5:
            b.x, b.vx, b.rx = 1.5, 0.0, 0.0
        limit = FORT_X - 2.0
        if b.x >= limit:
            gap = self.gap()
            in_gap = gap is not None and gap[0] - 0.4 <= b.y <= gap[1] + 0.4
            if in_gap and self.loot >= self.quota:
                self.clear_level()
                return
            b.x = limit
            b.vx = min(b.vx, 0.0)
            b.rx = min(b.rx, 0.0)
            if in_gap and self.blocked_t == 0:
                need = self.quota - self.loot
                self.say(MSG_QUOTA % (need, "" if need == 1 else "s"), "alert", 3)
                self.blocked_t = 60

    def update_shots(self):
        keep = []
        for s in self.shots:
            s.x += s.vx
            s.y += s.vy
            s.life -= 1
            if s.life > 0 and 0 <= s.x < FORT_X and -1 <= s.y <= FIELD_H:
                keep.append(s)
        self.shots = keep

    def update_pirates(self):
        rng = self.rng
        lo, hi = 12.0, FORT_X - 6.0
        for p in self.pirates:
            if p.dead_t > 0:
                p.dead_t -= 1
                if p.dead_t == 0:
                    p.cd = rng.randint(60, 100)
                continue
            p.x += p.dirx * PIRATE_SPEED * XS
            if p.x < lo or p.x > hi:
                p.dirx = -p.dirx
                p.x = max(lo, min(hi, p.x))
            p.cd -= 1
            if p.cd <= 0:
                self.fire_ball(p)
                p.cd = max(50, rng.randint(90, 150) - 8 * self.level)

    def fire_ball(self, p):
        b = self.boat
        ux, uy = (b.x - p.x) / XS, b.y - p.y
        d = math.hypot(ux, uy) or 1.0
        sp = BALL_SPEED + BALL_SPEED_LVL * (self.level - 1)
        self.balls.append(Obj(x=p.x, y=p.y + (1.0 if p.top else -1.0),
                              vx=ux / d * sp * XS, vy=uy / d * sp))
        self.event("ball")

    def update_wrecks(self):
        self.wreck_t -= 1
        if self.wreck_t <= 0:
            if len(self.wrecks) < 5 + self.level * 2:
                self.spawn_wreck()
            self.wreck_t = max(25, 70 - 6 * self.level)
        keep = []
        for w in self.wrecks:
            w.x += w.vx
            w.y += w.vy
            if w.y < 1 or w.y > FIELD_H - 2:
                w.vy = -w.vy
                w.y = max(1.0, min(FIELD_H - 2.0, w.y))
            if w.alive and w.x > -4:
                keep.append(w)
        self.wrecks = keep

    def update_balls(self):
        keep = []
        for b in self.balls:
            b.x += b.vx
            b.y += b.vy
            if -3 < b.x < FORT_X + 1 and -2 < b.y < FIELD_H + 1:
                keep.append(b)
        self.balls = keep

    def update_sparks(self):
        keep = []
        for s in self.sparks:
            s.x += s.vx
            s.y += s.vy
            s.life -= 1
            if s.life > 0:
                keep.append(s)
        self.sparks = keep

    def collide(self):
        # cannon shots
        for s in list(self.shots):
            hit = None
            for w in self.wrecks:
                if near(s, w, R_SHOT_WRECK):
                    hit = ("wreck", w)
                    break
            if hit is None:
                for b in self.balls:
                    if near(s, b, R_SHOT_BALL):
                        hit = ("ball", b)
                        break
            if hit is None:
                for p in self.pirates:
                    if p.dead_t == 0 and near(s, p, R_SHOT_PIRATE):
                        hit = ("pirate", p)
                        break
            if hit is None:
                continue
            kind, o = hit
            self.shots.remove(s)
            self.explode(o.x, o.y, 8 if kind != "ball" else 5)
            self.event("boom")
            if kind == "wreck":
                self.wrecks.remove(o)
                self.add_score(SCORE_WRECK)
            elif kind == "ball":
                self.balls.remove(o)
                self.add_score(SCORE_BALL)
            else:
                o.dead_t = PIRATE_RESPAWN
                self.add_score(SCORE_PIRATE)
        # treasure
        b = self.boat
        for c in self.chests:
            if not c.got and near(b, c, R_CHEST):
                c.got = True
                self.loot += 1
                self.add_score(0)
                self.say(self.rng.choice(MSG_CHEST), "good", 2)
                self.event("chest")
        # hazards on the boat
        if b.inv > 0:
            return
        for w in self.wrecks:
            if near(b, w, R_BOAT_WRECK):
                return self.kill_boat("fire", MSG_HIT_FIRE)
        for c in self.balls:
            if near(b, c, R_BOAT_BALL):
                return self.kill_boat("ball", MSG_HIT_BALL)
        for p in self.pirates:
            if p.dead_t == 0 and near(b, p, R_BOAT_PIRATE):
                return self.kill_boat("pirate", MSG_HIT_PIRATE)
