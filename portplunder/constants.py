"""Constants, tuning, palette, sprites and block font for Port Plunder."""

FPS = 30
TICK = 1.0 / FPS

# ---------------------------------------------------------------- screen layout
VIEW_COLS = 64
HUD_ROWS = 2
PLAY_ROWS = 18
MSG_ROWS = 2
PLAY_TOP = HUD_ROWS + 1
MSG_TOP = PLAY_TOP + PLAY_ROWS + 1
VIEW_ROWS = MSG_TOP + MSG_ROWS               # 24

# ---------------------------------------------------------------- world
FIELD_W = VIEW_COLS - 2                      # 62 columns
FIELD_H = PLAY_ROWS                          # 18 rows
XS = 2.0         # a cell is ~twice as tall as wide: 1 unit = 1 row = 2 columns
FORT_W = 5
FORT_X = FIELD_W - FORT_W                    # first fort column
START_X = 4.0

# ---------------------------------------------------------------- boat (units per tick)
SPEED = 0.21
ACCEL = 0.30
HOLD = 9                  # ticks a steering key keeps the boat moving
SHOT_SPEED = 0.55
SHOT_LIFE = 34
MAX_SHOTS = 2
FIRE_COOL = 12
RECOIL = 0.34             # kick against the firing direction
RECOIL_DECAY = 0.88
RECOIL_MAX = 0.45
INVULN = 2 * FPS

# ---------------------------------------------------------------- rules
START_LIVES = 3
MAX_LIVES = 5
BASE_TIME = 58            # seconds on the gate clock, harbor 1
TIME_STEP = 3
MIN_TIME = 30
DEAD_TICKS = 40
CLEAR_TICKS = 3 * FPS
GATE_MIN_ROWS = 2         # the gap never gets thinner than this until time is up

SCORE_CHEST = 100
SCORE_WRECK = 10
SCORE_BALL = 5
SCORE_PIRATE = 50
SCORE_PER_SEC = 10
SCORE_HARBOR = 100

# ---------------------------------------------------------------- hazards
BALL_SPEED = 0.13
BALL_SPEED_LVL = 0.008
PIRATE_SPEED = 0.07
PIRATE_RESPAWN = 5 * FPS
TELEGRAPH = 20            # ticks the pirate flashes before it fires
WRECK_MIN = 0.045
WRECK_MAX = 0.09
WRECK_LVL = 0.006

# hit radii, in units
R_BOAT_WRECK = 1.25
R_BOAT_BALL = 0.85
R_BOAT_PIRATE = 1.25
R_SHOT_WRECK = 1.1
R_SHOT_BALL = 0.8
R_SHOT_PIRATE = 1.3
R_CHEST = 1.4

# up, right, down, left
DX = (0, 1, 0, -1)
DY = (-1, 0, 1, 0)

# ---------------------------------------------------------------- palette
# name -> (256-colour index, basic 8-colour index)
PALETTE = {
    "bg":        (16, 0),
    "water":     (17, 4),
    "wave":      (26, 4),
    "border":    (33, 6),
    "hud":       (231, 7),
    "hud_dim":   (245, 7),
    "gold":      (220, 3),
    "boat":      (226, 3),
    "boat_dim":  (136, 3),
    "shot":      (231, 7),
    "ball":      (231, 7),
    "chest":     (220, 3),
    "chest_dim": (178, 3),
    "pirate":    (160, 1),
    "pirate_w":  (231, 7),
    "fire1":     (202, 1),
    "fire2":     (226, 3),
    "fire3":     (196, 1),
    "brick":     (130, 1),
    "brick2":    (94, 3),
    "dock":      (94, 3),
    "dock_fg":   (180, 3),
    "gate":      (196, 1),
    "gate_ok":   (46, 2),
    "spark0":    (231, 7),
    "spark1":    (226, 3),
    "spark2":    (208, 1),
    "bar_ok":    (46, 2),
    "bar_low":   (226, 3),
    "bar_crit":  (196, 1),
    "bar_bg":    (236, 0),
    "msg":       (159, 6),
    "msg_good":  (120, 2),
    "msg_alert": (203, 1),
}
RAINBOW = ("fire2", "fire1", "gate", "border", "gate_ok", "gold")

# ---------------------------------------------------------------- sprites
BOAT = ("◢▲◣", "▄█▶", "◥▼◤", "◀█▄")        # by heading: up right down left
PIRATE = "▟█▙"
WRECK = ("▓▒▓", "▒▓▒")
CHEST = "[$]"
BALL = "●"
SHOT = "*"
LIFE = "▶"

# 3x5 block font, 4 columns per glyph
_F = {
    "P": ("███", "█ █", "███", "█  ", "█  "),
    "O": ("███", "█ █", "█ █", "█ █", "███"),
    "R": ("███", "█ █", "██ ", "█ █", "█ █"),
    "T": ("███", " █ ", " █ ", " █ ", " █ "),
    "L": ("█  ", "█  ", "█  ", "█  ", "███"),
    "U": ("█ █", "█ █", "█ █", "█ █", "███"),
    "N": ("█ █", "███", "███", "█ █", "█ █"),
    "D": ("██ ", "█ █", "█ █", "█ █", "██ "),
    "E": ("███", "█  ", "██ ", "█  ", "███"),
    "G": ("███", "█  ", "█ █", "█ █", "███"),
    "A": ("███", "█ █", "███", "█ █", "█ █"),
    "M": ("█ █", "███", "███", "█ █", "█ █"),
    "V": ("█ █", "█ █", "█ █", "█ █", " █ "),
    " ": ("   ",) * 5,
}
FONT = _F

# ---------------------------------------------------------------- radio chatter
MSG_START = ("Pirates in the harbor! Grab the loot and make for the fort.",
             "Raid's on. Mind the cannon kick, it shoves you backward.")
MSG_CHEST = ("Treasure aboard!", "Chest hauled in.", "Heavy, but it's ours.")
MSG_HIT_BALL = ("Struck by a cannonball! Boat lost, the loot sinks.",)
MSG_HIT_FIRE = ("Burning wreckage! Boat lost, the loot sinks.",)
MSG_HIT_PIRATE = ("Rammed a pirate ship! Boat lost, the loot sinks.",)
MSG_GATES = ("The harbor gates have closed! Boat lost.",)
MSG_QUOTA = "The fort wants %d more chest%s before it opens the door."
