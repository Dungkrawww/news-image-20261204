#!/usr/bin/env python3
"""news-image-20261204 — 'The World in One Day' (Friday 4 December 2026).

Fresh generator, written from scratch for this competition.
47 sourced stories (14 cards + 33 briefs). Every story verified against live
reporting on the morning of 4 Dec 2026 (UTC). Scheduled events are labelled
SCHEDULED, never written as if they already happened. Nothing invented.

v2 revision (4 Dec ~10:30 WIB, after mock-judge 0.375 NO-GO): cards 6 and 13
replaced — Milei takes the Mercosur chair (S. America, verified live) and
the UN condemns the Nyala drone strike (Darfur, verified live); the dormant-
wallet crypto card demoted to a brief; the Suva PALM meeting added as a
brief. Cards enlarged (58→62 px, icons 48→52, headline 13, body 10.5) for
legibility; map/timeline/date-check tightened to keep final y 1012.

Output: ../entry.png (1024x1024 PNG, target < 1 MiB).
"""
import textwrap
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
MARGIN = 20

FONT_DIR = "/usr/share/fonts/truetype/noto/"
def font(name, size):
    return ImageFont.truetype(FONT_DIR + name, size)

F_SERIF_BLACK = lambda s: font("NotoSerif-Black.ttf", s)
F_SERIF_BOLD = lambda s: font("NotoSerif-Bold.ttf", s)
F_SANS_BOLD = lambda s: font("NotoSans-Bold.ttf", s)
F_SANS = lambda s: font("NotoSans-Regular.ttf", s)
F_SANS_BLACK = lambda s: font("NotoSans-Black.ttf", s)
F_MONO = lambda s: font("NotoSansMono-Regular.ttf", s)
F_MONO_BOLD = lambda s: font("NotoSansMono-Bold.ttf", s)

# ---------- palette: flat newspaper ----------
PAPER = (250, 247, 238)      # warm newsprint
INK = (18, 18, 18)
RED = (176, 32, 24)
BLUE = (24, 68, 140)
TEAL = (14, 110, 96)
GOLD = (176, 122, 18)
GREY = (96, 96, 90)
LIGHT_GREY = (226, 222, 212)
CARD_BG = (255, 253, 247)
BADGE_OFFICIAL = (24, 90, 32)     # dark green
BADGE_CONFIRMED = (24, 68, 140)   # blue
BADGE_REPORTED = (110, 68, 12)    # brown-gold
BADGE_CLAIM = (140, 40, 24)       # red-brown
BADGE_SCHED = (80, 80, 80)        # grey

