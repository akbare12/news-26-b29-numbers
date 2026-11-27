#!/usr/bin/env python3
"""news-26 b29 NUMBERS-ONLY, layout V27 — render entry.png 1024x1024 (PIL, build-time only).
V27: masthead + DATE CHECK 2 lines -> FULL-WIDTH Macy's art band (solid dark text band
below art, never text on art) -> Hormuz 50% + tariffs 50% -> cards 2x5 -> map 45% +
ALSO 3 cols 55% -> timeline strip -> footer. Total 50 stories (3 hero + 10 cards + 37 ALSO).
"""
import hashlib
import os
import re
import sys

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
FD = "/usr/share/fonts/truetype/dejavu"
F_B = os.path.join(FD, "DejaVuSans-Bold.ttf")
F_R = os.path.join(FD, "DejaVuSans.ttf")


def font(path, size):
    return ImageFont.truetype(path, size)


def tw(f, s):
    return f.getlength(s)


def wrap(f, text, max_w):
    """Greedy wrap; returns list of lines, each measured to fit max_w."""
    lines, cur = [], ""
    for word in text.split(" "):
        trial = word if not cur else cur + " " + word
        if tw(f, trial) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def fit_lines(f, text, max_w, max_lines, where):
    lines = wrap(f, text, max_w)
    assert len(lines) <= max_lines, f"{where}: {len(lines)} lines > {max_lines}: {lines}"
    for ln in lines:
        assert tw(f, ln) <= max_w, f"{where}: line too wide: {ln!r}"
    return lines


def draw_lines(d, lines, x, y, f, fill, lh):
    for ln in lines:
        d.text((x, y), ln, font=f, fill=fill)
        y += lh
    return y


# ---------------------------------------------------------------- data
MASTHEAD_TITLE = "THE WORLD IN ONE PAGE"
MASTHEAD_SUB = "THURSDAY, 26 NOVEMBER 2026"
DATECHECK_1 = "DATE CHECK \u2014 Every item below happened or developed on Thu 26 Nov 2026."
DATECHECK_2 = "Tagged [C] confirmed  \u00b7  [R] Russian claim  \u00b7  [CL] claim or 25 Nov event reported 26 Nov."

