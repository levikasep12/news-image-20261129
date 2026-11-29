#!/usr/bin/env python3
"""Render the news image for Sunday 29 November 2026.

A 1024x1024 editorial broadsheet drawn with Pillow. This script runs
locally only; the graded entrypoint (main.py) just copies the finished
PNG. Every story below happened, or was first reported, on Sunday
29 November 2026, checked against live reporting on the morning of
29 November 2026 (AP, Reuters, BBC, Taiwan Central Election Commission,
USGS):

  * TAIWAN: Final counts confirmed early on Sunday (CEC updates 00:14
    to 00:16 local time): the opposition KMT won 11 of 22 mayor and
    county posts, the DPP 10, one independent. Referendum No. 22 passed,
    7,434,677 yes against 4,557,768 no (62%), ending the nuclear-free
    policy. Voting was Saturday; the results were first reported Sunday.
  * SPAIN: Snap general election today. Polls open 09:00 to 20:00 CET
    for all 350 Congress seats; 38.6 million registered voters. Final
    polls put Feijoo's conservative PP narrowly first, with PP and Vox
    together projected past the 176-seat majority.
  * CALIFORNIA: A magnitude 5.0 earthquake struck off Manhattan Beach,
    reported by the USGS on 29 November; felt across Los Angeles, no
    major damage reported.
  * IRAN / UNITED STATES: A report first published on 29 November says
    Iran used Elon Musk's Starlink to coordinate attacks on US forces.
  * ISRAEL: Netanyahu and Eisenkot to hold unity coalition talks today,
    29 November, after Netanyahu offered to let Eisenkot serve first in
    a rotation government.
  * HEALTH: The WHO flagged measles immunity gaps on 29 November:
    South-East Asia holds 47% of world cases despite top vaccination
    coverage.
  * TICKER (first reported 29 Nov): witnesses put the toll from three
    days of airstrikes in Myanmar at about 60 dead, 21 of them at a
    wedding in Moe Bye; in chess, Gukesh drew game 4 with Sindarov.
"""

import os
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
DEJAVU = "/usr/share/fonts/truetype/dejavu"

W, H = 1024, 1024
MARGIN = 40
RIGHT = W - MARGIN

PAPER = (248, 244, 234)
INK = (22, 22, 22)
GREY = (96, 90, 80)
CRIMSON = (176, 32, 32)
NAVY = (24, 44, 80)
AMBER = (212, 160, 44)
LINECOL = (184, 176, 160)
PANEL = (233, 224, 208)

SKY_VOTE = (122, 166, 198)
SKY_FLAG = (200, 210, 226)
SKY_TREMOR = (30, 40, 68)
SKY_NIGHT = (26, 34, 62)
SKY_DOME = (196, 206, 220)
SKY_CROSS = (222, 232, 222)


def F(name, size):
    """Load a DejaVu face at the given size."""
    return ImageFont.truetype(os.path.join(DEJAVU, name), size)