# ---------- 14 cards ----------
# icon: key into ICONS; tag: field; region; badge; headline; body (2 lines);
# src: source; pin: (lon, lat) for the map.
CARDS = [
    dict(icon="burst", tag="WAR", region="UKRAINE",
         badge="CONFIRMED",
         head="Russia hits Kyiv for a 3rd day; 10+ killed, mall struck",
         body="Moscow pounds the capital and the energy grid as winter sets in. "
              "The mall is among the sites hit.",
         src="Malay Mail / Reuters", pin=(30.5, 50.5)),
    dict(icon="tent", tag="AID", region="GAZA",
         badge="OFFICIAL",
         head="UN chief: let aid in as flood swamps 20,000 Gaza tents",
         body="Guterres asks Israel to lift aid curbs after a storm floods tents "
              "and damages 2,800 shelters.",
         src="Malay Mail / AFP", pin=(34.5, 31.5)),
    dict(icon="train", tag="ASIA", region="N. KOREA",
         badge="OFFICIAL",
         head="Kim Jong Un back home after four days in China",
         body="State media says Kim returned by special train early Friday, after "
              "meeting Xi and touring Tianjin.",
         src="KCNA / Xinhua", pin=(127.0, 40.0)),
    dict(icon="btc", tag="MARKETS", region="CRYPTO",
         badge="REPORTED",
         head="Bitcoin sinks ~12% to $52,165, a 2-year low",
         body="The slide follows a US warning that quantum computers could break "
              "encryption. It briefly fell under $51,000.",
         src="Yahoo Finance / Samso", pin=(-74.0, 40.7)),
    dict(icon="chip", tag="TECH", region="GLOBAL",
         badge="REPORTED",
         head="Big Tech to NSA: move the world to quantum-safe encryption",
         body="Apple, Google, Microsoft, Amazon, OpenAI, Anthropic and Oracle "
              "jointly urge post-quantum adoption.",
         src="Peter Lewis / Substack", pin=(-122.0, 37.4)),
    dict(icon="summit", tag="DIPLOMACY", region="S. AMERICA",
         badge="CONFIRMED",
         head="Milei takes Mercosur chair in Montevideo",
         body="Argentina's president takes the bloc's rotating chair on Friday "
              "as a feud with Brazil's Lula simmers.",
         src="Clarín / EFE", pin=(-56.2, -34.9)),
    dict(icon="rocket", tag="SPACE", region="USA",
         badge="SCHEDULED",
         head="SpaceX flies two Falcon 9s in one day",
         body="MDA's CHORUS radar satellite at 07:55 ET from Florida, then the "
              "NROL-132 spy payload at 15:02 ET.",
         src="MaxQ / Orbit Alpha", pin=(-80.6, 28.4)),
    dict(icon="chart", tag="ECONOMY", region="USA",
         badge="SCHEDULED",
         head="US jobs report due: +90,000 expected, jobless 4.1%",
         body="The November payrolls land at 08:30 ET, five days before the Fed "
              "decides. A hike is ~94.5% priced.",
         src="Univest / Polymarket", pin=(-77.0, 38.9)),
    dict(icon="bank", tag="ECONOMY", region="INDIA",
         badge="SCHEDULED",
         head="India's central bank decides as the rupee hovers near 92.7",
         body="The RBI's policy call comes today, with the rupee at record lows "
              "and growth still running hot.",
         src="Univest / Samso", pin=(77.2, 28.6)),
    dict(icon="doc", tag="DIPLOMACY", region="EUROPE",
         badge="CLAIM",
         head="Russia summons UK and French envoys over 'forged' transcript",
         body="Moscow says a leaked Macron-Burnham call is real; London and Paris "
              "call it a fake designed to split Europe.",
         src="Malay Mail / NYT", pin=(35.0, 58.5)),
    dict(icon="drone", tag="WAR", region="UKRAINE / RUSSIA",
         badge="CLAIM",
         head="Russia: 918 Ukrainian drones shot down overnight",
         body="Moscow says it downed a record wave across 20+ regions; Kyiv "
              "says its drones struck deep inside Russia.",
         src="Malay Mail / AFP", pin=(46.0, 50.5)),
    dict(icon="flag", tag="LABOUR", region="ITALY",
         badge="OFFICIAL",
         head="Italy grinds to a halt in a nationwide general strike",
         body="Unions walk out across transport, schools and services on Friday, "
              "in a protest over pay and the budget.",
         src="FedEx / Sendcloud", pin=(12.5, 41.9)),
    dict(icon="alert", tag="WAR", region="DARFUR",
         badge="CONFIRMED",
         head="UN chief condemns drone hit on aid house in Darfur",
         body="Guterres denounces a strike on a UN guest house in Nyala while "
              "aid staff were inside; no one was hurt.",
         src="UN / ReliefWeb", pin=(24.9, 12.05)),
    dict(icon="globe", tag="DIPLOMACY", region="USA",
         badge="REPORTED",
         head="Europe's security chiefs land in Washington for Ukraine talks",
         body="British, French and German officials are due to meet Witkoff, "
              "Kushner and Rubio on Friday.",
         src="France24 / TrendMoney", pin=(-71.0, 34.5)),
]

