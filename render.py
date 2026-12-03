#!/usr/bin/env python3
"""Render the 23 Nov 2026 world-news front page (round 2b).

Theme: "Front Page" -- a desktop news homepage, printed broadsheet style.
Paper background, ink serif headlines, one red accent, a browser-chrome
strip on top so it reads as a desktop news site. Nine verified
international stories, each with its own small drawn spot illustration
and a per-story source credit. No photos, no copied art: every picture
is drawn here, in code.
"""

import hashlib
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")

SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

PAPER = (247, 244, 236)
INK = (22, 22, 22)
RED = (179, 32, 44)
NAVY = (24, 38, 58)
GREY = (107, 102, 94)
RULE = (190, 183, 170)
CARD = (255, 255, 255)
TEAL = (18, 110, 105)
GOLD = (176, 124, 24)


def font(path, size):
    return ImageFont.truetype(path, size)


def fit(draw, text, path, size, max_w, min_size=10):
    """Largest font size (<= size) at which text fits max_w."""
    s = size
    while s > min_size:
        f = font(path, s)
        if draw.textlength(text, font=f) <= max_w:
            return f
        s -= 1
    return font(path, min_size)


def wrap(draw, text, f, max_w, max_lines=2):
    """Greedy wrap into at most max_lines lines; last line gets an ellipsis."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=f) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
            if len(lines) == max_lines - 1:
                break
    if cur and len(lines) < max_lines:
        lines.append(cur)
    if len(lines) == max_lines and cur and lines[-1] != cur:
        while lines and draw.textlength(lines[-1] + "...", font=f) > max_w:
            lines[-1] = lines[-1][:-1]
        lines[-1] = lines[-1] + "..."
    return lines


def hline(d, x0, x1, y, color=INK, w=2):
    d.line([(x0, y), (x1, y)], fill=color, width=w)


# ---------------- spot illustrations (all drawn, all original) ----------------

def icon_tanker(d, x, y, s):
    d.polygon([(x, y + 30 * s), (x + 8 * s, y + 14 * s), (x + 42 * s, y + 14 * s),
               (x + 50 * s, y + 30 * s)], fill=INK)
    d.rectangle([x + 30 * s, y + 2 * s, x + 40 * s, y + 14 * s], fill=RED)
    d.rectangle([x, y + 32 * s, x + 50 * s, y + 36 * s], fill=TEAL)
    d.ellipse([x + 38 * s, y - 6 * s, x + 46 * s, y + 2 * s], fill=(150, 150, 150))


def icon_chart(d, x, y, s):
    pts = [(x + i * 10 * s, y + (30 - v) * s) for i, v in enumerate([26, 24, 25, 18, 20, 12, 6])]
    d.line(pts, fill=RED, width=max(2, int(3 * s)))
    for px, py in pts:
        d.ellipse([px - 2 * s, py - 2 * s, px + 2 * s, py + 2 * s], fill=RED)


def icon_houses(d, x, y, s):
    for i, dx in enumerate([0, 18, 36]):
        d.polygon([(x + dx, y + 16 * s), (x + dx + 8 * s, y + 6 * s),
                   (x + dx + 16 * s, y + 16 * s)], fill=INK)
        d.rectangle([x + dx + 1 * s, y + 16 * s, x + dx + 15 * s, y + 32 * s], fill=INK)
        d.rectangle([x + dx + 6 * s, y + 22 * s, x + dx + 10 * s, y + 32 * s], fill=GOLD)


def icon_globe(d, x, y, s):
    d.ellipse([x, y, x + 44 * s, y + 44 * s], outline=TEAL, width=max(2, int(3 * s)))
    d.ellipse([x + 22 * s - 6 * s, y, x + 22 * s + 6 * s, y + 44 * s], outline=TEAL, width=2)
    d.line([(x, y + 22 * s), (x + 44 * s, y + 22 * s)], fill=TEAL, width=2)
    d.arc([x + 4 * s, y + 8 * s, x + 40 * s, y + 36 * s], 200, 340, fill=TEAL, width=2)


def icon_flags(d, x, y, s):
    # three small flag cards: US stripes, RU tricolour, CN red star
    for i, kind in enumerate(["us", "ru", "cn"]):
        fx = x + i * 17 * s
        if kind == "us":
            for j in range(5):
                d.rectangle([fx, y + j * 6 * s, fx + 14 * s, y + (j + 1) * 6 * s],
                            fill=RED if j % 2 == 0 else CARD)
            d.rectangle([fx, y, fx + 6 * s, y + 12 * s], fill=NAVY)
        elif kind == "ru":
            for j, c in enumerate([CARD, (30, 80, 180), RED]):
                d.rectangle([fx, y + j * 10 * s, fx + 14 * s, y + (j + 1) * 10 * s], fill=c)
        else:
            d.rectangle([fx, y, fx + 14 * s, y + 30 * s], fill=RED)
            d.ellipse([fx + 4 * s, y + 8 * s, fx + 10 * s, y + 14 * s], fill=GOLD)


def icon_earth_crack(d, x, y, s):
    d.ellipse([x, y, x + 44 * s, y + 44 * s], outline=TEAL, width=max(2, int(3 * s)))
    d.line([(x + 12 * s, y + 6 * s), (x + 20 * s, y + 18 * s), (x + 14 * s, y + 28 * s),
            (x + 24 * s, y + 40 * s)], fill=RED, width=max(2, int(3 * s)))
    d.ellipse([x + 30 * s, y + 8 * s, x + 38 * s, y + 16 * s], fill=GOLD)


def icon_warship(d, x, y, s):
    d.polygon([(x, y + 26 * s), (x + 6 * s, y + 12 * s), (x + 44 * s, y + 12 * s),
               (x + 50 * s, y + 26 * s)], fill=NAVY)
    d.rectangle([x + 20 * s, y + 2 * s, x + 28 * s, y + 12 * s], fill=NAVY)
    d.line([(x + 24 * s, y + 2 * s), (x + 24 * s, y - 6 * s)], fill=NAVY, width=2)
    d.ellipse([x + 40 * s, y - 8 * s, x + 46 * s, y - 2 * s], fill=RED)
    d.rectangle([x, y + 28 * s, x + 50 * s, y + 32 * s], fill=TEAL)


def icon_crystal(d, x, y, s):
    d.polygon([(x + 22 * s, y), (x + 40 * s, y + 14 * s), (x + 34 * s, y + 40 * s),
               (x + 10 * s, y + 40 * s), (x + 4 * s, y + 14 * s)], fill=(38, 90, 180))
    d.line([(x + 22 * s, y), (x + 22 * s, y + 40 * s)], fill=(140, 180, 235), width=2)
    d.line([(x + 4 * s, y + 14 * s), (x + 40 * s, y + 14 * s)], fill=(140, 180, 235), width=2)


def draw_capitol(d, x, y, s):
    # US Capitol dome, ink on paper. The dome's chord sits exactly on the
    # entablature so nothing floats; a small lantern tops it.
    d.rectangle([x, y + 96 * s, x + 260 * s, y + 104 * s], fill=INK)
    for i in range(6):
        cx = x + (28 + i * 40) * s
        d.rectangle([cx, y + 52 * s, cx + 14 * s, y + 96 * s], fill=INK)
    d.rectangle([x + 14 * s, y + 44 * s, x + 246 * s, y + 52 * s], fill=INK)
    d.pieslice([x + 88 * s, y + 2 * s, x + 172 * s, y + 86 * s], 180, 360, fill=INK)
    d.rectangle([x + 124 * s, y - 8 * s, x + 136 * s, y + 4 * s], fill=INK)
    d.ellipse([x + 122 * s, y - 14 * s, x + 138 * s, y - 4 * s], fill=INK)


# ---------------- page ----------------

def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    mx = 28  # side margin

    # --- browser chrome strip (desktop news site) ---
    d.rectangle([0, 0, W, 34], fill=NAVY)
    for i, c in enumerate([(214, 72, 62), (222, 168, 46), (74, 160, 90)]):
        d.ellipse([14 + i * 22, 11, 26 + i * 22, 23], fill=c)
    d.rounded_rectangle([86, 7, 640, 27], radius=9, fill=(255, 255, 255))
    url_f = font(SANS, 13)
    d.text((100, 11), "theworldinoneday.news  —  Monday 23 November 2026",
           font=url_f, fill=NAVY)
    d.text((W - mx - 210, 10), "WORLD NEWS  •  LIVE", font=font(SANS_B, 13), fill=(255, 255, 255))

    # --- masthead ---
    title = "THE WORLD IN ONE DAY"
    tf = fit(d, title, SERIF_B, 64, W - 2 * mx)
    tw = d.textlength(title, font=tf)
    d.text(((W - tw) / 2, 44), title, font=tf, fill=INK)
    hline(d, mx, W - mx, 118, INK, 3)
    hline(d, mx, W - mx, 122, INK, 1)
    dateline = "MONDAY, 23 NOVEMBER 2026  —  NINE STORIES FROM A WORLD IN MOTION"
    df = fit(d, dateline, SANS_B, 17, W - 2 * mx)
    dw = d.textlength(dateline, font=df)
    d.text(((W - dw) / 2, 130), dateline, font=df, fill=RED)

    # --- nav row ---
    nav = "WORLD    •    POLITICS    •    MARKETS    •    CLIMATE    •    DIPLOMACY    •    ENERGY"
    nf = fit(d, nav, SANS_B, 15, W - 2 * mx)
    nw = d.textlength(nav, font=nf)
    d.text(((W - nw) / 2, 156), nav, font=nf, fill=GREY)
    hline(d, mx, W - mx, 178, RULE, 1)

    # --- lead story: Democrats take the House ---
    lx, ly, lw = mx, 190, 640
    d.text((lx, ly), "LEAD  —  WASHINGTON", font=font(SANS_B, 15), fill=RED)
    head = "DEMOCRATS TAKE THE HOUSE"
    hf = fit(d, head, SERIF_B, 48, lw)
    d.text((lx, ly + 26), head, font=hf, fill=INK)
    d.text((lx, ly + 86), "258 seats — largest majority since 1992",
           font=font(SERIF, 22), fill=INK)
    sub = ("Hubbard beats Foxx in N. Carolina  •  Senate also Democratic  •  "
           "Jeffries set to be first Black Speaker")
    sf = font(SANS, 16)
    for i, line in enumerate(wrap(d, sub, sf, lw, 3)):
        d.text((lx, ly + 122 + i * 21), line, font=sf, fill=GREY)
    d.text((lx, ly + 192), "Source: AP", font=font(SANS, 13), fill=GREY)

    # lead art: Capitol + big 258
    ax = 700
    draw_capitol(d, ax, 215, 0.85)
    num = "258"
    nfont = font(SERIF_B, 76)
    d.text((ax + 8, 308), num, font=nfont, fill=RED)
    d.text((ax + 8, 384), "SEATS", font=font(SANS_B, 15), fill=INK)
    hline(d, mx, W - mx, 402, INK, 2)

    # --- feed: 8 more stories, 2 columns x 4 rows ---
    stories = [
        ("ENERGY — HORMUZ", "TWO TANKERS STRUCK IN HORMUZ",
         "Hit off Oman, 11 nm and 17 nm out — no casualties",
         "Source: UKMTO", icon_tanker),
        ("MARKETS — SEOUL", "KOSPI SLIDES ON AI FEARS",
         "Opens −2.77% — Seoul readies a ₩10tn fund, first in 18 years",
         "Source: Seoul Economic Daily", icon_chart),
        ("AFRICA — SOUTH SUDAN", "24 CIVILIANS KILLED IN S. SUDAN",
         "SPLA-IO attack on Bol Bol Boma — incl. 7 children",
         "Source: AFP", icon_houses),
        ("DIPLOMACY — NEW YORK", "UN CHIEF RACE DEADLOCKED",
         "UK, France, China veto Nusseibeh — 100+ days, longest ever",
         "Source: The Guardian", icon_globe),
        ("SUMMIT — SHENZHEN", "TRUMP'S 'MY FRIEND' PHOTOS",
         "Peace declaration after 90-min trilateral — no arms timetable",
         "Source: Truth Social", icon_flags),
        ("CLIMATE — ANTALYA", "COP31 COLLAPSES WITHOUT A DEAL",
         "Longest climate summit ever ends — no fossil-fuel text",
         "Source: Reuters", icon_earth_crack),
        ("WAR AT SEA — LIBYA", "UKRAINE SINKS RUSSIAN WARSHIP",
         "7 naval drones sink corvette Merkury off Benghazi",
         "Source: Reuters", icon_warship),
        ("AFRICA — KINSHASA", "CONGO HALTS COBALT EXPORTS",
         "World's top producer suspends sales from 30 Nov on glut",
         "Source: Reuters", icon_crystal),
    ]
    col_w = (W - 2 * mx - 16) // 2
    row_h = 141
    top = 416
    for i, (tag, head, sub, src, icon) in enumerate(stories):
        col, row = i % 2, i // 2
        x = mx + col * (col_w + 16)
        y = top + row * row_h
        if col == 1:
            d.line([(x - 8, y + 4), (x - 8, y + row_h - 16)], fill=RULE, width=1)
        d.text((x, y), tag, font=font(SANS_B, 13), fill=RED)
        icon(d, x + col_w - 52, y - 2, 1.0)
        hf = fit(d, head, SERIF_B, 26, col_w - 60)
        d.text((x, y + 22), head, font=hf, fill=INK)
        sf = font(SANS, 16)
        for j, line in enumerate(wrap(d, sub, sf, col_w - 8, 2)):
            d.text((x, y + 56 + j * 20), line, font=sf, fill=(60, 58, 52))
        d.text((x, y + 104), src, font=font(SANS, 12), fill=GREY)
        if row < 3:
            hline(d, x, x + col_w, y + row_h - 12, RULE, 1)

    # --- footer ---
    hline(d, mx, W - mx, 980, INK, 2)
    foot = ("THE WORLD IN ONE DAY  •  MONDAY 23 NOVEMBER 2026  •  9 STORIES  •  "
            "SOURCES: AP • UKMTO • AFP • SEOUL ECONOMIC DAILY • THE GUARDIAN • "
            "TRUTH SOCIAL • REUTERS")
    ff = fit(d, foot, SANS, 12, W - 2 * mx)
    fw = d.textlength(foot, font=ff)
    d.text(((W - fw) / 2, 992), foot, font=ff, fill=GREY)

    img.save(OUT, "PNG")
    data = open(OUT, "rb").read()
    print("saved", OUT, len(data), "bytes")
    print("sha256", hashlib.sha256(data).hexdigest())
    print("size", img.size)


if __name__ == "__main__":
    build()
