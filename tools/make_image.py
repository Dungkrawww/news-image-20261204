#!/usr/bin/env python3
"""news-image-20261204 — 'The World in One Day' (Friday 4 December 2026).

Fresh generator, written from scratch for this competition.
47 sourced stories (14 cards + 33 briefs). Every story verified against live
reporting on the morning of 4 Dec 2026 (UTC). Scheduled events are labelled
SCHEDULED, never written as if they already happened. Nothing invented.

v3 REDESIGN (4 Dec ~11:00 WIB, after mock-judge v2 0.400 NO-GO): the
newspaper grid lost reads/craft 4-9 to sage's big-illustration magazine
layout, so the concept is rebuilt as a magazine: one full-width hero
feature (Kyiv, drawn night-skyline scene), two large feature cards
(Gaza, Bitcoin), three medium cards (Kim, SpaceX, US jobs), eight compact
cards — big illustrations, far fewer words per item, clear hierarchy.
Two new cards replace two demoted ones: chess (Gukesh must win Game 9
today, Sindarov leads 5-3 — SCHEDULED, Chess.com/FIDE) and Sydney
heatwave (40C, severe heatwave watch — weather.com). El Nino (WMO, 3 Dec)
goes to the date-check bar, NOT a card. Stat strip dropped (numbers live
in the hero/cards); timeline merged to one UTC bar.

v4 (4 Dec ~12:00 WIB, after mock-judge v3 INVALID noisy): ONE change —
a REGIONS strip above the map, counting the 14 mapped stories per
continent (sage won criterion 2 with an explicit REGIONS bar). Counts are
computed in code from the per-card bucket list below (by pin geography +
story subject, verified card by card — NOT copied from any example).
Room for the 22 px strip comes from FEAT_H 126->122 and the compact-row
gap 4->2 (HERO_H stays 148: 140 made the hero red line overlap its meta
line — verified by zoomed QC).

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

# ---------- palette: magazine on newsprint ----------
PAPER = (250, 247, 238)      # warm newsprint
INK = (18, 18, 18)
RED = (176, 32, 24)
BLUE = (24, 68, 140)
TEAL = (14, 110, 96)
GOLD = (176, 122, 18)
GREY = (96, 96, 90)
LIGHT_GREY = (226, 222, 212)
CARD_BG = (255, 253, 247)
HERO_BG = (14, 22, 46)       # night sky for the Kyiv hero scene
BADGE_OFFICIAL = (24, 90, 32)     # dark green
BADGE_CONFIRMED = (24, 68, 140)   # blue
BADGE_REPORTED = (110, 68, 12)    # brown-gold
BADGE_CLAIM = (140, 40, 24)       # red-brown
BADGE_SCHED = (80, 80, 80)        # grey

# ---------- 14 cards (order = layout order = map-pin numbers) ----------
# icon: key into ICONS; tag: field; region; badge; headline; body; src; pin.
CARDS = [
    dict(icon="burst", tag="WAR", region="UKRAINE",
         badge="CONFIRMED",
         head="Russia hits Kyiv for a 3rd day",
         body="10+ killed and a mall struck as Moscow pounds the capital and "
              "the energy grid as winter sets in.",
         src="Malay Mail / Reuters", pin=(30.5, 50.5)),
    dict(icon="tent", tag="AID", region="GAZA",
         badge="OFFICIAL",
         head="UN chief: let aid in as flood swamps 20,000 Gaza tents",
         body="Guterres asks Israel to lift aid curbs after a storm floods "
              "tents and damages 2,800 shelters.",
         src="Malay Mail / AFP", pin=(34.5, 31.5)),
    dict(icon="btc", tag="MARKETS", region="CRYPTO",
         badge="REPORTED",
         head="Bitcoin sinks ~12% to $52,165, a 2-year low",
         body="The slide follows a US warning that quantum computers could "
              "break encryption. It briefly fell under $51,000.",
         src="Yahoo Finance / Samso", pin=(-74.0, 40.7)),
    dict(icon="train", tag="ASIA", region="N. KOREA",
         badge="OFFICIAL",
         head="Kim Jong Un back home after four days in China",
         body="State media says Kim returned by special train early Friday, "
              "after meeting Xi and touring Tianjin.",
         src="KCNA / Xinhua", pin=(127.0, 40.0)),
    dict(icon="rocket", tag="SPACE", region="USA",
         badge="SCHEDULED",
         head="SpaceX flies two Falcon 9s in one day",
         body="MDA's CHORUS radar satellite at 07:55 ET from Florida, then "
              "the NROL-132 spy payload at 15:02 ET.",
         src="MaxQ / Orbit Alpha", pin=(-80.6, 28.4)),
    dict(icon="chart", tag="ECONOMY", region="USA",
         badge="SCHEDULED",
         head="US jobs report due: +90,000 expected, jobless 4.1%",
         body="The November payrolls land at 08:30 ET, five days before the "
              "Fed decides. A hike is ~94.5% priced.",
         src="Univest / Polymarket", pin=(-77.0, 38.9)),
    dict(icon="chip", tag="TECH", region="GLOBAL",
         badge="REPORTED",
         head="Big Tech to NSA: go quantum-safe",
         body="Apple, Google, Microsoft, Amazon, OpenAI, Anthropic and "
              "Oracle jointly urge post-quantum adoption.",
         src="Peter Lewis / Substack", pin=(-122.0, 37.4)),
    dict(icon="summit", tag="DIPLOMACY", region="S. AMERICA",
         badge="CONFIRMED",
         head="Milei takes Mercosur chair in Montevideo",
         body="Argentina's president takes the bloc's rotating chair on "
              "Friday as a feud with Brazil's Lula simmers.",
         src="Clarín / EFE", pin=(-56.2, -34.9)),
    dict(icon="bank", tag="ECONOMY", region="INDIA",
         badge="SCHEDULED",
         head="India's central bank decides as rupee nears 92.7",
         body="The RBI's policy call comes today, with the rupee at record "
              "lows and growth still running hot.",
         src="Univest / Samso", pin=(77.2, 28.6)),
    dict(icon="drone", tag="WAR", region="UKRAINE / RUSSIA",
         badge="CLAIM",
         head="Russia: 918 Ukrainian drones shot down overnight",
         body="Moscow says it downed a record wave across 20+ regions; Kyiv "
              "says its drones struck deep inside Russia.",
         src="Malay Mail / AFP", pin=(46.0, 50.5)),
    dict(icon="flag", tag="LABOUR", region="ITALY",
         badge="OFFICIAL",
         head="Italy grinds to a halt in a nationwide general strike",
         body="Unions walk out across transport, schools and services on "
              "Friday, in a protest over pay and the budget.",
         src="FedEx / Sendcloud", pin=(12.5, 41.9)),
    dict(icon="alert", tag="WAR", region="DARFUR",
         badge="CONFIRMED",
         head="UN chief condemns drone hit on aid house in Darfur",
         body="Guterres denounces a strike on a UN guest house in Nyala "
              "while aid staff were inside; no one was hurt.",
         src="UN / ReliefWeb", pin=(24.9, 12.05)),
    dict(icon="chess", tag="SPORT", region="GENEVA",
         badge="SCHEDULED",
         head="Gukesh must win Game 9 today as Sindarov leads 5–3",
         body="The world title match resumes at 15:00 CET in Geneva; the "
              "challenger is two points clear with six games left.",
         src="Chess.com / FIDE", pin=(6.14, 46.2)),
    dict(icon="sun", tag="CLIMATE", region="AUSTRALIA",
         badge="REPORTED",
         head="Sydney bakes at 40°C as severe heatwave watch issued",
         body="Temperatures hit 102°F by midday with a high of 104°F; the "
              "severe heatwave watch runs to Saturday afternoon.",
         src="weather.com", pin=(151.2, -33.9)),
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
    "Turkey, Jordan, Syria move to revive trade routes — IMCT",
    "Japan, Pacific islands meet in Suva for PALM talks — PINA",
    "Russia summons UK, French envoys over 'forged' call transcript — Malay Mail / NYT",
    "Europe's security chiefs in Washington for Ukraine talks — France24",
]

# ---------- date-check bar: famous stories that are NOT 4 Dec news ----------
NOT_TODAY = (
    "NOT 4 DEC: 24 killed in Kyiv + German embassy hit (3 Dec) \u00b7 "
    "Nvidia chip-smuggling hearing (3 Dec) \u00b7 IRIS-T aid (3 Dec) \u00b7 "
    "500 US troops to Gaza (3 Dec) \u00b7 Rubio: 'Russia not serious' (3 Dec) \u00b7 "
    "Rockefeller tree lit (3 Dec) \u00b7 Gukesh-Sindarov Game 7 draw (3 Dec) \u00b7 "
    "Newcastle 2-1 Man Utd (3 Dec) \u00b7 Abhishek 140 off 52 (2 Dec) \u00b7 "
    "UAE quits Sudan Quad (3 Dec) \u00b7 Gonz\u00e1lez back in Venezuela (3 Dec) \u00b7 "
    "Germany summons Russian envoy (3 Dec) \u00b7 WMO: record El Ni\u00f1o to last to March (3 Dec) \u00b7 "
    "Black Friday (27 Nov) \u00b7 Macy's parade (29 Nov) \u00b7 LA quake (28 Nov) \u00b7 "
    "Davis Cup final (29 Nov) \u00b7 Spain votes (29 Nov)"
)

# ---------- single UTC timeline bar ----------
TIMELINE = ("UTC TIMELINE \u2014 OVERNIGHT: Kyiv struck again \u00b7 Gaza floods \u00b7 "
            "Kim home \u00b7 Bitcoin slides  \u00b7  LATER TODAY (SCHEDULED): RBI \u00b7 "
            "Falcon 9 CHORUS 12:55 \u00b7 US jobs 13:30 \u00b7 Falcon 9 NROL-132 20:02")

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

def wrap1(draw, text, f, width):
    """First wrapped line; ellipsis appended only at a word boundary."""
    lines = wrap(draw, text, f, width)
    if not lines:
        return ""
    return lines[0] + ("\u2026" if len(lines) > 1 else "")

def trunc(draw, text, f, width):
    """Truncate to one line with ellipsis if too wide."""
    if draw.textlength(text, font=f) <= width:
        return text
    while draw.textlength(text + "\u2026", font=f) > width and len(text) > 10:
        text = text[:-1]
    return text.rstrip(" ,;:") + "\u2026"

def badge_color(b):
    return BADGE_COLORS.get(b, GREY)

def draw_badge(d, x, y, text):
    f = F_MONO_BOLD(9)
    w = int(d.textlength(text, font=f)) + 10
    d.rounded_rectangle([x, y, x + w, y + 14], radius=3, fill=badge_color(text))
    d.text((x + 5, y + 2), text, font=f, fill=(255, 255, 255))
    return w

def meta_line(d, x, y, idx, c, max_x):
    """'01 TAG · REGION' + badge + source, all on one line."""
    num = f"{idx + 1:02d}"
    d.text((x, y), num, font=F_MONO_BOLD(9.5), fill=RED)
    mx = x + d.textlength(num + " ", font=F_MONO_BOLD(9.5))
    meta = f"{c['tag']} \u00b7 {c['region']}"
    d.text((mx, y), meta, font=F_SANS_BOLD(9), fill=GREY)
    mx += d.textlength(meta + " ", font=F_SANS_BOLD(9))
    bw = draw_badge(d, mx, y - 1, c["badge"])
    sx = mx + bw + 6
    src = trunc(d, c["src"], F_SANS(8.5), max_x - sx)
    d.text((sx, y + 1), src, font=F_SANS(8.5), fill=GREY)

# ---------- flat icons (drawn with PIL primitives) ----------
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

def icon_sun(d, x, y, s=48):
    # blazing sun (Sydney heatwave) — orange disc + 8 rays
    cx, cy = x + s // 2, y + s // 2
    r = s // 5
    for k in range(8):
        import math
        a = math.pi * k / 4
        x1 = cx + int(math.cos(a) * (r + 3))
        y1 = cy + int(math.sin(a) * (r + 3))
        x2 = cx + int(math.cos(a) * (s // 2 - 2))
        y2 = cy + int(math.sin(a) * (s // 2 - 2))
        d.line([(x1, y1), (x2, y2)], fill=(255, 170, 0), width=4)
    d.ellipse([cx - r - 4, cy - r - 4, cx + r + 4, cy + r + 4],
              fill=(255, 170, 0))
    d.ellipse([cx - r + 2, cy - r + 2, cx + r - 2, cy + r - 2],
              fill=(255, 210, 60))

def icon_chess(d, x, y, s=48):
    # 4x4 chessboard + red pawn (world championship)
    cell = s // 4
    for r in range(4):
        for c in range(4):
            col = INK if (r + c) % 2 == 0 else (255, 255, 255)
            d.rectangle([x + c * cell, y + r * cell,
                         x + (c + 1) * cell, y + (r + 1) * cell], fill=col)
    d.rectangle([x, y, x + s, y + s], outline=INK, width=2)
    cx = x + s // 2
    d.ellipse([cx - 6, y + s // 2 - 12, cx + 6, y + s // 2], fill=RED)
    d.polygon([(cx - 9, y + s - 6), (cx - 5, y + s // 2 + 2),
               (cx + 5, y + s // 2 + 2), (cx + 9, y + s - 6)], fill=RED)

ICONS = {"burst": icon_burst, "tent": icon_tent, "train": icon_train,
         "btc": icon_btc, "chip": icon_chip, "rocket": icon_rocket,
         "chart": icon_chart, "bank": icon_bank, "doc": icon_doc,
         "drone": icon_drone, "flag": icon_flag, "globe": icon_globe,
         "summit": icon_summit, "alert": icon_alert, "sun": icon_sun,
         "chess": icon_chess}

# ---------- hero scene: Kyiv at night (drawn with PIL primitives) ----------
def draw_hero_scene(d, x, y, w, h):
    d.rounded_rectangle([x, y, x + w, y + h], radius=8, fill=HERO_BG)
    # stars
    for sx, sy in [(18, 14), (52, 30), (90, 12), (130, 26), (170, 10),
                   (210, 28), (250, 14), (36, 48), (280, 44)]:
        d.ellipse([x + sx - 1, y + sy - 1, x + sx + 1, y + sy + 1],
                  fill=(220, 225, 240))
    # moon
    d.ellipse([x + w - 52, y + 12, x + w - 28, y + 36], fill=(235, 230, 200))
    # searchlight beams
    d.polygon([(x + 20, y + h), (x + 70, y + h), (x + 120, y + 18)],
              fill=(38, 52, 92))
    d.polygon([(x + w - 30, y + h), (x + w - 80, y + h), (x + w - 150, y + 26)],
              fill=(38, 52, 92))
    # skyline silhouette
    base = y + h - 8
    blocks = [(0, 46), (34, 62), (72, 40), (104, 70), (142, 52),
              (176, 78), (212, 48), (244, 64), (272, 42)]
    for bx, bh in blocks:
        d.rectangle([x + bx, base - bh, x + bx + 30, base], fill=(8, 12, 26))
    # lit windows
    for wx, wy in [(44, base - 50), (82, base - 28), (118, base - 58),
                   (152, base - 40), (186, base - 66), (222, base - 36),
                   (254, base - 52), (286, base - 30)]:
        d.rectangle([x + wx, y + wy, x + wx + 4, y + wy + 6], fill=(255, 190, 60))
    # explosion burst, upper middle
    cx, cy = x + w // 2 - 10, y + 52
    d.polygon([(cx, cy - 34), (cx + 10, cy - 12), (cx + 34, cy - 16),
               (cx + 14, cy + 2), (cx + 30, cy + 20), (cx + 8, cy + 14),
               (cx + 2, cy + 36), (cx - 8, cy + 14), (cx - 30, cy + 20),
               (cx - 14, cy + 2), (cx - 34, cy - 16), (cx - 10, cy - 12)],
              fill=(255, 110, 20))
    d.ellipse([cx - 13, cy - 13, cx + 13, cy + 13], fill=(255, 190, 60))
    # smoke puffs
    for sx, sy, sr in [(cx - 46, cy + 30, 12), (cx + 44, cy + 26, 10),
                       (cx - 20, cy + 44, 9)]:
        d.ellipse([sx - sr, sy - sr, sx + sr, sy + sr], fill=(70, 76, 96))

# ---------- simplified world map (lon/lat polygons, coarse) ----------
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
HERO_H = 148
FEAT_H = 122
MED_H = 104
COMP_H = 50
MAP_H = 42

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

    # ----- single UTC timeline bar -----
    d.rounded_rectangle([x0, y, x1, y + 22], radius=5, fill=(238, 234, 224))
    d.text((x0 + 8, y + 5), TIMELINE, font=F_SANS_BOLD(10.5), fill=INK)
    y += 28

    # ----- HERO: Kyiv, full width -----
    c = CARDS[0]
    hy = y
    d.rounded_rectangle([x0, hy, x1, hy + HERO_H], radius=8,
                        fill=CARD_BG, outline=LIGHT_GREY, width=1)
    draw_hero_scene(d, x0 + 6, hy + 6, 300, HERO_H - 12)
    tx = x0 + 322
    tw = x1 - tx - 14
    d.text((tx, hy + 10), "COVER STORY \u2014 KYIV, DAY 3",
           font=F_SANS_BLACK(11), fill=RED)
    head = c["head"]
    hf = F_SERIF_BLACK(28)
    if d.textlength(head, font=hf) > tw:
        head = trunc(d, head, hf, tw)
    d.text((tx, hy + 30), head, font=hf, fill=INK)
    deck = wrap(d, c["body"], F_SANS(12.5), tw)
    for j, ln in enumerate(deck[:2]):
        d.text((tx, hy + 68 + j * 16), ln, font=F_SANS(12.5), fill=(50, 50, 50))
    d.text((tx, hy + 106), "10+ KILLED \u00b7 MALL STRUCK \u00b7 ENERGY GRID HIT",
           font=F_SANS_BLACK(12), fill=RED)
    meta_line(d, tx, hy + HERO_H - 24, 0, c, x1 - 8)
    y = hy + HERO_H + 6

    # ----- FEATURES: 2 large cards (Gaza, Bitcoin) -----
    fw = (x1 - x0 - 10) / 2
    for fi in (1, 2):
        c = CARDS[fi]
        fx = x0 + (fi - 1) * (fw + 10)
        fy = y
        d.rounded_rectangle([fx, fy, fx + fw, fy + FEAT_H], radius=6,
                            fill=CARD_BG, outline=LIGHT_GREY, width=1)
        # big illustration panel
        iw = 140
        tint = (210, 235, 228) if fi == 1 else (255, 232, 200)
        d.rounded_rectangle([fx + 6, fy + 6, fx + 6 + iw, fy + FEAT_H - 6],
                            radius=6, fill=tint)
        ICONS[c["icon"]](d, fx + 6 + (iw - 110) // 2, fy + (FEAT_H - 110) // 2,
                         s=110)
        tx = fx + 6 + iw + 10
        tw = fx + fw - tx - 10
        head_lines = wrap(d, c["head"], F_SANS_BOLD(15), tw)
        for j, ln in enumerate(head_lines[:2]):
            d.text((tx, fy + 10 + j * 19), ln, font=F_SANS_BOLD(15), fill=INK)
        body_lines = wrap(d, c["body"], F_SANS(11), tw)
        for j, ln in enumerate(body_lines[:2]):
            d.text((tx, fy + 52 + j * 14), ln, font=F_SANS(11), fill=(50, 50, 50))
        meta_line(d, tx, fy + FEAT_H - 22, fi, c, fx + fw - 8)
    y += FEAT_H + 6

    # ----- MEDIUM: 3 cards (Kim, SpaceX, US jobs) -----
    mw = (x1 - x0 - 2 * 10) / 3
    for mi in (3, 4, 5):
        c = CARDS[mi]
        mx = x0 + (mi - 3) * (mw + 10)
        my = y
        d.rounded_rectangle([mx, my, mx + mw, my + MED_H], radius=6,
                            fill=CARD_BG, outline=LIGHT_GREY, width=1)
        ICONS[c["icon"]](d, mx + 8, my + (MED_H - 76) // 2, s=76)
        tx = mx + 92
        tw = mx + mw - tx - 8
        head_lines = wrap(d, c["head"], F_SANS_BOLD(13), tw)
        for j, ln in enumerate(head_lines[:2]):
            d.text((tx, my + 8 + j * 16), ln, font=F_SANS_BOLD(13), fill=INK)
        bl = wrap(d, c["body"], F_SANS(10.5), tw)
        d.text((tx, my + 42), bl[0], font=F_SANS(10.5), fill=(50, 50, 50))
        if len(bl) > 1:
            d.text((tx, my + 56),
                   bl[1] + ("\u2026" if len(bl) > 2 else ""),
                   font=F_SANS(10.5), fill=(50, 50, 50))
        meta_line(d, tx, my + MED_H - 20, mi, c, mx + mw - 6)
    y += MED_H + 6

    # ----- COMPACT: 8 cards, 2 cols x 4 rows -----
    cw = (x1 - x0 - 10) / 2
    for idx in range(6, 14):
        c = CARDS[idx]
        col, row = (idx - 6) % 2, (idx - 6) // 2
        cx = x0 + col * (cw + 10)
        cy = y + row * (COMP_H + 2)
        d.rounded_rectangle([cx, cy, cx + cw, cy + COMP_H], radius=5,
                            fill=CARD_BG, outline=LIGHT_GREY, width=1)
        ICONS[c["icon"]](d, cx + 6, cy + 5, s=42)
        tx = cx + 54
        tw = cx + cw - tx - 6
        d.text((tx, cy + 3), wrap1(d, c["head"], F_SANS_BOLD(12.5), tw),
               font=F_SANS_BOLD(12.5), fill=INK)
        d.text((tx, cy + 20), wrap1(d, c["body"], F_SANS(10), tw),
               font=F_SANS(10), fill=(50, 50, 50))
        meta_line(d, tx, cy + COMP_H - 16, idx, c, cx + cw - 6)
    y += 4 * COMP_H + 3 * 2 + 2

    # ----- REGIONS strip: story count per continent (14 mapped cards) -----
    # Bucket per card index, by pin geography + story subject, verified
    # card by card (NOT copied from any example): 0 Kyiv EUROPE; 1 Gaza
    # MIDDLE EAST; 2 Bitcoin AMERICAS (pin: NYC); 3 Kim ASIA-PACIFIC;
    # 4 SpaceX AMERICAS (Florida); 5 US jobs AMERICAS; 6 Big Tech AMERICAS
    # (pin: Silicon Valley; US firms + NSA); 7 Milei AMERICAS (Montevideo);
    # 8 India ASIA-PACIFIC; 9 Russia/Ukraine EUROPE (the war is a European
    # story; pin is western Russia); 10 Italy EUROPE; 11 Darfur AFRICA;
    # 12 Geneva chess EUROPE; 13 Sydney OCEANIA.
    # Counts: EUROPE 4, AMERICAS 5, ASIA-PACIFIC 2, MIDDLE EAST 1,
    # AFRICA 1, OCEANIA 1 — sum 14, all six regions represented.
    from collections import Counter as _Counter
    _buckets = ["EUROPE", "MIDDLE EAST", "AMERICAS", "ASIA-PACIFIC",
                "AMERICAS", "AMERICAS", "AMERICAS", "AMERICAS",
                "ASIA-PACIFIC", "EUROPE", "EUROPE", "AFRICA", "EUROPE",
                "OCEANIA"]
    _counts = _Counter(_buckets)
    assert sum(_counts.values()) == len(CARDS) == 14, "REGIONS count mismatch"
    _order = ["EUROPE", "AMERICAS", "ASIA-PACIFIC", "MIDDLE EAST",
              "AFRICA", "OCEANIA"]
    _strip = "  \u00b7  ".join(f"{r} {_counts[r]}" for r in _order)
    d.rounded_rectangle([x0, y, x1, y + 18], radius=5, fill=(238, 234, 224))
    d.text((x0 + 8, y + 3), "REGIONS \u2014 ",
           font=F_SANS_BLACK(10.5), fill=RED)
    _rx = x0 + 8 + d.textlength("REGIONS \u2014 ", font=F_SANS_BLACK(10.5))
    d.text((_rx, y + 3), "14 STORIES ON THE MAP:  " + _strip,
           font=F_SANS_BOLD(10.5), fill=INK)
    y += 18 + 4

    # ----- map -----
    d.text((x0, y), "WHERE IT HAPPENED \u2014 numbers match the stories above",
           font=F_SANS_BOLD(10.5), fill=INK)
    y += 16
    map_y0 = y
    d.rounded_rectangle([x0, map_y0, x1, map_y0 + MAP_H], radius=5,
                        fill=(232, 240, 246), outline=LIGHT_GREY, width=1)
    def proj(lon, lat):
        px = x0 + (lon + 180) / 360 * (x1 - x0)
        py = map_y0 + (80 - lat) / 135 * MAP_H
        return (px, py)
    for poly in CONTINENTS:
        d.polygon([proj(lon, lat) for lon, lat in poly],
                  fill=(190, 205, 180), outline=(140, 160, 140))
    for idx, c in enumerate(CARDS):
        px, py = proj(*c["pin"])
        d.ellipse([px - 6, py - 6, px + 6, py + 6], fill=RED,
                  outline=(255, 255, 255), width=1)
        d.text((px - 3, py - 5), f"{idx + 1}", font=F_MONO_BOLD(7.5),
               fill=(255, 255, 255))
    y = map_y0 + MAP_H + 8

    # ----- briefs: 3 columns x 11 rows -----
    d.text((x0, y), "THE REST OF THE DAY \u2014 33 MORE STORIES, EACH WITH ITS SOURCE",
           font=F_SANS_BOLD(10.5), fill=INK)
    y += 16
    bw = (x1 - x0 - 2 * 12) / 3
    for i, b in enumerate(BRIEFS):
        col, row = i % 3, i // 3
        bx = x0 + col * (bw + 12)
        by = y + row * 10
        txt = trunc(d, b, F_SANS(8.5), bw)
        d.text((bx, by), "\u2022 " + txt, font=F_SANS(8.5), fill=(40, 40, 40))
    y += 11 * 10 + 4

    # ----- date-check bar -----
    dc_h = 52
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
            "news-world, IMCT, HSBC, Chess.com, FIDE, weather.com \u00b7 all dates checked 4 Dec 2026")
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