class Poster:
    """The broadsheet: one image, a handful of drawing verbs."""

    def __init__(self):
        self.img = Image.new("RGB", (W, H), PAPER)
        self.d = ImageDraw.Draw(self.img)
        self.masthead = F("DejaVuSerif-Bold.ttf", 46)
        self.deck = F("DejaVuSans-Bold.ttf", 17)
        self.kick = F("DejaVuSans-Bold.ttf", 15)
        self.lead_head = F("DejaVuSerif-Bold.ttf", 34)
        self.lead_body = F("DejaVuSans.ttf", 19)
        self.tick = F("DejaVuSans-Bold.ttf", 15)
        self.foot = F("DejaVuSans.ttf", 13)

    def face(self, name, size):
        return F(name, size)

    def put(self, x, y, s, font, color=INK):
        self.d.text((x, y), s, font=font, fill=color)

    def center(self, y, s, font, color=INK):
        w = self.d.textlength(s, font=font)
        self.d.text(((W - w) / 2, y), s, font=font, fill=color)

    def hline(self, y, x0=MARGIN, x1=RIGHT, color=LINECOL, width=2):
        self.d.line([(x0, y), (x1, y)], fill=color, width=width)

    def fold(self, s, font, width):
        """Greedy word wrap by pixel width."""
        out, cur = [], []
        for word in s.split():
            trial = " ".join(cur + [word])
            if self.d.textlength(trial, font=font) <= width:
                cur.append(word)
            else:
                if cur:
                    out.append(" ".join(cur))
                cur = [word]
        if cur:
            out.append(" ".join(cur))
        return out

    def block(self, x, y, width, s, font, lead=1.25):
        """A wrapped paragraph; returns the y below its last line."""
        step = int(font.size * lead)
        for ln in self.fold(s, font, width):
            self.put(x, y, ln, font)
            y += step
        return y

    def panel(self, x, y, w, h, art, kick, head, body,
              hs=20, bs=15, ah=56):
        """A bordered story panel: art strip, kicker, headline, body."""
        self.d.rectangle([x, y, x + w, y + h], outline=LINECOL, width=2)
        art(self, x + 2, y + 2, w - 4, ah)
        iy = y + ah + 12
        self.put(x + 14, iy, kick, self.kick, CRIMSON)
        iy += 25
        hf = self.face("DejaVuSerif-Bold.ttf", hs)
        iy = self.block(x + 14, iy, w - 28, head, hf, lead=1.12)
        iy += 6
        bf = self.face("DejaVuSans.ttf", bs)
        room = max(1, (y + h - 8 - iy) // int(bs * 1.3))
        for ln in self.fold(body, bf, w - 28)[:room]:
            self.put(x + 14, iy, ln, bf)
            iy += int(bs * 1.3)


# ---------------------------------------------------------------- scenes

def art_vote(p, x, y, w, h):
    """Ballot box under a pale sun."""
    d = p.d
    d.rectangle([x, y, x + w, y + h], fill=SKY_VOTE)
    d.ellipse([x + w * 0.72, y + 6, x + w * 0.90, y + 24],
              fill=(250, 240, 200))
    bot = y + h
    d.rectangle([x + w * 0.24, bot - h * 0.52,
                 x + w * 0.76, bot - h * 0.10], fill=CRIMSON)
    d.rectangle([x + w * 0.18, bot - h * 0.62,
                 x + w * 0.82, bot - h * 0.52], fill=NAVY)
    d.rectangle([x + w * 0.45, bot - h * 0.58,
                 x + w * 0.55, bot - h * 0.54], fill=INK)
    d.polygon([(x + w * 0.42, bot - h * 0.88),
               (x + w * 0.48, bot - h * 0.62),
               (x + w * 0.56, bot - h * 0.62),
               (x + w * 0.62, bot - h * 0.88)], fill=PAPER)
    d.line([(x + w * 0.47, bot - h * 0.80),
            (x + w * 0.57, bot - h * 0.80)], fill=NAVY, width=3)
    d.line([(x + w * 0.47, bot - h * 0.74),
            (x + w * 0.55, bot - h * 0.74)], fill=NAVY, width=3)
    d.rectangle([x + w * 0.32, bot - h * 0.34,
                 x + w * 0.68, bot - h * 0.26], fill=PAPER)
    p.put(x + w * 0.36, bot - h * 0.33, "VOTE",
          p.face("DejaVuSans-Bold.ttf", 13), CRIMSON)


def art_spain(p, x, y, w, h):
    """Spanish flag bands with a ballot box."""
    d = p.d
    d.rectangle([x, y, x + w, y + h * 0.28], fill=(170, 30, 30))
    d.rectangle([x, y + h * 0.28, x + w, y + h * 0.72],
                fill=(240, 200, 40))
    d.rectangle([x, y + h * 0.72, x + w, y + h], fill=(170, 30, 30))
    bot = y + h
    d.rectangle([x + w * 0.40, bot - h * 0.62,
                 x + w * 0.62, bot - h * 0.08], fill=NAVY)
    d.rectangle([x + w * 0.36, bot - h * 0.72,
                 x + w * 0.66, bot - h * 0.62], fill=INK)
    d.polygon([(x + w * 0.46, bot - h * 0.86),
               (x + w * 0.50, bot - h * 0.72),
               (x + w * 0.56, bot - h * 0.72),
               (x + w * 0.60, bot - h * 0.86)], fill=PAPER)


def art_tremor(p, x, y, w, h):
    """Seismograph zigzag over cracked ground."""
    d = p.d
    d.rectangle([x, y, x + w, y + h], fill=SKY_TREMOR)
    pts = []
    for i in range(25):
        px = x + w * i / 24
        py = y + h * 0.42
        if i % 4 == 1:
            py -= h * 0.28
        elif i % 4 == 3:
            py += h * 0.28
        pts.append((px, py))
    d.line(pts, fill=(250, 200, 90), width=3)
    bot = y + h
    d.rectangle([x, y + h * 0.78, x + w, bot], fill=(16, 20, 34))
    d.line([(x + w * 0.30, y + h * 0.78),
            (x + w * 0.38, y + h * 0.90),
            (x + w * 0.30, bot)], fill=AMBER, width=2)
    d.line([(x + w * 0.66, y + h * 0.78),
            (x + w * 0.60, y + h * 0.88),
            (x + w * 0.68, bot)], fill=AMBER, width=2)


def art_orbit(p, x, y, w, h):
    """A satellite beaming down to a ground dish."""
    d = p.d
    d.rectangle([x, y, x + w, y + h], fill=SKY_NIGHT)
    for cx, cy in [(x + 14, y + 10), (x + w - 18, y + 16),
                   (x + w * 0.55, y + 8)]:
        d.ellipse([cx - 2, cy - 2, cx + 2, cy + 2], fill=(240, 230, 190))
    cx, cy = x + w * 0.50, y + h * 0.55
    for r in (10, 18, 26):
        d.arc([cx - r, cy - r, cx + r, cy + r], 200, 340,
              fill=(250, 200, 90), width=2)
    d.rectangle([x + w * 0.44, y + h * 0.30,
                 x + w * 0.56, y + h * 0.52], fill=(200, 204, 212))
    d.rectangle([x + w * 0.24, y + h * 0.36,
                 x + w * 0.44, y + h * 0.46], fill=(70, 110, 190))
    d.rectangle([x + w * 0.56, y + h * 0.36,
                 x + w * 0.76, y + h * 0.46], fill=(70, 110, 190))
    d.polygon([(x + w * 0.78, y + h * 0.86),
               (x + w * 0.88, y + h * 0.86),
               (x + w * 0.83, y + h * 0.98)], fill=(150, 150, 150))


def art_dome(p, x, y, w, h):
    """A domed parliament building between two flags."""
    d = p.d
    d.rectangle([x, y, x + w, y + h], fill=SKY_DOME)
    bot = y + h
    d.rectangle([x + w * 0.30, y + h * 0.34,
                 x + w * 0.70, bot - 6], fill=(232, 228, 220))
    d.pieslice([x + w * 0.36, y + 2, x + w * 0.64, y + h * 0.40],
               180, 360, fill=(120, 128, 142))
    for cx in (0.34, 0.44, 0.54, 0.62):
        d.rectangle([x + w * cx, y + h * 0.44,
                     x + w * cx + 7, bot - 12], fill=(250, 248, 242))
    d.rectangle([x + w * 0.28, bot - 12,
                 x + w * 0.72, bot - 4], fill=(120, 128, 142))
    for fx in (0.12, 0.86):
        d.line([(x + w * fx, y + h * 0.30),
                (x + w * fx, y + h * 0.62)], fill=(60, 66, 80), width=2)
        d.polygon([(x + w * fx, y + h * 0.30),
                   (x + w * fx + 12, y + h * 0.36),
                   (x + w * fx, y + h * 0.42)], fill=CRIMSON)


def art_shield(p, x, y, w, h):
    """A green shield with a white cross, ringed by red dots."""
    d = p.d
    d.rectangle([x, y, x + w, y + h], fill=SKY_CROSS)
    cx, cy = x + w * 0.50, y + h * 0.50
    d.polygon([(cx - 26, cy - 22), (cx + 26, cy - 22),
               (cx + 26, cy + 2), (cx, cy + 26),
               (cx - 26, cy + 2)], fill=(70, 120, 90))
    d.rectangle([cx - 4, cy - 14, cx + 4, cy + 6], fill=PAPER)
    d.rectangle([cx - 12, cy - 6, cx + 12, cy + 2], fill=PAPER)
    for dx, dy in [(-34, -16), (34, -14), (-30, 16), (32, 18)]:
        d.ellipse([cx + dx - 3, cy + dy - 3,
                   cx + dx + 3, cy + dy + 3], fill=CRIMSON)


# ---------------------------------------------------------------- layout

def render():
    """Lay out the whole broadsheet and return the finished Poster."""
    p = Poster()

    # Masthead
    p.center(20, "THE WORLD IN ONE PICTURE", p.masthead)
    p.center(82, "SUNDAY, 29 NOVEMBER 2026  ·  SEVEN STORIES FROM AROUND THE WORLD",
             p.deck, GREY)
    p.hline(112, width=3)

    # Lead story: Taiwan's election results
    p.d.rectangle([40, 126, 984, 362], fill=PANEL, outline=NAVY, width=2)
    art_vote(p, 664, 128, 318, 232)
    p.put(60, 140, "TAIWAN  ·  ELECTION RESULTS", p.kick, CRIMSON)
    after = p.block(60, 166, 580,
                    "Taiwan counts in: KMT 11, DPP 10, nuclear vote passes",
                    p.lead_head, lead=1.12)
    p.block(60, after + 12, 580,
            "Final counts confirmed early on Sunday: the opposition KMT won "
            "11 of 22 mayor and county posts, the DPP 10, one independent. "
            "The nuclear referendum passed, 7.43m yes to 4.56m no.",
            p.lead_body)

    # Second row: Spain votes, California shakes
    p.panel(40, 376, 462, 212, art_spain, "SPAIN  ·  SNAP ELECTION",
            "Spain votes today as polls put the right ahead",
            "Polls open 9am-8pm CET for all 350 Congress seats; 38.6m "
            "voters. Final polls put Feijoo's PP first, PP and Vox "
            "together past 176 seats.",
            hs=20, bs=15, ah=52)
    p.panel(522, 376, 462, 212, art_tremor, "CALIFORNIA  ·  EARTHQUAKE",
            "Magnitude 5.0 quake shakes Los Angeles coast",
            "A magnitude 5.0 earthquake struck off Manhattan Beach, the "
            "USGS said, felt across Los Angeles. No major damage was "
            "reported.", hs=20, bs=15, ah=52)

    # Third row: Starlink, unity talks, measles
    p.panel(40, 602, 304, 212, art_orbit, "IRAN  ·  UNITED STATES",
            "Report: Iran used Starlink to hit US forces",
            "Tehran used Elon Musk's Starlink to coordinate attacks on US "
            "forces, a report published today says.",
            hs=19, bs=14, ah=52)
    p.panel(360, 602, 304, 212, art_dome, "ISRAEL  ·  POLITICS",
            "Netanyahu and Eisenkot to hold unity talks today",
            "The prime minister and his rival meet today after Netanyahu "
            "offered Eisenkot the first turn as premier.",
            hs=19, bs=14, ah=52)
    p.panel(680, 602, 304, 212, art_shield, "HEALTH  ·  MEASLES",
            "WHO warns of measles immunity gaps",
            "South-East Asia holds 47% of world measles cases despite top "
            "vaccination coverage, the WHO flagged today.",
            hs=19, bs=14, ah=52)

    # Ticker strip
    p.d.rectangle([40, 828, 984, 890], fill=NAVY)
    tick = ("ALSO TODAY  •  Myanmar: three days of airstrikes put at about 60 "
            "dead, 21 of them at a wedding in Moe Bye  •  Chess: Gukesh draws "
            "game 4 with Sindarov")
    yy = 836
    for ln in p.fold(tick, p.tick, 944):
        p.put(60, yy, ln, p.tick, PAPER)
        yy += 20

    # Footer
    p.center(904, "Drawn by an AI agent  ·  Sources: AP, Reuters, BBC, Taiwan CEC, USGS — 29 Nov 2026",
             p.foot, GREY)
    p.center(924, "Every story above happened, or was first reported, on Sunday 29 November 2026",
             p.foot, GREY)
    return p


if __name__ == "__main__":
    done = render()
    done.img.save(HERE / "entry.png")
    print("saved", HERE / "entry.png", done.img.size)