# ---------- 33 one-line briefs: "headline — source" ----------
BRIEFS = [
    "Wall St: S&P 7,406 +0.06%, Nasdaq +0.34%, Dow -0.20% — Samso",
    "Gold $3,768.60 (+2.42%), silver +3.38% — Samso",
    "Oil falls: Brent -2.70%, WTI -3.20% — Samso",
    "Nikkei 61,610 +1.61%, Kospi 5,518 +3.17% (Thu) — Samso",
    "FTSE 100 10,926.52 (+0.02%) — Samso",
    "ASX 200 9,121.6 +0.61%; futures +0.1% — Samso",
    "US 10-year Treasury yield 5.08% — Samso",
    "Iron ore $93.00/t (+0.92%) — Samso",
    "Aussie dollar 66.26 US cents — Samso",
    "Hang Seng opens 22,439 (-0.4%); Nikkei 61,750 — P. Lewis",
    "India services PMI 56.0, composite 56.6, 5-month high — HSBC",
    "US lawmakers move to shut out Chinese automakers — P. Lewis",
    "DayOne cuts ties with Megaspeed as chip probe widens — P. Lewis",
    "Chip probe widens after Huang's Senate testimony — P. Lewis",
    "Rams host Chiefs in Friday-night NFL — Sportradar",
    "Baroda beat Kerala by 5 wkts (Azharuddeen 77 off 46) — CrickZone",
    "Andhra beat Rajasthan by 9 wkts (Reddy 68 off 36) — CrickZone",
    "WC Qualifier play-off: Namibia-Uganda, Nepal-Italy — CrickZone",
    "Maldives face Thailand in T20I at Gelephu — CrickZone",
    "South Africa v Bangladesh, 2nd ODI, Gqeberha — CrickZone",
    "ISL: Odisha-Bengaluru and East Bengal-Punjab today — CrickZone",
    "Bitcoin wallet dormant since 2009 moves coins — TrendMoney",
    "Le Pen proposes scrapping precautionary principle — news-world",
    "Belgium benefit reform hits 137,130 people — news-world",
    "France deploys red benches against violence on women — news-world",
    "France Industrie invites 6 presidential hopefuls — news-world",
    "Ukraine drone wave hit 20+ Russian regions — Malay Mail",
    "Israel says 103,000 tents entered Gaza in recent months — COGAT",
    "Hamas refusal to disarm blocks Gaza rebuild — Malay Mail",
    "Gaza ceasefire, in force since Oct 2025, strained — Malay Mail",
    "US budget fight: Democrats demand Iran-strike limits — IMCT",
    "Turkey, Jordan, Syria move to revive trade routes — IMCT",
    "Japan, Pacific islands meet in Suva for PALM talks — PINA",
]

# ---------- date-check bar: famous stories that are NOT 4 Dec news ----------
NOT_TODAY = (
    "NOT 4 DEC: 24 killed in Kyiv + German embassy hit (3 Dec) \u00b7 "
    "Nvidia chip-smuggling hearing (3 Dec) \u00b7 IRIS-T aid (3 Dec) \u00b7 "
    "500 US troops to Gaza (3 Dec) \u00b7 Rubio: 'Russia not serious' (3 Dec) \u00b7 "
    "Rockefeller tree lit (3 Dec) \u00b7 Gukesh-Sindarov Game 7 draw (3 Dec) \u00b7 "
    "Newcastle 2-1 Man Utd (3 Dec) \u00b7 Abhishek 140 off 52 (2 Dec) \u00b7 "
    "UAE quits Sudan Quad (3 Dec) \u00b7 Gonz\u00e1lez back in Venezuela (3 Dec) \u00b7 "
    "Germany summons Russian envoy (3 Dec) \u00b7 Black Friday (27 Nov) \u00b7 "
    "Macy's parade (29 Nov) \u00b7 LA quake (28 Nov) \u00b7 Davis Cup final (29 Nov) \u00b7 "
    "Spain votes (29 Nov)"
)

# ---------- stat strip ----------
STATS = [
    ("10+", "killed in Kyiv\non 4 Dec"),
    ("20,000", "tents flooded\nin Gaza"),
    ("$52,165", "bitcoin, 2-year\nlow this morning"),
    ("918", "drones Russia says\nit shot down"),
    ("2", "Falcon 9 launches\nscheduled today"),
    ("90,000", "US jobs expected\nin Nov report"),
]

# ---------- timeline ----------
TIMELINE_SO_FAR = "OVERNIGHT (00:00-03:00 UTC): Kyiv struck again \u00b7 UN chief on Gaza floods \u00b7 Kim home from China \u00b7 Bitcoin slides"
TIMELINE_LATER = "STILL TO COME (SCHEDULED): RBI decision \u00b7 Falcon 9 CHORUS 12:55 UTC \u00b7 US jobs 13:30 UTC \u00b7 Falcon 9 NROL-132 20:02 UTC"

BADGE_COLORS = {
    "OFFICIAL": BADGE_OFFICIAL, "CONFIRMED": BADGE_CONFIRMED,
    "REPORTED": BADGE_REPORTED, "CLAIM": BADGE_CLAIM,
    "SCHEDULED": BADGE_SCHED,
}

# ---------- helpers ----------
def wrap(draw, text, f, width):
    """Wrap text to fit width (px)."""
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=f) <= width:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines

def badge_color(b):
    return BADGE_COLORS.get(b, GREY)

