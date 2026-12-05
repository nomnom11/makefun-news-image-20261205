#!/usr/bin/env python3
"""News-image generator for make.fun news-image-20261205 (v1).

Draws a dense newspaper grid: masthead + Fort Hood lead strip + US jobs
strip + 36 date-labelled story panels (SAT = today, FRI = yesterday,
THU = Thursday). All facts come from the researcher's dissection report;
nothing is invented. Output: 1024x1024 PNG, mode P (indexed palette),
target < 50 KB.
"""
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (246, 241, 229)
INK = (22, 22, 22)
CREAM = (246, 241, 229)
RED = (163, 22, 33)
BLUE = (30, 64, 175)
BROWN = (124, 90, 46)
GOLD = (180, 83, 9)
TEAL = (13, 116, 128)
DARK = (20, 20, 20)
GREY = (110, 110, 105)
PANEL_BG = (255, 253, 245)

FONT_DIR = "/usr/share/fonts/truetype/dejavu/"
F_BOLD = FONT_DIR + "DejaVuSans-Bold.ttf"
F_REG = FONT_DIR + "DejaVuSans.ttf"

DAY_COLOR = {"SAT": RED, "FRI": BLUE, "THU": BROWN}

# (day, line1, line2, icon, accent)
PANELS = [
    ("SAT", "SPAIN'S PSOE NAMES", "CARETAKER TEAM", "flag", RED),
    ("SAT", "INDIA RATE DECISION", "DUE TODAY", "bank", TEAL),
    ("SAT", "WORLD SOIL DAY", "VOLUNTEER DAY", "leaf", (74, 124, 42)),
    ("FRI", "KYIV HIT AGAIN", "MISSILES, DAY 4", "missile", RED),
    ("FRI", "~100 MISSILES FIRED", "7 KILLED IN KYIV", "blast", RED),
    ("FRI", "UKRAINE HITS OIL", "HUB IN RUSSIA", "oil", (90, 60, 20)),
    ("FRI", "EU: \u20ac1.8BN MORE", "FOR UKRAINE", "euro", BLUE),
    ("FRI", "3 MORE TANKERS", "HIT BY MINES", "tanker", TEAL),
    ("FRI", "DUTERTE TRIAL", "DAY 5 \u00b7 UN WITNESS", "court", BROWN),
    ("FRI", "VP SARA TESTIFIES", "DEFENSE RESTS", "podium", BROWN),
    ("FRI", "GUKESH SURVIVES", "GAME 9 \u00b7 5.5\u20133.5", "chess", INK),
    ("FRI", "KIM HEADS HOME", "AFTER 40-YEAR FIRST", "train", TEAL),
    ("FRI", "KYIV MOURNS", "MALL VICTIMS", "candle", (90, 90, 90)),
    ("FRI", "NVIDIA PLUNGES 9%", "10-Q DELAY", "chartdown", RED),
    ("FRI", "BITCOIN BELOW $50K", "FIRST IN 2 YEARS", "bitcoin", GOLD),
    ("FRI", "PAPUA RIOTS", "AT LEAST 62 KILLED", "flame", RED),
    ("FRI", "GONZ\u00c1LEZ RETURNS", "AFTER 27 MONTHS", "plane", BLUE),
    ("FRI", "EISENKOT PLANS", "NEW GOVERNMENT", "capitol", BLUE),
    ("FRI", "YOON SENTENCE CUT", "TO 23 YEARS", "scales", BROWN),
    ("FRI", "SUDAN ACCUSES", "100+ LOST AT SEA", "boat", TEAL),
    ("FRI", "CALIFORNIA STORM", "KILLS 3", "storm", BLUE),
    ("FRI", "POVERTY IN FRANCE", "RECORD 5.6 MILLION", "coins", GOLD),
    ("FRI", "NEPAL DECLARES", "FLOOD DEAD \u00b7 5,366", "doc", BROWN),
    ("FRI", "TRUMP\u2013PUTIN DIESEL", "DEAL DEAD", "barrel", (90, 60, 20)),
    ("THU", "5 KILLED AT RUSSIAN", "NUCLEAR CENTRE", "atom", TEAL),
    ("THU", "KREMLIN READS OUT", "FAKE MACRON CALL", "phone", RED),
    ("THU", "HOUTHI STRIKE KILLS", "SYRIA NAVY CHIEF", "target", RED),
    ("THU", "STRONGEST EL NI\u00d1O", "ON RECORD", "thermo", RED),
    ("THU", "SENATE GRILLS", "NVIDIA CEO", "senate", BLUE),
    ("THU", "TRUMP: NOBEL PRIZE", "IS \u2018POLITICAL\u2019", "medal", GOLD),
    ("THU", "NORWAY OUSTS", "NOBEL CHAIR", "gavel", BROWN),
    ("THU", "SPAIN SEEKS PROBE", "OF PM S\u00c1NCHEZ", "magnifier", BLUE),
    ("THU", "UN SEEKS $2.8BN", "TO FIGHT HUNGER", "wheat", GOLD),
    ("THU", "GAZA STORM", "20,000 TENTS", "tent", TEAL),
    ("THU", "INDIA PASSES", "WOMEN'S BILL", "parliament", TEAL),
    ("THU", "5.5 QUAKE HITS", "TURKEY'S \u00c7ORUM", "quake", BROWN),
]