HERO1 = {
    "kicker": "HERO 1  \u00b7  NEW YORK",
    "headline": "MACY'S 100TH PARADE POSTPONED \u2014 FIRST EVER FOR WEATHER [C]",
    "deck": "NYC's centenary Thanksgiving parade grounded by storm; Philadelphia's parade also cancelled.",
    "why": "WHY IT MATTERS: America's most iconic Thanksgiving parade, in its 100th year, is stopped "
           "by weather for the first time \u2014 a storm rewriting the holiday itself.",
    "stat": "100TH PARADE  \u00b7  GUSTS 60 MPH  \u00b7  BACK SAT 28 NOV 08:30 ET",
}
HERO2 = {
    "kicker": "HERO 2  \u00b7  STRAIT OF HORMUZ",
    "headline": "IRGC CLAIMS MINES HIT 2 TANKERS IN HORMUZ [CL]",
    "why": "WHY IT MATTERS: A claim of burning tankers in the world's oil chokepoint \u2014 one a "
           "2M-barrel supertanker \u2014 lifts war risk and crude prices.",
    "stat": "2M BARRELS  \u00b7  BRENT $93.8 +0.9%  \u00b7  CREWS SAFE",
}
HERO3 = {
    "kicker": "HERO 3  \u00b7  GLOBAL MARKETS",
    "headline": "TRUMP TARIFFS: MARKETS REBOUND AS SALVO LOOKS MILD [C]",
    "why": "WHY IT MATTERS: Stocks bounce as the 14-partner tariff plan looks milder than feared \u2014 "
           "no stacking on July duties, action months away.",
    "stat": "STOXX +1.6%  \u00b7  MSCI +0.4%  \u00b7  14 PARTNERS",
}
# city label = actual city of the story. No "Bangchak" anywhere. No 186/161/720.
CARDS = [
    {"city": "DEIR AL-BALAH", "tag": "[C]", "color": (176, 58, 44),
     "head": "Israel kills Hamas education deputy",
     "deck": "Khaled Abu Nada + wife die in overnight strike; 9 killed.",
     "stat": "9 KILLED \u00b7 3RD NIGHT OF STRIKES"},
    {"city": "KYIV", "tag": "[C]", "color": (42, 92, 140),
     "head": "Russian missiles hit Kyiv mall",
     "deck": "Ballistic strike + 113 drones; 7 hurt, 2 seriously.",
     "stat": "113 DRONES \u00b7 7 WOUNDED"},
    {"city": "BOGOR", "tag": "[C]", "color": (27, 122, 107),
     "head": "Flooded illegal gold mine toll rises",
     "deck": "13 dead, 13 missing ~100 m underground after rain.",
     "stat": "13 DEAD \u00b7 13 MISSING"},
    {"city": "JERUSALEM", "tag": "[C]", "color": (122, 90, 30),
     "head": "Judge urges bribery charge dropped",
     "deck": "Court suggests prosecutors drop Netanyahu Case 4000.",
     "stat": "CASE 4000 \u00b7 ONLY BRIBERY COUNT"},
    {"city": "PYONGYANG", "tag": "[C]", "color": (90, 60, 120),
     "head": "Kim tours nuclear plant, urges arms",
     "deck": "Kim Jong Un pushes wider tactical nuclear use.",
     "stat": "TACTICAL NUKES PUSH"},
    {"city": "WASHINGTON", "tag": "[C]", "color": (30, 90, 130),
     "head": "FCC clears 1M SpaceX orbit satellites",
     "deck": "First US approval for space data centres: Starmind.",
     "stat": "1M SATELLITES \u00b7 25 NOV"},
    {"city": "LONDON", "tag": "[C]", "color": (60, 60, 60),
     "head": "UK net migration falls to 77,000",
     "deck": "Lowest since 1997 outside the pandemic, ONS says.",
     "stat": "77,000 \u00b7 LOWEST SINCE 1997"},
    {"city": "MOSCOW", "tag": "[C]", "color": (140, 40, 40),
     "head": "Record post-Soviet military budget",
     "deck": "Russia approves its biggest defence budget since 1991.",
     "stat": "RECORD DEFENCE BUDGET"},
    {"city": "BANGKOK", "tag": "[C]", "color": (180, 110, 20),
     "head": "Blast at Bangkok oil depot, 7 hurt",
     "deck": "Explosion triggers evacuation alert; fire out in ~30 min.",
     "stat": "7 INJURED \u00b7 FIRE CONTAINED"},
    {"city": "COLOGNE", "tag": "[C]", "color": (40, 100, 60),
     "head": "2 held over synagogue attack plot",
     "deck": "Iraqi suspects arrested in Cologne + Heidelberg raids.",
     "stat": "2 SUSPECTS HELD"},
]
ALSO = [
    "Eisenkot seals coalition deal [C]",
    "Merz warns on Russia's aims [C]",
    "UK air bases on drone alert [C]",
    "Norse Atlantic warns bankruptcy [C]",
    "Poundland collapses; 11,000 jobs [C]",
    "Malaysia sues Google for $146M [C]",
    "Kenya halts US Ebola facility [C]",
    "Zelensky rejects Moscow trip [C]",
    "Kushner: Putin a 'grandmaster' [C]",
    "Estonia votes to close border [C]",
    "Longest stretch above 2\u00b0C yet [C]",
    "Nvidia halts AI server exports [C]",
    "Bitcoin funds at $4.94bn record [C]",
    "UKMTO: blast by tanker off Dubai [C]",
    "Saudi downs 2 Riyadh missiles [CL]",
    "Ras Tanura claim \u00b7 25 Nov [CL]",
    "OPEC+ meets 29 Nov on output [C]",
    "Mamdani to miss Sat parade [C]",
    "No second balloon inflation [C]",
    "Wall St shut; futures up 0.5% [C]",
    "Gold $3,572/oz, down 0.2% on Thu [C]",
    "Nvidia \u22123.91% to $149.30 [C]",
    "Couple killed in Kharkiv strike [C]",
    "18 wounded in Kryvyi Rih strike [C]",
    "Ukraine drones hit 5 jets [C]",
    "Pump station ablaze in Russia [C]",
    "UN warns of atrocity-crimes risk [C]",
    "Balloon limit is gusts of 34 mph [C]",
    "WTI crude +0.2% to $83.32 [C]",
    "India faces 17%/25% tariff rates [C]",
    "Indonesia faces 18% tariff rate [C]",
    "Singapore faces 10% tariff [C]",
    "Tariff hearings set for 25 Jan [C]",
    "S&P \u22120.25%, Nasdaq \u22120.62% on Wed [C]",
    "Nvidia $2.3tn below October peak [C]",
    "Russia claims drone-site strikes [R]",
    "Odesa cargo ship claimed hit [R]",
]
# (num, name, lon, lat, nudge dx, dy) — pins nudged apart where cities cluster.
PINS = [
    (1, "NYC", -74.0, 40.7, 0, -14),
    (2, "HORMUZ", 56.5, 26.5, 0, 12),
    (3, "WASHINGTON", -77.0, 38.9, -2, 14),
    (4, "KYIV", 30.5, 50.4, 0, -13),
    (5, "GAZA", 34.5, 31.5, 16, 10),
    (6, "BOGOR", 106.8, -6.6, 0, 12),
    (7, "COLOGNE", 7.0, 50.9, -14, -10),
    (8, "JERUSALEM", 35.2, 31.8, -16, 12),
    (9, "LONDON", -0.1, 51.5, -12, 10),
    (10, "BANGKOK", 100.5, 13.75, 0, 12),
    (11, "MOSCOW", 37.6, 55.75, 12, -12),
    (12, "PYONGYANG", 125.75, 39.0, 0, -13),
]
TIMELINE = ("DAY IN BRIEF \u2014  Overnight: Kyiv missiles + Gaza strike  \u00b7  Morning: UK migration data  "
            "\u00b7  Midday: IRGC mine claim  \u00b7  Afternoon: markets rebound  \u00b7  Evening: tariff details land")
