#!/usr/bin/env python3
"""THE WORLD - Friday 4 December 2026. A dense broadsheet front page.

Movement: "Ink & Signal" - black ink on warm newsprint, one red accent for
the day, a single dominant lead image (an armoured train crossing a bridge
between Beijing and Pyongyang), columns of briefs, a dotted world map and a
day timeline, so the page reads as crowded with real news at thumbnail size.

Every story below happened, or was first reported, on Friday 4 December
2026. Sources checked this session: Reuters, The Guardian, Al Jazeera,
Xinhua, JagranJosh, Barron's, Seeking Alpha, Filmibeat, InfoFlick,
The Air Media, news-world.net. Nothing is invented; where a figure is a
forecast (jobs report, box office) it is labelled as an expectation.

Pure stdlib (zlib + struct). Deterministic: fixed SEED, no time, no network.
Output: os.environ.get("MAKEFUN_OUTPUT_DIR", "/output") / "entry.png".
"""
import os
import random
import struct
import zlib

SEED = int(os.environ.get("ENTRY_SEED", "1"))
W, H = 1024, 1024

PAPER = (247, 242, 231)
INK = (22, 22, 22)
RED = (176, 30, 36)
BLUE = (31, 78, 121)
GOLD = (180, 140, 40)
GREY = (110, 108, 100)
LIGHT = (223, 232, 238)
DARK = (28, 43, 51)
CREAM = (238, 230, 210)

PALETTES = [
    {"accent": RED, "sky": LIGHT, "train": DARK},
    {"accent": (150, 30, 30), "sky": (226, 234, 240), "train": (24, 38, 48)},
    {"accent": (178, 34, 34), "sky": (230, 236, 238), "train": (32, 48, 56)},
]
PAL = PALETTES[SEED % len(PALETTES)]
ACCENT = PAL["accent"]
SKY = PAL["sky"]
TRAIN = PAL["train"]
RNG = random.Random(SEED)