def font(size, bold=True):
    return ImageFont.truetype(F_BOLD if bold else F_REG, size)


def text_w(d, s, f):
    return d.textlength(s, font=f)


def center_text(d, cx, y, s, f, fill):
    d.text((cx - text_w(d, s, f) / 2, y), s, font=f, fill=fill)


def draw_icon(d, kind, cx, cy, s, col):
    """Simple pictogram centred at (cx, cy), half-size s, colour col."""
    x0, y0, x1, y1 = cx - s, cy - s, cx + s, cy + s
    if kind == "flag":
        d.line([(cx - s, y1), (cx - s, y0)], fill=col, width=3)
        d.polygon([(cx - s, y0), (cx + s, y0 + 4), (cx - s, y0 + 13)], fill=col)
    elif kind == "bank":
        d.polygon([(cx - s, cy - 2), (cx, y0), (cx + s, cy - 2)], fill=col)
        for i in (-1, 0, 1):
            d.rectangle([cx + i * s * 0.62 - 2, cy, cx + i * s * 0.62 + 2, y1], fill=col)
        d.rectangle([x0, y1 - 3, x1, y1], fill=col)
    elif kind == "leaf":
        d.ellipse([x0, y0 + 4, x1, y1 - 2], fill=col)
        d.line([(cx, y1 - 2), (cx + s, y1 + 3)], fill=col, width=2)
    elif kind == "missile":
        d.polygon([(cx, y0), (cx + s * 0.45, cy), (cx, y1 - 6), (cx - s * 0.45, cy)], fill=col)
        d.polygon([(cx - s * 0.3, y1 - 6), (cx, y1 + 4), (cx + s * 0.3, y1 - 6)], fill=(230, 120, 30))
    elif kind == "blast":
        for a in range(8):
            import math
            ang = a * math.pi / 4
            d.line([(cx, cy), (cx + s * math.cos(ang), cy + s * math.sin(ang))], fill=col, width=3)
        d.ellipse([cx - 5, cy - 5, cx + 5, cy + 5], fill=col)
    elif kind == "oil":
        d.polygon([(cx - s, y1), (cx - s * 0.2, y0), (cx + s * 0.2, y0), (cx + s, y1)], outline=col, width=3)
        d.line([(cx - s * 0.55, cy), (cx + s * 0.55, cy)], fill=col, width=2)
        d.ellipse([cx - 4, y1 - 12, cx + 4, y1 - 4], fill=col)
    elif kind == "euro":
        f = font(int(s * 2.1))
        center_text(d, cx, cy - s, "\u20ac", f, col)
    elif kind == "tanker":
        d.polygon([(x0, cy + 2), (x1, cy + 2), (cx + s * 0.6, y1 - 2), (cx - s * 0.6, y1 - 2)], fill=col)
        d.rectangle([cx - s * 0.5, cy - 8, cx + s * 0.1, cy + 2], fill=col)
        d.line([(x0, y1 + 2), (x1, y1 + 2)], fill=col, width=2)
    elif kind == "court":
        d.line([(cx, y0), (cx, y1)], fill=col, width=3)
        d.line([(cx - s, cy - 4), (cx + s, cy - 4)], fill=col, width=3)
        d.arc([cx - s - 6, cy - 4, cx - s + 6, cy + 8], 0, 180, fill=col, width=3)
        d.arc([cx + s - 6, cy - 4, cx + s + 6, cy + 8], 0, 180, fill=col, width=3)
    elif kind == "podium":
        d.polygon([(cx - s * 0.7, y1), (cx - s * 0.4, cy - 2), (cx + s * 0.4, cy - 2), (cx + s * 0.7, y1)], fill=col)
        d.line([(cx, cy - 2), (cx, y0 + 4)], fill=col, width=2)
        d.ellipse([cx - 3, y0, cx + 3, y0 + 6], fill=col)
    elif kind == "chess":
        f = font(int(s * 2.2))
        center_text(d, cx, cy - s - 1, "\u265e", f, col)
    elif kind == "train":
        d.rectangle([x0 + 2, y0 + 2, x1 - 2, y1 - 6], fill=col)
        d.rectangle([cx - s + 6, y0 + 7, cx - 2, y0 + 15], fill=PAPER)
        d.rectangle([cx + 2, y0 + 7, cx + s - 6, y0 + 15], fill=PAPER)
        d.ellipse([cx - s + 2, y1 - 6, cx - s + 10, y1 + 2], fill=col)
        d.ellipse([cx + s - 10, y1 - 6, cx + s - 2, y1 + 2], fill=col)
    elif kind == "candle":
        d.ellipse([cx - 3, y0, cx + 3, y0 + 8], fill=(230, 140, 30))
        d.rectangle([cx - 4, y0 + 10, cx + 4, y1], fill=col)
        d.rectangle([cx - 8, y1 - 2, cx + 8, y1], fill=col)
    elif kind == "chartdown":
        d.line([(x0, y1), (x1, y1)], fill=col, width=2)
        d.line([(x0, y0), (x0, y1)], fill=col, width=2)
        d.line([(x0 + 2, y0 + 4), (cx, cy), (x1 - 2, y1 - 4)], fill=RED, width=3)
        d.polygon([(x1 - 2, y1 - 4), (x1 - 8, y1 - 4), (x1 - 2, y1 + 2)], fill=RED)
    elif kind == "bitcoin":
        d.ellipse([x0, y0, x1, y1], outline=col, width=3)
        f = font(int(s * 1.6))
        center_text(d, cx, cy - s * 0.8, "B", f, col)
    elif kind == "flame":
        d.polygon([(cx, y0), (cx + s * 0.7, cy), (cx + s * 0.4, y1), (cx - s * 0.4, y1), (cx - s * 0.7, cy)], fill=col)
        d.ellipse([cx - 4, cy, cx + 4, cy + 10], fill=(255, 200, 60))
    elif kind == "plane":
        d.polygon([(x0, cy), (cx, y0 + 2), (x1, cy), (cx + s * 0.2, cy + 3), (cx, y1), (cx - s * 0.2, cy + 3)], fill=col)
    elif kind == "capitol":
        d.pieslice([cx - s * 0.55, y0, cx + s * 0.55, cy + 2], 180, 360, fill=col)
        for i in (-1, 0, 1):
            d.rectangle([cx + i * s * 0.55 - 2, cy + 2, cx + i * s * 0.55 + 2, y1], fill=col)
        d.rectangle([x0, y1 - 3, x1, y1], fill=col)
    elif kind == "scales":
        d.line([(cx, y0), (cx, y1)], fill=col, width=3)
        d.line([(cx - s, y0 + 4), (cx + s, y0 + 4)], fill=col, width=3)
        d.polygon([(cx - s - 6, y0 + 4), (cx - s, y0 + 14), (cx - s + 6, y0 + 4)], outline=col, width=2)
        d.polygon([(cx + s - 6, y0 + 4), (cx + s, y0 + 14), (cx + s + 6, y0 + 4)], outline=col, width=2)
    elif kind == "boat":
        d.polygon([(cx, y0), (cx, cy + 4), (cx + s * 0.8, cy + 4)], fill=col)
        d.polygon([(x0, cy + 4), (x1, cy + 4), (cx + s * 0.6, y1), (cx - s * 0.6, y1)], fill=col)
    elif kind == "storm":
        d.ellipse([x0, y0 + 2, cx + 2, cy + 6], fill=col)
        d.ellipse([cx - 4, y0, x1, cy + 6], fill=col)
        d.line([(cx - s * 0.4, y1 - 6), (cx - s * 0.2, y1)], fill=col, width=2)
        d.line([(cx, y1 - 6), (cx + s * 0.2, y1)], fill=col, width=2)
        d.polygon([(cx + s * 0.5, cy + 4), (cx + s * 0.2, y1 - 2), (cx + s * 0.55, y1 - 2)], fill=(230, 140, 30))
    elif kind == "coins":
        for i, yy in enumerate((y0 + 2, cy - 2, cy + 6)):
            d.ellipse([cx - s + i * 3, yy, cx + s - i * 3, yy + 10], outline=col, width=2)
    elif kind == "doc":
        d.rectangle([x0 + 2, y0, x1 - 4, y1], outline=col, width=2)
        d.polygon([(x1 - 4, y0), (x1 - 4, y0 + 8), (x1 + 4, y0)], fill=col)
        for i, yy in enumerate((y0 + 8, y0 + 14, y0 + 20)):
            d.line([(x0 + 6, yy), (x1 - 8, yy)], fill=col, width=2)
    elif kind == "barrel":
        d.rectangle([x0 + 3, y0 + 2, x1 - 3, y1 - 2], outline=col, width=2)
        d.line([(x0 + 3, cy - 4), (x1 - 3, cy - 4)], fill=col, width=2)
        d.line([(x0 + 3, cy + 4), (x1 - 3, cy + 4)], fill=col, width=2)
    elif kind == "atom":
        d.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=col)
        d.ellipse([x0, cy - s * 0.4, x1, cy + s * 0.4], outline=col, width=2)
        d.ellipse([cx - s * 0.4, y0, cx + s * 0.4, y1], outline=col, width=2)
    elif kind == "phone":
        d.polygon([(cx - s, y0 + 4), (cx - s * 0.4, y0), (cx + s * 0.4, y0 + 6), (cx + s, y0 + 2),
                   (cx + s * 0.5, y1 - 4), (cx, y1 - 8), (cx - s * 0.5, y1 - 2)], fill=col)
    elif kind == "target":
        d.ellipse([x0, y0, x1, y1], outline=col, width=2)
        d.ellipse([cx - s * 0.5, cy - s * 0.5, cx + s * 0.5, cy + s * 0.5], outline=col, width=2)
        d.ellipse([cx - 3, cy - 3, cx + 3, cy + 3], fill=col)
    elif kind == "thermo":
        d.ellipse([cx - 6, y1 - 10, cx + 6, y1 + 2], fill=col)
        d.rectangle([cx - 3, y0, cx + 3, y1 - 4], fill=col)
        d.rectangle([cx - 1, cy, cx + 1, y1 - 6], fill=(230, 60, 40))
    elif kind == "senate":
        d.rectangle([x0, y0 + 8, x1, y0 + 12], fill=col)
        for i in (-1, 0, 1):
            d.rectangle([cx + i * s * 0.6 - 2, y0 + 12, cx + i * s * 0.6 + 2, y1 - 3], fill=col)
        d.rectangle([x0, y1 - 3, x1, y1], fill=col)
    elif kind == "medal":
        d.polygon([(cx - 6, y0), (cx + 6, y0), (cx + 2, cy - 2), (cx - 2, cy - 2)], fill=RED)
        d.ellipse([cx - s * 0.6, cy - 4, cx + s * 0.6, y1], outline=col, width=3)
        d.ellipse([cx - 3, cy + 4, cx + 3, cy + 10], fill=col)
    elif kind == "gavel":
        d.rectangle([cx - s, y0 + 2, cx + s * 0.3, y0 + 10], fill=col)
        d.line([(cx, y0 + 6), (cx + s * 0.7, y1 - 2)], fill=col, width=3)
    elif kind == "magnifier":
        d.ellipse([x0, y0, cx + 4, cy + 4], outline=col, width=3)
        d.line([(cx + 2, cy + 2), (x1, y1)], fill=col, width=3)
    elif kind == "wheat":
        d.line([(cx, y0), (cx, y1)], fill=col, width=2)
        for i, yy in enumerate((y0 + 4, y0 + 12, y0 + 20)):
            d.ellipse([cx - 8, yy, cx - 2, yy + 6], fill=col)
            d.ellipse([cx + 2, yy, cx + 8, yy + 6], fill=col)
    elif kind == "tent":
        d.polygon([(cx, y0), (x1, y1), (x0, y1)], fill=col)
        d.polygon([(cx, cy + 2), (cx + 6, y1), (cx - 6, y1)], fill=PAPER)
    elif kind == "parliament":
        d.polygon([(cx - s, y0 + 6), (cx, y0), (cx + s, y0 + 6)], fill=col)
        for i in (-1, 0, 1):
            d.rectangle([cx + i * s * 0.6 - 2, y0 + 6, cx + i * s * 0.6 + 2, y1], fill=col)
        d.rectangle([x0, y1 - 3, x1, y1], fill=col)
    elif kind == "quake":
        d.line([(x0, y1), (x1, y1)], fill=col, width=3)
        d.line([(cx - s * 0.5, y1), (cx - s * 0.2, cy), (cx, cy + 6), (cx + s * 0.3, cy - 2), (cx + s * 0.6, y1)], fill=col, width=2)
        d.line([(cx - s * 0.7, y0 + 6), (cx - s * 0.4, y0 + 12)], fill=col, width=2)