FOOTER = ("Sources: Reuters \u00b7 AP \u00b7 BBC \u00b7 CNN \u00b7 NPR \u00b7 UKMTO \u00b7 ONS \u00b7 KCNA   |   "
          "[C] confirmed  \u00b7  [R] Russian claim  \u00b7  [CL] claim / 25 Nov event reported 26 Nov   |   "
          "Rendered 27 Nov 2026 \u00b7 make.fun news-image-20261126")

# ---------------------------------------------------------------- checks
STOP = set("the and for with from that this into over under after before about between "
           "while where when which their there here have been were will would with plus "
           "also near off out set hit its his her she".split())


def distinctive(text):
    words = re.findall(r"[A-Za-z][A-Za-z\-]{3,}", text.lower())
    return {w for w in words if w not in STOP}


def check_duplicates():
    hero_texts = [HERO1["headline"], HERO1["deck"], HERO1["why"], HERO1["stat"],
                  HERO2["headline"], HERO2["why"], HERO2["stat"],
                  HERO3["headline"], HERO3["why"], HERO3["stat"]]
    card_texts = []
    for c in CARDS:
        card_texts += [c["city"], c["head"], c["deck"], c["stat"]]
    all_text = hero_texts + card_texts
    flags = []
    for i, item in enumerate(ALSO):
        di = distinctive(item)
        for j, other in enumerate(all_text):
            shared = di & distinctive(other)
            if len(shared) >= 3:
                flags.append(f"ALSO[{i}] {item!r} vs {other!r}: {sorted(shared)}")
        for k in range(i):
            shared = di & distinctive(ALSO[k])
            if len(shared) >= 3:
                flags.append(f"ALSO[{i}] {item!r} vs ALSO[{k}] {ALSO[k]!r}: {sorted(shared)}")
    assert not flags, "duplicate flags:\n" + "\n".join(flags)


def check_bans():
    blob = "\n".join([HERO1["headline"], HERO1["deck"], HERO1["why"], HERO1["stat"],
                      HERO2["headline"], HERO2["why"], HERO2["stat"],
                      HERO3["headline"], HERO3["why"], HERO3["stat"],
                      *[c["head"] + " " + c["deck"] + " " + c["stat"] for c in CARDS],
                      *ALSO, TIMELINE, FOOTER])
    low = blob.lower()
    assert "bangchak" not in low, "banned word Bangchak"
    assert "third senior hamas" not in low, "banned Hamas dup phrase"
    for bad in ("186", "161"):
        assert bad not in blob, f"banned cross-date number {bad}"
    assert re.search(r"\b720\b", blob) is None, "banned cross-date number 720"
    assert blob.count("Philadelphia") == 1, f"Philadelphia count {blob.count('Philadelphia')} != 1"
    # hero stat numbers must not repeat in ALSO
    for num in ("+1.6%", "+0.4%", "$93.8", "60 mph"):
        assert sum(1 for a in ALSO if num in a) == 0, f"hero stat {num} repeated in ALSO"
    assert len(ALSO) == 37, f"ALSO {len(ALSO)} != 37"
    assert len(CARDS) == 10
    assert 3 + 10 + 37 == 50