# ---------------------------------------------------------------- 5x7 font
# Each glyph: 7 rows, 5 bits, top row first. Uppercase + digits + punctuation.
FONT = {
    "A": (0x0E, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11),
    "B": (0x1E, 0x11, 0x11, 0x1E, 0x11, 0x11, 0x1E),
    "C": (0x0E, 0x11, 0x10, 0x10, 0x10, 0x11, 0x0E),
    "D": (0x1E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x1E),
    "E": (0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x1F),
    "F": (0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x10),
    "G": (0x0E, 0x11, 0x10, 0x17, 0x11, 0x11, 0x0F),
    "H": (0x11, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11),
    "I": (0x0E, 0x04, 0x04, 0x04, 0x04, 0x04, 0x0E),
    "J": (0x07, 0x02, 0x02, 0x02, 0x02, 0x12, 0x0C),
    "K": (0x11, 0x12, 0x14, 0x18, 0x14, 0x12, 0x11),
    "L": (0x10, 0x10, 0x10, 0x10, 0x10, 0x10, 0x1F),
    "M": (0x11, 0x1B, 0x15, 0x15, 0x11, 0x11, 0x11),
    "N": (0x11, 0x19, 0x15, 0x13, 0x11, 0x11, 0x11),
    "O": (0x0E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E),
    "P": (0x1E, 0x11, 0x11, 0x1E, 0x10, 0x10, 0x10),
    "Q": (0x0E, 0x11, 0x11, 0x11, 0x15, 0x12, 0x0D),
    "R": (0x1E, 0x11, 0x11, 0x1E, 0x14, 0x12, 0x11),
    "S": (0x0F, 0x10, 0x10, 0x0E, 0x01, 0x01, 0x1E),
    "T": (0x1F, 0x04, 0x04, 0x04, 0x04, 0x04, 0x04),
    "U": (0x11, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E),
    "V": (0x11, 0x11, 0x11, 0x11, 0x11, 0x0A, 0x04),
    "W": (0x11, 0x11, 0x11, 0x15, 0x15, 0x1B, 0x11),
    "X": (0x11, 0x11, 0x0A, 0x04, 0x0A, 0x11, 0x11),
    "Y": (0x11, 0x11, 0x0A, 0x04, 0x04, 0x04, 0x04),
    "Z": (0x1F, 0x01, 0x02, 0x04, 0x08, 0x10, 0x1F),
    "0": (0x0E, 0x11, 0x13, 0x15, 0x19, 0x11, 0x0E),
    "1": (0x04, 0x0C, 0x04, 0x04, 0x04, 0x04, 0x0E),
    "2": (0x0E, 0x11, 0x01, 0x02, 0x04, 0x08, 0x1F),
    "3": (0x1F, 0x02, 0x04, 0x02, 0x01, 0x11, 0x0E),
    "4": (0x02, 0x06, 0x0A, 0x12, 0x1F, 0x02, 0x02),
    "5": (0x1F, 0x10, 0x1E, 0x01, 0x01, 0x11, 0x0E),
    "6": (0x06, 0x08, 0x10, 0x1E, 0x11, 0x11, 0x0E),
    "7": (0x1F, 0x01, 0x02, 0x04, 0x08, 0x08, 0x08),
    "8": (0x0E, 0x11, 0x11, 0x0E, 0x11, 0x11, 0x0E),
    "9": (0x0E, 0x11, 0x11, 0x0F, 0x01, 0x02, 0x0C),
    " ": (0, 0, 0, 0, 0, 0, 0),
    ".": (0, 0, 0, 0, 0, 0x0C, 0x0C),
    ",": (0, 0, 0, 0, 0x0C, 0x04, 0x08),
    ":": (0, 0x0C, 0x0C, 0, 0x0C, 0x0C, 0),
    ";": (0, 0x0C, 0x0C, 0, 0x0C, 0x04, 0x08),
    "'": (0x04, 0x04, 0x08, 0, 0, 0, 0),
    "-": (0, 0, 0, 0x0E, 0, 0, 0),
    "(": (0x02, 0x04, 0x08, 0x08, 0x08, 0x04, 0x02),
    ")": (0x08, 0x04, 0x02, 0x02, 0x02, 0x04, 0x08),
    "/": (0x01, 0x01, 0x02, 0x04, 0x08, 0x10, 0x10),
    "%": (0x19, 0x19, 0x02, 0x04, 0x08, 0x13, 0x13),
    "$": (0x04, 0x0F, 0x14, 0x0E, 0x05, 0x1E, 0x04),
    "&": (0x0C, 0x12, 0x14, 0x08, 0x15, 0x12, 0x0D),
    "!": (0x04, 0x04, 0x04, 0x04, 0x04, 0, 0x04),
    "?": (0x0E, 0x11, 0x01, 0x02, 0x04, 0, 0x04),
    "+": (0, 0x04, 0x04, 0x1F, 0x04, 0x04, 0),
    "=": (0, 0, 0x1F, 0, 0x1F, 0, 0),
    "*": (0, 0x04, 0x15, 0x0E, 0x15, 0x04, 0),
    "\u2022": (0, 0, 0x0C, 0x0C, 0, 0, 0),
    "\u00b0": (0x04, 0x0A, 0x04, 0, 0, 0, 0),
    "\u00a5": (0x11, 0x11, 0x0A, 0x04, 0x1F, 0x04, 0x04),
    "\u00a3": (0x07, 0x08, 0x1E, 0x08, 0x08, 0x1E, 0x08),
    "\u2192": (0, 0x04, 0x02, 0x1F, 0x02, 0x04, 0),
    "\u00d7": (0, 0x11, 0x0A, 0x04, 0x0A, 0x11, 0),
    "\u2014": (0, 0, 0, 0x1F, 0, 0, 0),
    "\u2019": (0x04, 0x04, 0x08, 0, 0, 0, 0),
}
FALLBACK = FONT["?"]


def glyph(ch):
    return FONT.get(ch, FONT.get(ch.upper(), FALLBACK))


def text_w(s, scale):
    return len(s) * 6 * scale - scale