def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---- Masthead ----
    d.rectangle([0, 0, W, 116], fill=DARK)
    d.rectangle([0, 116, W, 120], fill=RED)
    center_text(d, W // 2, 8, "SATURDAY 5 DECEMBER 2026", font(52), CREAM)
    center_text(d, W // 2, 66, "T H E   W O R L D   I N   O N E   D A Y", font(26), (220, 180, 60))
    center_text(d, W // 2, 98,
                "EVERY STORY HAPPENED, WAS FIRST REPORTED, OR IS HAPPENING TODAY  \u00b7  SAT = TODAY  \u00b7  FRI = YESTERDAY  \u00b7  THU = THURSDAY",
                font(13, bold=False), (200, 200, 190))

    # ---- Lead strip: Fort Hood execution, TODAY 1 PM CT ----
    d.rectangle([0, 120, W, 240], fill=PANEL_BG)
    d.rectangle([0, 120, 10, 240], fill=RED)
    # pictogram: gate + firing squad silhouettes
    gx, gy = 78, 180
    d.rectangle([gx - 52, gy - 34, gx - 44, gy + 34], fill=INK)
    d.rectangle([gx + 44, gy - 34, gx + 52, gy + 34], fill=INK)
    d.rectangle([gx - 52, gy - 40, gx + 52, gy - 32], fill=INK)
    d.rectangle([gx - 30, gy - 28, gx + 30, gy - 16], fill=RED)
    center_text(d, gx, gy - 27, "FORT HOOD", font(9), CREAM)
    for i, fx in enumerate((-28, 0, 28)):
        d.ellipse([gx + fx - 6, gy + 6, gx + fx + 6, gy + 18], fill=INK)
        d.polygon([(gx + fx - 8, gy + 38), (gx + fx - 6, gy + 18), (gx + fx + 6, gy + 18), (gx + fx + 8, gy + 38)], fill=INK)
        d.line([(gx + fx - 12, gy + 26), (gx + fx + 12, gy + 26)], fill=INK, width=3)
    d.text((168, 132), "FIRST U.S. MILITARY EXECUTION IN 65 YEARS", font=font(30), fill=INK)
    d.text((168, 170), "Nidal Hasan faces a firing squad TODAY, 1 PM CT \u2014 first by firing", font=font(18), fill=INK)
    d.text((168, 194), "squad since 1945. Supreme Court refused a stay Friday.", font=font(18), fill=INK)
    d.rectangle([W - 118, 204, W - 18, 230], fill=RED)
    center_text(d, W - 68, 209, "SAT \u00b7 TODAY", font(14), CREAM)

    # ---- Jobs strip ----
    d.rectangle([0, 240, W, 308], fill=(234, 240, 251))
    d.rectangle([0, 240, 10, 308], fill=BLUE)
    d.text((24, 250), "US JOBS SHOCK: \u22126,000", font=font(30), fill=INK)
    d.text((24, 284), "November payrolls fall vs +90,000 expected \u00b7 jobless rate 4.0%", font=font(15, bold=False), fill=INK)
    # mini bar chart: Sep 3K, Oct 144K, Nov -6K
    bx = W - 300
    d.line([(bx, 288), (bx + 260, 288)], fill=INK, width=2)
    bars = [("SEP", 3, BLUE), ("OCT", 144, BLUE), ("NOV", -6, RED)]
    for i, (lab, val, col) in enumerate(bars):
        x = bx + 20 + i * 85
        hgt = max(3, abs(val) * 34 // 144)
        if val >= 0:
            d.rectangle([x, 288 - hgt, x + 44, 288], fill=col)
            d.text((x + 4, 288 - hgt - 15), str(val) + "K", font=font(11), fill=INK)
            d.text((x + 8, 288 - hgt - 28), lab, font=font(10), fill=GREY)
        else:
            d.rectangle([x, 288, x + 44, 288 + 8], fill=col)
            d.text((x + 2, 298), str(val) + "K", font=font(11), fill=INK)
            d.text((x + 8, 262), lab, font=font(10), fill=GREY)

    # ---- Grid: 6 x 6 panels ----
    top, cw, ch = 310, 170, 119
    for idx, (day, l1, l2, icon, accent) in enumerate(PANELS):
        r, c = divmod(idx, 6)
        x, y = 2 + c * cw, top + r * ch
        d.rectangle([x, y, x + cw - 2, y + ch - 2], fill=PANEL_BG, outline=(150, 145, 130), width=1)
        d.rectangle([x + 1, y + 1, x + 38, y + 17], fill=DAY_COLOR[day])
        center_text(d, x + 20, y + 4, day, font(11), CREAM)
        draw_icon(d, icon, x + cw // 2, y + 46, 17, accent)
        center_text(d, x + cw // 2, y + 70, l1, font(13), INK)
        center_text(d, x + cw // 2, y + 88, l2, font(13), INK)

    # footer line
    d.rectangle([0, H - 2, W, H], fill=DARK)
    return img


def main():
    img = build()
    p = img.convert("P", palette=Image.ADAPTIVE, colors=128)
    p.save("entry.png", optimize=True)
    for size in (128, 256):
        t = img.copy()
        t.thumbnail((size, size))
        t.convert("P", palette=Image.ADAPTIVE, colors=256).save(f"thumb-{size}.png", optimize=True)


if __name__ == "__main__":
    main()