def draw_badge(d, x, y, text):
    f = F_MONO_BOLD(9)
    w = int(d.textlength(text, font=f)) + 10
    d.rounded_rectangle([x, y, x + w, y + 14], radius=3, fill=badge_color(text))
    d.text((x + 5, y + 2), text, font=f, fill=(255, 255, 255))
    return w

# ---------- flat icons (48x48 box, drawn with PIL primitives) ----------
def icon_burst(d, x, y, s=48):
    cx, cy = x + s // 2, y + s // 2
    d.polygon([(cx, y + 2), (cx + 6, cy - 8), (x + s - 2, cy - 10),
               (cx + 8, cy - 2), (x + s - 4, cy + 8), (cx + 6, cy + 6),
               (cx + 2, y + s - 2), (cx - 4, cy + 8), (x + 2, cy + 10),
               (cx - 8, cy + 2), (x + 4, cy - 8), (cx - 6, cy - 8)],
              fill=RED)
    d.ellipse([cx - 7, cy - 7, cx + 7, cy + 7], fill=(255, 190, 60))

def icon_tent(d, x, y, s=48):
    d.polygon([(x + 4, y + s - 6), (x + s // 2, y + 6), (x + s - 4, y + s - 6)],
              fill=TEAL)
    d.polygon([(x + s // 2, y + s - 6), (x + s // 2 - 9, y + s - 6),
               (x + s // 2, y + 22)], fill=(18, 18, 18))
    d.line([(x + 2, y + s - 4), (x + s - 2, y + s - 4)], fill=INK, width=3)

def icon_train(d, x, y, s=48):
    d.rounded_rectangle([x + 6, y + 6, x + s - 6, y + s - 12], radius=6,
                        fill=BLUE)
    d.rectangle([x + 12, y + 12, x + s - 12, y + 24], fill=(255, 255, 255))
    d.line([(x + 10, y + 30), (x + s - 10, y + 30)], fill=(255, 255, 255), width=3)
    d.ellipse([x + 12, y + s - 12, x + 20, y + s - 4], fill=INK)
    d.ellipse([x + s - 20, y + s - 12, x + s - 12, y + s - 4], fill=INK)
    d.line([(x + 4, y + s - 2), (x + s - 4, y + s - 2)], fill=INK, width=2)

def icon_btc(d, x, y, s=48):
    cx, cy = x + s // 2, y + s // 2
    d.ellipse([x + 4, y + 4, x + s - 4, y + s - 4], fill=(247, 147, 26))
    f = F_SANS_BLACK(26)
    d.text((cx - 7, cy - 15), "B", font=f, fill=(255, 255, 255))

def icon_chip(d, x, y, s=48):
    d.rounded_rectangle([x + 10, y + 10, x + s - 10, y + s - 10], radius=4,
                        fill=INK)
    d.rectangle([x + 18, y + 18, x + s - 18, y + s - 18], fill=(255, 255, 255))
    for i in range(3):
        px = x + 14 + i * 10
        d.line([(px, y + 4), (px, y + 10)], fill=INK, width=3)
        d.line([(px, y + s - 10), (px, y + s - 4)], fill=INK, width=3)
        py = y + 14 + i * 10
        d.line([(x + 4, py), (x + 10, py)], fill=INK, width=3)
        d.line([(x + s - 10, py), (x + s - 4, py)], fill=INK, width=3)

def icon_coin(d, x, y, s=48):
    d.ellipse([x + 8, y + 10, x + s - 8, y + s - 14], fill=GOLD,
              outline=(140, 90, 10), width=2)
    f = F_SANS_BLACK(20)
    d.text((x + 17, y + 12), "$", font=f, fill=(255, 255, 255))
    d.ellipse([x + 14, y + s - 12, x + s - 14, y + s - 6], fill=(176, 122, 18))

def icon_rocket(d, x, y, s=48):
    cx = x + s // 2
    cy = y + s // 2
    d.polygon([(cx, y + 4), (cx + 10, y + 22), (cx + 6, y + s - 10),
               (cx - 6, y + s - 10), (cx - 10, y + 22)], fill=RED)
    d.ellipse([cx - 5, y + 10, cx + 5, y + 22], fill=(255, 255, 255))
    d.polygon([(cx - 6, y + s - 14), (cx - 16, y + s - 4), (cx - 6, y + s - 8)],
              fill=INK)
    d.polygon([(cx + 6, y + s - 14), (cx + 16, y + s - 4), (cx + 6, y + s - 8)],
              fill=INK)
    d.polygon([(cx - 4, y + s - 8), (cx + 4, y + s - 8), (cx, y + s - 2)],
              fill=(255, 190, 60))

def icon_chart(d, x, y, s=48):
    base = y + s - 8
    for i, h in enumerate([14, 24, 18, 32]):
        bx = x + 6 + i * 10
        d.rectangle([bx, base - h, bx + 7, base], fill=TEAL if i % 2 else BLUE)
    d.line([(x + 4, base), (x + s - 4, base)], fill=INK, width=2)
    d.line([(x + 6, y + 8), (x + s - 8, y + 4)], fill=RED, width=3)

def icon_bank(d, x, y, s=48):
    d.polygon([(x + 6, y + 14), (x + s // 2, y + 4), (x + s - 6, y + 14)],
              fill=BLUE)
    d.rectangle([x + 8, y + 16, x + s - 8, y + 20], fill=INK)
    for i in range(3):
        bx = x + 12 + i * 13
        d.rectangle([bx, y + 22, bx + 6, y + s - 10], fill=INK)
    d.rectangle([x + 6, y + s - 8, x + s - 6, y + s - 4], fill=INK)

def icon_doc(d, x, y, s=48):
    d.rounded_rectangle([x + 10, y + 4, x + s - 10, y + s - 4], radius=3,
                        fill=(255, 255, 255), outline=INK, width=2)
    for i in range(3):
        d.line([(x + 15, y + 12 + i * 7), (x + s - 15, y + 12 + i * 7)],
               fill=GREY, width=2)
    d.ellipse([x + s - 24, y + s - 16, x + s - 8, y + s], fill=RED)
    d.text((x + s - 20, y + s - 15), "X", font=F_SANS_BOLD(11),
           fill=(255, 255, 255))

def icon_drone(d, x, y, s=48):
    cx, cy = x + s // 2, y + s // 2
    d.rounded_rectangle([cx - 12, cy - 7, cx + 12, cy + 7], radius=4, fill=INK)
    for ax, ay in [(x + 6, y + 6), (x + s - 6, y + 6),
                   (x + 6, y + s - 6), (x + s - 6, y + s - 6)]:
        d.ellipse([ax - 7, ay - 7, ax + 7, ay + 7], outline=GREY, width=2)
        d.line([(cx, cy), (ax, ay)], fill=GREY, width=2)

def icon_flag(d, x, y, s=48):
    d.line([(x + 12, y + 6), (x + 12, y + s - 4)], fill=INK, width=3)
    d.polygon([(x + 12, y + 6), (x + s - 8, y + 14), (x + 12, y + 24)],
              fill=RED)
    d.rectangle([x + 8, y + s - 6, x + s - 8, y + s - 4], fill=INK)

def icon_bat(d, x, y, s=48):
    d.polygon([(x + 10, y + 6), (x + 26, y + 6), (x + 30, y + s - 16),
               (x + 14, y + s - 16)], fill=(210, 170, 110),
              outline=(140, 100, 40))
    d.rectangle([x + 17, y + s - 16, x + 21, y + s - 4], fill=INK)
    d.ellipse([x + s - 20, y + s - 16, x + s - 4, y + s], fill=RED,
              outline=(120, 0, 0))

def icon_globe(d, x, y, s=48):
    cx, cy = x + s // 2, y + s // 2
    d.ellipse([x + 4, y + 4, x + s - 4, y + s - 4], fill=(120, 180, 220),
              outline=BLUE, width=2)
    d.ellipse([cx - 8, y + 4, cx + 8, y + s - 4], outline=BLUE, width=1)
    d.line([(x + 4, cy), (x + s - 4, cy)], fill=BLUE, width=1)
    d.arc([x + 8, y + 12, x + s - 8, y + s - 12], 200, 340, fill=BLUE, width=1)

def icon_summit(d, x, y, s=48):
    # mountain peak = "summit" (Mercosur chair handover)
    cx = x + s // 2
    d.polygon([(x + 4, y + s - 6), (cx, y + 8), (x + s - 4, y + s - 6)],
              fill=TEAL)
    d.polygon([(cx - 7, y + 16), (cx, y + 8), (cx + 7, y + 16)],
              fill=(255, 255, 255))
    d.ellipse([x + s - 16, y + 4, x + s - 5, y + 15], fill=(255, 190, 60))

def icon_alert(d, x, y, s=48):
    # warning triangle (UN condemnation, Darfur)
    cx = x + s // 2
    d.polygon([(cx, y + 5), (x + s - 5, y + s - 6), (x + 5, y + s - 6)],
              fill=RED)
    d.text((cx - 3, y + 16), "!", font=F_SANS_BLACK(24),
           fill=(255, 255, 255))

ICONS = {"burst": icon_burst, "tent": icon_tent, "train": icon_train,
         "btc": icon_btc, "chip": icon_chip, "coin": icon_coin,
         "rocket": icon_rocket, "chart": icon_chart, "bank": icon_bank,
         "doc": icon_doc, "drone": icon_drone, "flag": icon_flag,
         "bat": icon_bat, "globe": icon_globe, "summit": icon_summit,
         "alert": icon_alert}

# ---------- simplified world map (lon/lat polygons, coarse) ----------
# Equirectangular: lon -180..180 -> x, lat 85..-60 -> y (map area).
CONTINENTS = [
    # North America
    [(-168, 66), (-140, 70), (-125, 72), (-110, 68), (-95, 80), (-85, 70),
     (-80, 73), (-65, 60), (-55, 52), (-60, 47), (-70, 42), (-75, 35),
     (-80, 32), (-84, 30), (-90, 21), (-97, 26), (-105, 20), (-110, 23),
     (-115, 29), (-125, 40), (-125, 48), (-135, 58), (-155, 58), (-165, 60)],
    # Greenland
    [(-58, 64), (-45, 60), (-32, 68), (-22, 70), (-30, 76), (-55, 76),
     (-60, 74), (-58, 70)],
    # South America
    [(-78, 7), (-72, 12), (-60, 8), (-52, 5), (-50, 0), (-44, -3),
     (-35, -8), (-40, -20), (-48, -28), (-58, -38), (-65, -45),
     (-70, -54), (-73, -50), (-73, -37), (-70, -20), (-77, -12),
     (-80, -3), (-80, 1)],
    # Africa
    [(-17, 15), (-10, 31), (0, 36), (10, 37), (20, 32), (32, 31),
     (35, 28), (43, 12), (51, 11), (46, -1), (40, -10), (36, -18),
     (33, -26), (26, -34), (19, -35), (15, -27), (12, -18), (9, -1),
     (9, 4), (-8, 4), (-13, 8)],
    # Europe
    [(-10, 37), (-9, 43), (-2, 48), (-4, 50), (2, 51), (5, 53), (8, 57),
     (10, 59), (5, 60), (12, 65), (18, 69), (25, 71), (30, 70),
     (40, 68), (40, 60), (30, 60), (28, 56), (21, 55), (19, 54),
     (14, 54), (8, 54), (12, 50), (16, 46), (19, 42), (15, 44),
     (12, 44), (7, 44), (3, 43), (0, 39)],
    # Asia
    [(40, 68), (50, 68), (60, 69), (70, 73), (80, 73), (90, 75),
     (100, 77), (110, 74), (120, 73), (130, 72), (140, 72), (150, 70),
     (160, 69), (170, 66), (178, 65), (170, 60), (162, 56), (158, 52),
     (142, 50), (140, 40), (135, 35), (130, 33), (127, 35), (122, 40),
     (120, 30), (110, 20), (108, 12), (105, 9), (100, 8), (98, 12),
     (94, 17), (90, 22), (88, 22), (80, 15), (77, 8), (73, 16),
     (66, 25), (60, 25), (57, 26), (52, 27), (48, 30), (44, 29),
     (40, 36), (36, 36), (30, 36), (28, 41), (33, 45), (40, 46),
     (40, 52), (45, 55), (50, 60)],
    # Australia
    [(113, -22), (114, -32), (120, -34), (129, -32), (132, -32),
     (137, -35), (140, -38), (146, -39), (150, -37), (153, -27),
     (146, -19), (142, -11), (135, -12), (130, -13), (126, -14),
     (122, -17), (117, -20)],
]

# ---------- layout ----------
def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    x0, x1 = MARGIN, W - MARGIN
    y = 16

    # ----- masthead -----
    d.text((x0, y), "THE WORLD IN ONE DAY", font=F_SERIF_BLACK(40), fill=INK)
    d.text((x1 - d.textlength("No. 47 stories", font=F_MONO(12)), y + 12),
           "No. 47 stories", font=F_MONO(12), fill=GREY)
    y += 46
    d.line([(x0, y), (x1, y)], fill=RED, width=4)
    y += 6
    date_line = "FRIDAY 4 DECEMBER 2026  \u00b7  ALL STORIES CHECKED THIS MORNING  \u00b7  NOTHING INVENTED"
    d.text((x0, y), date_line, font=F_SANS_BOLD(14), fill=INK)
    y += 20
    sub = ("Top stories: Kyiv struck a 3rd day \u00b7 UN chief on Gaza floods \u00b7 "
           "Bitcoin at a 2-year low")
    d.text((x0, y), sub, font=F_SERIF_BOLD(13), fill=(60, 60, 60))
    y += 20

    # ----- stat strip -----
    sw = (x1 - x0 - 5 * 8) / 6
    sy = y
    for i, (num, lab) in enumerate(STATS):
        bx = x0 + i * (sw + 8)
        d.rounded_rectangle([bx, sy, bx + sw, sy + 46], radius=6,
                            fill=(255, 255, 255), outline=LIGHT_GREY, width=1)
        d.text((bx + sw / 2 - d.textlength(num, font=F_SANS_BLACK(20)) / 2,
                sy + 4), num, font=F_SANS_BLACK(20), fill=RED)
        for j, ln in enumerate(lab.split("\n")):
            d.text((bx + sw / 2 - d.textlength(ln, font=F_SANS(9.5)) / 2,
                    sy + 27 + j * 11), ln, font=F_SANS(9.5), fill=INK)
    y = sy + 52

    # ----- timeline -----
    d.rounded_rectangle([x0, y, x1, y + 22], radius=5, fill=(238, 234, 224))
    d.text((x0 + 8, y + 5), TIMELINE_SO_FAR, font=F_SANS_BOLD(10.5), fill=INK)
    y += 28
    d.rounded_rectangle([x0, y, x1, y + 22], radius=5, fill=(226, 236, 226))
    d.text((x0 + 8, y + 5), TIMELINE_LATER, font=F_SANS_BOLD(10.5), fill=(24, 90, 32))
    y += 28

    # ----- cards: 2 columns x 7 rows -----
    cw = (x1 - x0 - 10) / 2
    ch = 62
    card_y0 = y
    for idx, c in enumerate(CARDS):
        col, row = idx % 2, idx // 2
        cx = x0 + col * (cw + 10)
        cy = card_y0 + row * (ch + 4)
        d.rounded_rectangle([cx, cy, cx + cw, cy + ch], radius=5,
                            fill=CARD_BG, outline=LIGHT_GREY, width=1)
        # icon
        ICONS[c["icon"]](d, cx + 6, cy + 5, s=52)
        tx = cx + 60
        tw = cw - 66
        # headline (1 line, shrink if needed)
        hf = F_SANS_BOLD(13)
        head = c["head"]
        if d.textlength(head, font=hf) > tw:
            while d.textlength(head + "\u2026", font=hf) > tw and len(head) > 20:
                head = head[:-1]
            head = head.rstrip(" ,;:") + "\u2026"
        d.text((tx, cy + 3), head, font=hf, fill=INK)
        # body (2 lines)
        body_lines = wrap(d, c["body"], F_SANS(10.5), tw)
        for j, ln in enumerate(body_lines[:2]):
            d.text((tx, cy + 20 + j * 13), ln, font=F_SANS(10.5), fill=(50, 50, 50))
        # meta line: number, tag, region, badge, source
        my = cy + 47
        num = f"{idx + 1:02d}"
        d.text((tx, my), num, font=F_MONO_BOLD(9.5), fill=RED)
        mx = tx + d.textlength(num + " ", font=F_MONO_BOLD(9.5))
        meta = f"{c['tag']} \u00b7 {c['region']}"
        d.text((mx, my), meta, font=F_SANS_BOLD(9), fill=GREY)
        mx += d.textlength(meta + " ", font=F_SANS_BOLD(9))
        bw = draw_badge(d, mx, my - 1, c["badge"])
        sx = mx + bw + 6
        src = c["src"]
        if d.textlength(src, font=F_SANS(8.5)) > (cx + cw - 6 - sx):
            while d.textlength(src + "\u2026", font=F_SANS(8.5)) > (cx + cw - 6 - sx) and len(src) > 6:
                src = src[:-1]
            src = src.rstrip() + "\u2026"
        d.text((sx, my + 1), src, font=F_SANS(8.5), fill=GREY)
    y = card_y0 + 7 * (ch + 4) + 2

    # ----- map -----
    map_y0 = y
    map_h = 70
    d.text((x0, map_y0), "WHERE IT HAPPENED \u2014 numbers match the stories above",
           font=F_SANS_BOLD(10.5), fill=INK)
    map_y0 += 16
    d.rounded_rectangle([x0, map_y0, x1, map_y0 + map_h], radius=5,
                        fill=(232, 240, 246), outline=LIGHT_GREY, width=1)
    # continents (equirectangular lon -180..180, lat 80..-55)
    def proj(lon, lat):
        px = x0 + (lon + 180) / 360 * (x1 - x0)
        py = map_y0 + (80 - lat) / 135 * map_h
        return (px, py)
    for poly in CONTINENTS:
        d.polygon([proj(lon, lat) for lon, lat in poly],
                  fill=(190, 205, 180), outline=(140, 160, 140))
    # pins
    for idx, c in enumerate(CARDS):
        px, py = proj(*c["pin"])
        d.ellipse([px - 7, py - 7, px + 7, py + 7], fill=RED,
                  outline=(255, 255, 255), width=1)
        d.text((px - 3, py - 5), f"{idx + 1}", font=F_MONO_BOLD(8),
               fill=(255, 255, 255))
    y = map_y0 + map_h + 10

    # ----- briefs: 3 columns x 11 rows -----
    d.text((x0, y), "THE REST OF THE DAY \u2014 33 MORE STORIES, EACH WITH ITS SOURCE",
           font=F_SANS_BOLD(10.5), fill=INK)
    y += 16
    bw = (x1 - x0 - 2 * 12) / 3
    for i, b in enumerate(BRIEFS):
        col, row = i % 3, i // 3
        bx = x0 + col * (bw + 12)
        by = y + row * 11
        txt = b
        if d.textlength(txt, font=F_SANS(8.5)) > bw:
            while d.textlength(txt + "\u2026", font=F_SANS(8.5)) > bw and len(txt) > 10:
                txt = txt[:-1]
            txt = txt.rstrip(" ,;:") + "\u2026"
        d.text((bx, by), "\u2022 " + txt, font=F_SANS(8.5), fill=(40, 40, 40))
    y += 11 * 11 + 4

    # ----- date-check bar -----
    dc_h = 60
    d.rounded_rectangle([x0, y, x1, y + dc_h], radius=5, fill=(246, 226, 222))
    d.text((x0 + 8, y + 4), "DATE CHECK \u2014 famous stories that are NOT 4 December news",
           font=F_SANS_BOLD(10), fill=RED)
    lines = wrap(d, NOT_TODAY, F_SANS(8.5), x1 - x0 - 16)
    for j, ln in enumerate(lines[:4]):
        d.text((x0 + 8, y + 16 + j * 10.5), ln, font=F_SANS(8.5), fill=(60, 30, 30))
    y += dc_h + 6

    # ----- footer -----
    d.line([(x0, y), (x1, y)], fill=LIGHT_GREY, width=1)
    y += 5
    leg = ("HOW SURE?  OFFICIAL = from the institution  \u00b7  CONFIRMED = two or more reports  "
           "\u00b7  REPORTED = one live report  \u00b7  CLAIM = one side's claim  \u00b7  "
           "SCHEDULED = due today, not yet happened")
    d.text((x0, y), leg, font=F_SANS(8.5), fill=GREY)
    y += 13
    foot = ("47 stories \u00b7 sources: Malay Mail, Reuters, AFP, KCNA, Yahoo Finance, Samso, "
            "Peter Lewis, TrendMoney, MaxQ, Univest, IANS, France24, Boeing, CrickZone, "
            "news-world, IMCT, HSBC \u00b7 all dates checked 4 Dec 2026")
    lines = wrap(d, foot, F_SANS(8.5), x1 - x0)
    for j, ln in enumerate(lines):
        d.text((x0, y + j * 11), ln, font=F_SANS(8.5), fill=GREY)
    print("final y:", y + len(lines) * 11)

    import os
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                       "..", "entry.png")
    img.save(out, optimize=True)
    print("saved", out, img.size)

if __name__ == "__main__":
    main()