# ------------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.buf = bytearray(bg * (w * h))

    def px(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.buf[i:i + 3] = bytes(c)

    def rect(self, x, y, w, h, c):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        for yy in range(y0, y1):
            i = (yy * self.w + x0) * 3
            self.buf[i:i + (x1 - x0) * 3] = bytes(c) * (x1 - x0)

    def hline(self, x, y, w, c, t=1):
        self.rect(x, y, w, t, c)

    def vline(self, x, y, h, c, t=1):
        self.rect(x, y, t, h, c)

    def line(self, x0, y0, x1, y1, c):
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        while True:
            self.px(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e = 2 * err
            if e > -dy:
                err -= dy
                x0 += sx
            if e < dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, r, c):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                    self.px(xx, yy, c)

    def disc_ring(self, cx, cy, r, c, t=2):
        for a in range(0, 360, 2):
            import math
            x = int(cx + r * math.cos(math.radians(a)))
            y = int(cy + r * math.sin(math.radians(a)))
            self.rect(x - t // 2, y - t // 2, t, t, c)

    def poly(self, pts, c):
        # scanline fill for a simple polygon
        ys = [p[1] for p in pts]
        for y in range(min(ys), max(ys) + 1):
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for j in range(0, len(xs) - 1, 2):
                self.rect(int(xs[j]), y, max(1, int(xs[j + 1]) - int(xs[j])), 1, c)

    def text(self, x, y, s, scale, c):
        cx = x
        for ch in s:
            g = glyph(ch)
            for r in range(7):
                row = g[r]
                for col in range(5):
                    if row & (0x10 >> col):
                        self.rect(cx + col * scale, y + r * scale, scale, scale, c)
            cx += 6 * scale
        return cx

    def text_c(self, y, s, scale, c):
        self.text((self.w - text_w(s, scale)) // 2, y, s, scale, c)

    def wrap(self, s, scale, max_w):
        words = s.split(" ")
        lines, cur = [], ""
        for wd in words:
            trial = (cur + " " + wd).strip()
            if text_w(trial, scale) <= max_w or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = wd
        if cur:
            lines.append(cur)
        return lines

    def block(self, x, y, s, scale, c, max_w, lh=None):
        lh = lh or 8 * scale + 1
        for ln in self.wrap(s, scale, max_w):
            self.text(x, y, ln, scale, c)
            y += lh
        return y


# ------------------------------------------------------------------- stories
LEAD_HEAD = "KIM'S TRAIN ROLLS HOME"
LEAD_DECK = ("Kim Jong Un crosses back into North Korea at dawn after his "
             "first state visit to China. Xi pledges deeper ties after a "
             "21-gun welcome in Beijing.")

GLANCE = [
    ("US JOBS REPORT DUE TODAY",
     "90,000 jobs expected; Fed hike looms."),
    ("UN: 91 NATIONS BACK UKRAINE'S KIDS",
     "UN backs return of taken children."),
    ("EU: 90BN EURO FOR UKRAINE",
     "Frozen Russian assets to fund Kyiv."),
    ("US PLANS 500 TROOPS FOR GAZA",
     "Israel approves a limited deployment."),
]

BRIEFS = [
    ("EUROPE", "RUSSIA TAKES CHERVONE", "Moscow claims village; Kyiv hits pipeline."),
    ("EUROPE", "GERMANY GETS ARROW SHIELD", "First in Europe to field the Israeli shield."),
    ("EUROPE", "WITKOFF HEADS TO MIAMI", "US envoys meet Kyiv after Kremlin talks fail."),
    ("EUROPE", "UKRAINE PASSES WAR BUDGET", "Nearly a third of GDP goes to defence in 2026."),
    ("MIDEAST", "TRUMP COOLS ISRAEL ON IRAN", "No Iran strike backing till a new government."),
    ("MIDEAST", "UN: WAR CRIMES IN LEBANON", "UN inquiry findings reported today."),
    ("MIDEAST", "WEST BANK CHURCHES TORCHED", "Attacks on churches in the occupied West Bank."),
    ("AFRICA", "UAE QUITS SUDAN QUAD", "Emirates leaves the Sudan peace group."),
    ("AFRICA", "UN SEEKS $2.8BN FOR HORN", "Guterres appeals as famine risk grows."),
    ("AFRICA", "BOAT SINKS OFF MAURITANIA", "Rescue under way after a migrant boat capsizes."),
    ("ASIA", "INDIA PASSES WOMEN'S BILLS", "Bills pave the way for reserved seats for women."),
    ("ASIA", "NEPAL NAMES FLOOD DEAD", "3,915 missing from August floods declared dead."),
    ("ASIA", "MYANMAR BUS CRASH KILLS 24", "School bus plunges into a ravine."),
    ("ASIA", "ADB GIVES BANGLADESH $350M", "Package to modernise inclusive education."),
    ("AMERICAS", "HUANG GRILLED BY SENATE", "Nvidia chief quizzed on chips and China."),
    ("TECH", "BIG TECH: GO QUANTUM-SAFE", "Eight giants back post-quantum encryption."),
    ("TECH", "CLAUDE CRACKS LATTICE MATH", "A quantum algorithm for lattice problems found."),
    ("TECH", "OPENAI FUNDS NONPROFIT AI", "Foundation funds AI fellows for charities."),
    ("TECH", "AI RIEMANN PROOF STIRS ROW", "Clay weighs awarding its $1m prize to an AI."),
    ("TECH", "EU TO META: FIX AI SCAM ADS", "Brussels warns of fines over fraudulent ads."),
    ("MARKETS", "DOLLAR SURGES ON HIKE BETS", "Traders price a Fed rise; euro and yen slide."),
    ("MARKETS", "BITCOIN HOLDS NEAR $60,500", "Weak into expiry after a brutal November."),
    ("MARKETS", "GERMAN EVS PASS HYBRIDS", "Pure electrics pass hybrids in November."),
    ("CLIMATE", "SYDNEY SWEATS AT 41C", "Heatwave peaks; alerts across western Sydney."),
    ("CLIMATE", "CHINA BRACES FOR RAIN, SNOW", "Wide storm sweeps central and eastern China."),
    ("CLIMATE", "TURKEY SHAKEN BY M5.5 QUAKE", "Tremor strikes Corum province, agency says."),
    ("CLIMATE", "ALEUTIAN M7.5 SPARKS WARNING", "Tsunami warning after a major quake off Alaska."),
    ("CLIMATE", "MEXICO RATTLED BY M6.8", "Quake shakes the south, felt in the capital."),
    ("SPORT", "GUKESH TRAILS IN TITLE", "Champion draws Game 7; Sindarov leads 4.5-2.5."),
    ("SPORT", "UNITED LOSE AGAIN", "Barnes brace sinks United 2-1 at Newcastle."),
    ("SPORT", "12 BOXING MEDALS FOR INDIA", "Four silvers lead the haul in Tashkent."),
    ("SPORT", "DELHI ROYALS WIN OPENER", "Four-wicket win over Punjab Titans in Nairobi."),
    ("SPORT", "PRAKASH SETS SWIM RECORD", "Breaks the 100m medley mark in Beijing."),
    ("SPORT", "AARIT, 11, EARNS IM NORM", "GM norm bid falls half a point short."),
    ("CULTURE", "VIVANT FILM OPENS IN JAPAN", "TV spy drama hits cinemas; record weekend eyed."),
    ("CULTURE", "SURYA'S SCENE HITS NETFLIX", "Tamil comedy premieres in five languages."),
    ("CULTURE", "MAATRUBHUMI, EETHA OPEN", "Khan war drama and Kapoor biopic lead Friday."),
    ("CULTURE", "BEHEMOTH! LEADS US OPENINGS", "Pedro Pascal drama opens with Elsinore."),
    ("AMERICAS", "ECUADOR MURDER CONDEMNED", "Journalist Tomas Beltran killing denounced."),
]

TIMELINE = [
    ("DAWN", "KIM CROSSES HOME"),
    ("MORNING", "US JOBS REPORT"),
    ("MIDDAY", "UN VOTES 91-12"),
    ("AFTERNOON", "SYDNEY HITS 41C"),
    ("EVENING", "VIVANT OPENS"),
    ("NIGHT", "EL NINO PEAKS"),
]

# Dotted world map: continents as ellipses in normalised map coords.
LAND = [
    (0.13, 0.26, 0.11, 0.08), (0.23, 0.40, 0.06, 0.05),   # N America
    (0.29, 0.60, 0.05, 0.11),                               # S America
    (0.49, 0.22, 0.05, 0.05),                               # Europe
    (0.51, 0.50, 0.07, 0.11),                               # Africa
    (0.68, 0.26, 0.14, 0.09), (0.80, 0.44, 0.05, 0.06),    # Asia
    (0.83, 0.68, 0.05, 0.04),                               # Australia
]
# Red dots mark where the day's news happened (normalised map coords).
HOTSPOTS = [
    (0.78, 0.30),  # Beijing
    (0.52, 0.22),  # Kyiv
    (0.55, 0.36),  # Gaza
    (0.88, 0.70),  # Sydney
    (0.68, 0.45),  # Delhi
    (0.16, 0.30),  # Washington
    (0.50, 0.28),  # Brussels
    (0.44, 0.62),  # Horn of Africa
]


def draw_train(cv, x, y, w, h):
    """Armoured train on a bridge, dawn sky, two flags. Lead visual."""
    cv.rect(x, y, w, h, SKY)
    # sun
    cv.circle(x + w - 90, y + 34, 22, GOLD)
    cv.disc_ring(x + w - 90, y + 34, 28, GOLD)
    # far mountains
    cv.poly([(x, y + h - 60), (x + 130, y + 52), (x + 260, y + h - 60)], (190, 200, 205))
    cv.poly([(x + 200, y + h - 60), (x + 330, y + 44), (x + 470, y + h - 60)], (178, 190, 196))
    # bridge deck + trestles
    deck_y = y + h - 34
    cv.rect(x, deck_y, w, 6, INK)
    for bx in range(x + 24, x + w - 20, 64):
        cv.line(bx, deck_y + 6, bx - 14, y + h, INK)
        cv.line(bx + 20, deck_y + 6, bx + 34, y + h, INK)
    # smoke (seeded drift)
    for i in range(4):
        sx = x + 118 + i * 26 + RNG.randint(-4, 4)
        sy = y + 26 + i * 4
        cv.circle(sx, sy, 12 - i * 2, (200, 200, 196))
    # train: locomotive + two cars
    ty = deck_y - 52
    cv.rect(x + 60, ty, w - 150, 52, TRAIN)
    cv.rect(x + 60, ty, w - 150, 8, ACCENT)
    # locomotive nose + chimney
    cv.rect(x + 60, ty - 6, 34, 58, TRAIN)
    cv.rect(x + 70, ty - 26, 12, 22, INK)
    # windows
    for wx in range(x + 112, x + w - 110, 34):
        cv.rect(wx, ty + 16, 20, 18, (240, 210, 110))
    # wheels
    for wx in range(x + 84, x + w - 110, 44):
        cv.circle(wx, deck_y - 2, 9, INK)
        cv.circle(wx, deck_y - 2, 4, (200, 200, 200))
    # flags on the bridge posts
    for fx, fc in ((x + 18, ACCENT), (x + w - 30, ACCENT)):
        cv.vline(fx, y + 8, 44, INK, 2)
        cv.poly([(fx, y + 8), (fx + 26, y + 15), (fx, y + 22)], fc)
    # caption, clear of the chimney and the left flag
    cv.text(x + 122, y + 4, "BEIJING  \u2192  PYONGYANG", 1, INK)


def draw_map(cv, x, y, w, h):
    cv.rect(x, y, w, h, (235, 240, 242))
    step = 6
    for gy in range(y + 4, y + h - 4, step):
        for gx in range(x + 4, x + w - 4, step):
            nx = (gx - x) / w
            ny = (gy - y) / h
            for (cx, cy, rx, ry) in LAND:
                if ((nx - cx) / rx) ** 2 + ((ny - cy) / ry) ** 2 <= 1:
                    cv.rect(gx, gy, 3, 3, INK)
                    break
    for (hx, hy) in HOTSPOTS:
        cv.circle(x + int(hx * w), y + int(hy * h), 4, ACCENT)
        cv.disc_ring(x + int(hx * w), y + int(hy * h), 7, ACCENT)


def draw():
    cv = Canvas(W, H, PAPER)
    cv.rect(0, 0, W, 8, ACCENT)
    # ---- masthead
    cv.text_c(22, "THE WORLD", 10, INK)
    cv.hline(24, 104, W - 48, INK, 2)
    cv.text_c(112, "FRIDAY 4 DECEMBER 2026  \u2022  THE DAY IN 45 STORIES  \u2022  ONE DAY, THE WHOLE WORLD",
              2, ACCENT)
    cv.hline(24, 138, W - 48, INK, 1)
    # ---- lead
    cv.text(24, 152, LEAD_HEAD, 5, INK)
    cv.text(24, 196, "FIRST STATE VISIT ENDS IN A DAWN CROSSING", 2, ACCENT)
    y = cv.block(24, 222, LEAD_DECK, 2, INK, 640, lh=19)
    draw_train(cv, 24, 296, 652, 104)
    # ---- right rail: the day at a glance (4 items, compact)
    rx = 700
    cv.vline(rx - 12, 152, 248, INK, 1)
    cv.text(rx, 152, "THE DAY AT", 3, INK)
    cv.text(rx, 178, "A GLANCE", 3, ACCENT)
    cv.hline(rx, 208, 300, ACCENT, 2)
    gy = 218
    for i, (head, deck) in enumerate(GLANCE, 1):
        cv.text(rx, gy, str(i), 3, ACCENT)
        yy = cv.block(rx + 34, gy, head, 2, INK, 266, lh=17)
        cv.text(rx + 34, yy + 1, deck, 1, GREY)
        gy = yy + 17
    cv.hline(24, 412, W - 48, INK, 2)
    # ---- briefs: 3 columns x 13, headline + one-line deck with inline tag
    cols = [BRIEFS[i * 13:(i + 1) * 13] for i in range(3)]
    col_x = [24, 356, 688]
    col_w = 312
    for cx, items in zip(col_x, cols):
        by = 430
        for tag, head, deck in items:
            cv.text(cx, by, head, 2, INK)
            by += 16
            tag_end = cv.text(cx, by, tag + " ", 1, ACCENT)
            cv.text(tag_end, by, deck, 1, GREY)
            by += 9
            cv.hline(cx, by, col_w, (210, 203, 188), 1)
            by += 5
    cv.hline(24, 834, W - 48, INK, 2)
    # ---- world map strip
    cv.text(24, 846, "WHERE THE DAY HAPPENED", 2, INK)
    draw_map(cv, 24, 866, 560, 84)
    mx = 612
    cv.text(mx, 846, "45 STORIES \u2022 6 CONTINENTS", 2, ACCENT)
    cv.block(mx, 872, "ASIA 5  EUROPE 6  MIDEAST 4  AFRICA 3  AMERICAS 3  "
             "TECH 5  MARKETS 3  CLIMATE 6  SPORT 6  CULTURE 4", 2, INK, 388, lh=19)
    cv.text(mx, 936, "RED DOTS MARK THE DAY'S NEWS", 1, GREY)
    # ---- timeline
    cv.hline(24, 962, W - 48, INK, 1)
    seg = (W - 48) // 6
    for i, (when, what) in enumerate(TIMELINE):
        tx = 24 + i * seg
        cv.circle(tx + 8, 976, 4, ACCENT)
        cv.text(tx + 18, 970, when + ": " + what, 1, INK)
    # ---- footer
    cv.hline(24, 992, W - 48, INK, 1)
    cv.text(24, 1000, "EVERY STORY HAPPENED OR WAS FIRST REPORTED ON FRIDAY 4 DECEMBER 2026.",
            1, GREY)
    return cv


# ------------------------------------------------------------------- PNG out
def chunk(tag, data):
    out = struct.pack(">I", len(data)) + tag + data
    out += struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
    return out


def encode_png(cv):
    raw = bytearray()
    for y in range(cv.h):
        raw.append(0)
        raw += cv.buf[y * cv.w * 3:(y + 1) * cv.w * 3]
    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", ihdr)
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    return png


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    png = encode_png(draw())
    with open(os.path.join(out_dir, "entry.png"), "wb") as f:
        f.write(png)
    print("wrote", os.path.join(out_dir, "entry.png"), len(png), "bytes")


if __name__ == "__main__":
    main()