# ---------------------------------------------------------------- art (each drawn on its own layer, pasted = clamped to its box)
def art_macys(w, h):
    img = Image.new("RGB", (w, h), (23, 42, 74))
    d = ImageDraw.Draw(img, "RGBA")
    for y in range(h):
        t = y / max(h - 1, 1)
        d.line([(0, y), (w, y)], fill=(int(23 + 90 * t), int(42 + 70 * t), int(74 + 60 * t)))
    # low sun glow
    for r in range(90, 0, -6):
        d.ellipse([w * 0.70 - r, h * 0.62 - r, w * 0.70 + r, h * 0.62 + r],
                  fill=(212, 160, 23, 26))
    d.ellipse([w * 0.70 - 34, h * 0.62 - 34, w * 0.70 + 34, h * 0.62 + 34],
              fill=(232, 190, 60))
    # clouds
    for cx, cy, cw in ((0.12, 0.16, 150), (0.45, 0.10, 190), (0.85, 0.20, 160)):
        x0, y0 = int(w * cx), int(h * cy)
        for ox, oy, r in ((-40, 0, 22), (0, -8, 28), (40, 0, 22), (0, 6, 24)):
            d.ellipse([x0 + ox - r, y0 + oy - r, x0 + ox + r, y0 + oy + r],
                      fill=(255, 255, 255, 60))
    # balloons: big rounded bodies + ropes + baskets (no text on art)
    def balloon(cx, cy, rx, ry, body, shade):
        x0, y0 = int(w * cx), int(h * cy)
        d.ellipse([x0 - rx, y0 - ry, x0 + rx, y0 + ry], fill=body)
        d.ellipse([x0 - rx // 2, y0 - ry, x0 + rx // 2, y0 + ry], fill=shade)
        d.line([(x0 - rx // 2, y0 + ry - 6), (x0 - 8, y0 + ry + 22)], fill=(20, 20, 20), width=2)
        d.line([(x0 + rx // 2, y0 + ry - 6), (x0 + 8, y0 + ry + 22)], fill=(20, 20, 20), width=2)
        d.rectangle([x0 - 9, y0 + ry + 22, x0 + 9, y0 + ry + 34], fill=(60, 40, 20))
    balloon(0.20, 0.42, 62, 78, (176, 90, 40), (140, 66, 28))
    balloon(0.50, 0.34, 74, 92, (196, 52, 52), (150, 36, 36))
    balloon(0.82, 0.44, 56, 70, (52, 110, 170), (36, 82, 132))
    # skyline silhouette
    base = h - 4
    skyline = [(0, 0.55), (0.06, 0.55), (0.06, 0.38), (0.11, 0.38), (0.11, 0.52),
               (0.16, 0.52), (0.16, 0.30), (0.22, 0.30), (0.22, 0.50), (0.30, 0.50),
               (0.30, 0.42), (0.36, 0.42), (0.36, 0.58), (0.44, 0.58), (0.44, 0.34),
               (0.50, 0.34), (0.50, 0.52), (0.58, 0.52), (0.58, 0.44), (0.64, 0.44),
               (0.64, 0.56), (0.72, 0.56), (0.72, 0.36), (0.78, 0.36), (0.78, 0.50),
               (0.86, 0.50), (0.86, 0.40), (0.92, 0.40), (0.92, 0.54), (1.0, 0.54),
               (1.0, 1.0), (0, 1.0)]
    pts = [(int(x * w), base - int(y * h * 0.55)) if y else (int(x * w), base)
           for x, y in skyline]
    d.polygon(pts, fill=(12, 20, 36))
    # rain streaks
    for i in range(46):
        x = (i * 53) % w
        y = (i * 37) % (h - 40)
        d.line([(x, y), (x - 6, y + 16)], fill=(255, 255, 255, 90), width=1)
    return img


def art_tanker(w, h):
    img = Image.new("RGB", (w, h), (16, 40, 56))
    d = ImageDraw.Draw(img, "RGBA")
    for y in range(h):
        t = y / max(h - 1, 1)
        d.line([(0, y), (w, y)], fill=(int(16 + 30 * t), int(40 + 40 * t), int(56 + 44 * t)))
    # sea
    d.rectangle([0, int(h * 0.68), w, h], fill=(10, 30, 46))
    for i in range(8):
        x = (i * 67) % w
        d.arc([x, int(h * 0.72), x + 46, int(h * 0.72) + 10], 180, 360,
              fill=(120, 170, 200, 120), width=2)
    # tanker hull + superstructure
    d.polygon([(int(w * 0.06), int(h * 0.62)), (int(w * 0.72), int(h * 0.62)),
               (int(w * 0.78), int(h * 0.72)), (int(w * 0.06), int(h * 0.72))],
              fill=(40, 40, 44))
    d.rectangle([int(w * 0.60), int(h * 0.40), int(w * 0.72), int(h * 0.62)], fill=(200, 200, 200))
    d.rectangle([int(w * 0.62), int(h * 0.30), int(w * 0.66), int(h * 0.40)], fill=(150, 150, 150))
    # fire + smoke over midship
    fx, fy = int(w * 0.34), int(h * 0.52)
    for r, col in ((34, (240, 120, 20, 220)), (24, (250, 180, 40, 230)), (14, (255, 230, 120, 240))):
        d.ellipse([fx - r, fy - r, fx + r, fy + r], fill=col)
    for ox, oy, r in ((30, -26, 20), (48, -40, 26), (66, -52, 30)):
        d.ellipse([fx + ox - r, fy + oy - r, fx + ox + r, fy + oy + r], fill=(60, 60, 60, 160))
    # mine in water
    mx, my = int(w * 0.88), int(h * 0.82)
    d.ellipse([mx - 7, my - 7, mx + 7, my + 7], fill=(30, 30, 30))
    for ang in range(0, 360, 45):
        import math
        dx, dy = math.cos(math.radians(ang)), math.sin(math.radians(ang))
        d.line([(mx + 7 * dx, my + 7 * dy), (mx + 12 * dx, my + 12 * dy)],
               fill=(30, 30, 30), width=2)
    return img


def art_tariffs(w, h):
    img = Image.new("RGB", (w, h), (18, 52, 40))
    d = ImageDraw.Draw(img, "RGBA")
    for y in range(h):
        t = y / max(h - 1, 1)
        d.line([(0, y), (w, y)], fill=(int(18 + 10 * t), int(52 + 20 * t), int(40 + 14 * t)))
    # rising bars
    vals = (0.30, 0.42, 0.38, 0.55, 0.62, 0.80, 0.95)
    bw = w // (len(vals) + 1)
    for i, v in enumerate(vals):
        x0 = bw * (i + 1) - bw // 3
        y0 = int(h * 0.92 - v * h * 0.72)
        d.rectangle([x0, y0, x0 + bw // 2, int(h * 0.92)],
                    fill=(46, 160, 110) if i < len(vals) - 1 else (212, 160, 23))
    # trend arrow
    d.line([(bw // 2, int(h * 0.60)), (w - bw // 2, int(h * 0.16))],
           fill=(255, 255, 255, 220), width=3)
    d.polygon([(w - bw // 2, int(h * 0.16)), (w - bw // 2 - 16, int(h * 0.16) + 2),
               (w - bw // 2 - 2, int(h * 0.16) + 16)], fill=(255, 255, 255))
    # containers bottom-right
    for cx, cy, col in ((0.78, 0.78, (150, 60, 40)), (0.88, 0.78, (40, 90, 140)),
                        (0.83, 0.66, (180, 140, 30))):
        d.rectangle([int(w * cx) - 22, int(h * cy) - 10, int(w * cx) + 22, int(h * cy) + 10],
                    fill=col, outline=(255, 255, 255, 120))
    return img


# simplified continent polygons in (lon, lat) — schematic, not survey-grade
CONTINENTS = [
    [(-168, 66), (-140, 70), (-120, 72), (-95, 80), (-80, 73), (-60, 62), (-55, 47),
     (-70, 42), (-75, 35), (-80, 26), (-90, 21), (-97, 16), (-105, 20), (-117, 33),
     (-125, 40), (-125, 49), (-150, 60), (-168, 66)],
    [(-80, 9), (-62, 10), (-52, 5), (-35, -8), (-40, -20), (-48, -28), (-58, -35),
     (-65, -41), (-70, -52), (-73, -37), (-77, -20), (-80, -3), (-80, 9)],
    [(-10, 36), (-9, 43), (-2, 49), (0, 51), (5, 53), (8, 57), (12, 55), (18, 56),
     (21, 59), (28, 60), (30, 70), (40, 68), (32, 60), (28, 55), (24, 45), (19, 42),
     (12, 44), (3, 43), (-2, 37), (-10, 36)],
    [(-6, 35), (10, 37), (20, 32), (32, 31), (35, 28), (43, 12), (51, 11), (48, 2),
     (40, -10), (35, -20), (32, -29), (20, -35), (12, -18), (9, -1), (-8, 5), (-15, 15),
     (-6, 35)],
    [(40, 68), (60, 69), (80, 73), (110, 74), (140, 72), (170, 66), (162, 60), (158, 52),
     (142, 45), (135, 43), (127, 40), (120, 32), (108, 20), (105, 10), (100, 8), (92, 16),
     (88, 22), (80, 8), (76, 8), (72, 20), (66, 25), (60, 25), (52, 26), (48, 29),
     (44, 29), (40, 36), (38, 47), (40, 55), (40, 68)],
    [(114, -22), (122, -14), (132, -12), (142, -11), (150, -22), (153, -27), (150, -37),
     (140, -38), (129, -32), (115, -32), (114, -22)],
]


def project(lon, lat, x0, y0, w, h):
    px = x0 + (lon + 180.0) / 360.0 * w
    py = y0 + (90.0 - lat) / 150.0 * h
    return px, py


def art_map(w, h):
    img = Image.new("RGB", (w, h), (232, 238, 242))
    d = ImageDraw.Draw(img, "RGBA")
    for gx in range(0, w, 40):
        d.line([(gx, 0), (gx, h)], fill=(200, 210, 218), width=1)
    for gy in range(0, h, 30):
        d.line([(0, gy), (w, gy)], fill=(200, 210, 218), width=1)
    for poly in CONTINENTS:
        pts = [project(lon, lat, 0, 0, w, h) for lon, lat in poly]
        d.polygon(pts, fill=(178, 190, 176), outline=(140, 155, 145))
    # pins with leader lines from true spot to nudged badge
    fnum = font(F_B, 9)
    for num, name, lon, lat, ndx, ndy in PINS:
        tx, ty = project(lon, lat, 0, 0, w, h)
        bx, by = tx + ndx, ty + ndy
        if ndx or ndy:
            d.line([(tx, ty), (bx, by)], fill=(120, 40, 30), width=1)
        d.ellipse([tx - 2, ty - 2, tx + 2, ty + 2], fill=(120, 40, 30))
        d.ellipse([bx - 8, by - 8, bx + 8, by + 8], fill=(176, 58, 44),
                  outline=(255, 255, 255), width=1)
        label = str(num)
        d.text((bx - tw(fnum, label) / 2, by - 6), label, font=fnum, fill=(255, 255, 255))
    return img

# ---------------------------------------------------------------- layout
NAVY = (15, 32, 64)
NAVY2 = (18, 38, 63)
PAPER = (247, 243, 234)
GOLD = (212, 160, 23)
RED = (176, 58, 44)
INK = (24, 24, 24)
MUTED = (90, 90, 90)


def render():
    check_bans()
    check_duplicates()
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img, "RGBA")

    # ---- masthead 0..48
    d.rectangle([0, 0, W, 48], fill=NAVY)
    f_title = font(F_B, 28)
    d.text((16, 9), MASTHEAD_TITLE, font=f_title, fill=(255, 255, 255))
    f_date = font(F_B, 13)
    f_badge = font(F_B, 13)
    badge_txt = "50 STORIES"
    bw = int(tw(f_badge, badge_txt)) + 20
    d.rounded_rectangle([W - 16 - bw, 11, W - 16, 37], radius=6, fill=GOLD)
    d.text((W - 16 - bw + 10, 15), badge_txt, font=f_badge, fill=(20, 20, 20))
    dw = tw(f_date, MASTHEAD_SUB)
    d.text((W - 16 - bw - 14 - dw, 15), MASTHEAD_SUB, font=f_date, fill=(255, 255, 255))

    # ---- date check 48..84 (2 lines)
    d.rectangle([0, 48, W, 84], fill=(255, 243, 205))
    f_dc1 = font(F_B, 12)
    f_dc2 = font(F_R, 11)
    assert tw(f_dc1, DATECHECK_1) <= 992, "datecheck line1 too wide"
    assert tw(f_dc2, DATECHECK_2) <= 992, "datecheck line2 too wide"
    d.text((16, 52), DATECHECK_1, font=f_dc1, fill=(120, 60, 0))
    d.text((16, 68), DATECHECK_2, font=f_dc2, fill=(90, 60, 20))

    # ---- full-width Macy's art band 84..280 (art only, no text on art)
    img.paste(art_macys(W, 196), (0, 84))

    # ---- hero 1 solid dark band 280..400 (text below art, never on art)
    d.rectangle([0, 280, W, 400], fill=NAVY2)
    f_kick = font(F_B, 10)
    f_h1 = font(F_B, 21)
    f_deck = font(F_R, 12)
    f_why = font(F_R, 11)
    f_stat = font(F_B, 12)
    d.text((16, 286), HERO1["kicker"], font=f_kick, fill=GOLD)
    assert tw(f_h1, HERO1["headline"]) <= 992, "hero1 headline too wide"
    d.text((16, 301), HERO1["headline"], font=f_h1, fill=(255, 255, 255))
    assert tw(f_deck, HERO1["deck"]) <= 992, "hero1 deck too wide"
    d.text((16, 328), HERO1["deck"], font=f_deck, fill=(220, 225, 235))
    why_lines = fit_lines(f_why, HERO1["why"], 992, 2, "hero1 why")
    why_bottom = draw_lines(d, why_lines, 16, 347, f_why, (200, 210, 225), 14)
    stat_top = 380
    assert stat_top - why_bottom >= 6, f"hero1 why/stat gap {stat_top - why_bottom}"
    assert tw(f_stat, HERO1["stat"]) <= 992, "hero1 stat too wide"
    d.text((16, stat_top), HERO1["stat"], font=f_stat, fill=GOLD)

    # ---- middle heroes 400..556: Hormuz left, tariffs right (art-top / text-below)
    mid = [(HERO2, art_tanker, (16, 508)), (HERO3, art_tariffs, (516, 1008))]
    f_k2 = font(F_B, 10)
    f_h2 = font(F_B, 17)
    f_w2 = font(F_R, 10)
    f_s2 = font(F_B, 12)
    for hero, artfn, (x0, x1) in mid:
        cw = x1 - x0
        img.paste(artfn(cw, 50), (x0, 400))
        d.rectangle([x0, 450, x1, 556], fill=(255, 255, 255))
        d.rectangle([x0, 450, x1, 451], fill=RED)
        tx = x0 + 10
        twid = cw - 20
        d.text((tx, 455), hero["kicker"], font=f_k2, fill=RED)
        hl = fit_lines(f_h2, hero["headline"], twid, 2, hero["kicker"])
        y = draw_lines(d, hl, tx, 470, f_h2, INK, 20)
        assert y <= 510, f"{hero['kicker']}: headline bottom {y}"
        wl = fit_lines(f_w2, hero["why"], twid, 2, hero["kicker"] + " why")
        y = draw_lines(d, wl, tx, 510, f_w2, (70, 70, 70), 13)
        assert y <= 536, f"{hero['kicker']}: why bottom {y}"
        stat_top2 = 543
        assert stat_top2 - y >= 6, f"{hero['kicker']}: why/stat gap {stat_top2 - y}"
        assert tw(f_s2, hero["stat"]) <= twid, f"{hero['kicker']}: stat too wide"
        d.text((tx, stat_top2), hero["stat"], font=f_s2, fill=RED)

    # ---- cards 2x5: label 556..574, rows 574..656 / 660..742
    f_sec = font(F_B, 12)
    d.text((16, 558), "MORE TOP STORIES \u2014 10", font=f_sec, fill=NAVY)
    d.line([(16, 574), (W - 16, 574)], fill=NAVY, width=2)
    f_clab = font(F_B, 10)
    f_ch = font(F_B, 12)
    f_cd = font(F_R, 9)
    f_cs = font(F_B, 9)
    cw, gap, rows = 192, 8, (574, 660)
    for i, c in enumerate(CARDS):
        r, col = divmod(i, 5)
        x0 = 16 + col * (cw + gap)
        y0 = rows[r]
        d.rectangle([x0, y0, x0 + cw, y0 + 82], fill=(255, 255, 255),
                    outline=(210, 205, 190), width=1)
        d.rectangle([x0, y0, x0 + cw, y0 + 16], fill=c["color"])
        lab = f"{c['city']}  {c['tag']}"
        assert tw(f_clab, lab) <= cw - 10, f"card {i} label too wide: {lab}"
        d.text((x0 + 5, y0 + 3), lab, font=f_clab, fill=(255, 255, 255))
        txw = cw - 12
        hl = fit_lines(f_ch, c["head"], txw, 2, f"card {i} head")
        draw_lines(d, hl, x0 + 6, y0 + 19, f_ch, INK, 13)
        dl = fit_lines(f_cd, c["deck"], txw, 2, f"card {i} deck")
        draw_lines(d, dl, x0 + 6, y0 + 46, f_cd, (80, 80, 80), 11)
        assert tw(f_cs, c["stat"]) <= txw, f"card {i} stat too wide: {c['stat']}"
        d.text((x0 + 6, y0 + 70), c["stat"], font=f_cs, fill=c["color"])

    # ---- bottom 748..956: map left 45%, ALSO right 55% (3 cols)
    d.text((16, 750), "WHERE IT HAPPENED", font=f_sec, fill=NAVY)
    d.text((424, 750), "ALSO TODAY \u2014 37 MORE STORIES", font=f_sec, fill=NAVY)
    d.line([(16, 768), (408, 768)], fill=NAVY, width=2)
    d.line([(424, 768), (W - 16, 768)], fill=NAVY, width=2)
    img.paste(art_map(392, 148), (16, 772))
    f_leg = font(F_R, 8)
    leg1 = "1 NYC \u00b7 2 HORMUZ \u00b7 3 WASHINGTON \u00b7 4 KYIV \u00b7 5 GAZA \u00b7 6 BOGOR"
    leg2 = "7 COLOGNE \u00b7 8 JERUSALEM \u00b7 9 LONDON \u00b7 10 BANGKOK \u00b7 11 MOSCOW \u00b7 12 PYONGYANG"
    assert tw(f_leg, leg1) <= 392 and tw(f_leg, leg2) <= 392, "map legend too wide"
    d.text((16, 924), leg1, font=f_leg, fill=MUTED)
    d.text((16, 938), leg2, font=f_leg, fill=MUTED)
    f_also = font(F_R, 8)
    col_w, col_gap = 186, 12
    for i, item in enumerate(ALSO):
        col, row = divmod(i, 13)
        x0 = 424 + col * (col_w + col_gap)
        y0 = 774 + row * 14
        assert tw(f_also, item) <= col_w - 10, f"ALSO[{i}] too wide: {item!r}"
        d.rectangle([x0, y0 + 4, x0 + 4, y0 + 8], fill=RED)
        d.text((x0 + 9, y0), item, font=f_also, fill=INK)

    # ---- timeline strip 956..984
    d.rectangle([0, 956, W, 984], fill=(232, 226, 210))
    f_tl = font(F_R, 11)
    assert tw(f_tl, TIMELINE) <= 992, "timeline too wide"
    d.text((16, 964), TIMELINE, font=f_tl, fill=(60, 50, 30))

    # ---- footer 984..1024
    f_ft = font(F_R, 9)
    fl = fit_lines(f_ft, FOOTER, 992, 2, "footer")
    draw_lines(d, fl, 16, 989, f_ft, MUTED, 13)
    return img


def main():
    img = render()
    assert img.size == (1024, 1024), img.size
    img.save(OUT, "PNG")
    data = open(OUT, "rb").read()
    print("saved", OUT)
    print("size_bytes", len(data))
    print("sha256", hashlib.sha256(data).hexdigest())
    print("stories", 3 + len(CARDS) + len(ALSO))


if __name__ == "__main__":
    main()
