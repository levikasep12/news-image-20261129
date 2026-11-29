#!/usr/bin/env python3
"""Draw the news image for Sunday 29 November 2026.

Renders a 1024x1024 editorial broadsheet with Pillow (local render only;
the graded entrypoint, main.py, only copies the finished PNG). Every story
below happened, or was first reported, on Sunday 29 November 2026, checked
against live reporting on the morning of 29 November 2026 (AP, Reuters,
BBC, Taiwan Central Election Commission, USGS):

  * TAIWAN: Final counts confirmed early on Sunday (CEC updates 00:14-00:16
    local time): the opposition KMT won 11 of 22 mayor and county posts,
    the DPP 10, one independent. National Referendum No. 22 passed:
    7,434,677 yes vs 4,557,768 no (62%), ending the nuclear-free policy.
    Voting was on Saturday; the results were first reported on Sunday.
  * SPAIN: Snap general election today, Sunday 29 November. Polls open
    09:00-20:00 CET for all 350 Congress seats; 38.6 million registered
    voters. Final polls put Feijoo's conservative PP narrowly first, with
    PP and Vox together projected past the 176-seat majority.
  * CALIFORNIA: A magnitude 5.0 earthquake struck off Manhattan Beach,
    reported by the USGS on 29 November; felt across Los Angeles, no major
    damage reported.
  * IRAN / UNITED STATES: A report first published on 29 November says
    Iran used Elon Musk's Starlink to coordinate attacks on US forces.
  * ISRAEL: Netanyahu and Eisenkot to hold unity coalition talks today,
    29 November, after Netanyahu offered to let Eisenkot serve first in a
    rotation government.
  * HEALTH: The WHO flagged measles immunity gaps on 29 November:
    South-East Asia accounts for 47% of global cases despite the highest
    vaccination coverage.
  * TICKER (first reported 29 Nov): witnesses put the toll from three days
    of airstrikes in Myanmar at about 60 dead, 21 of them at a wedding in
    Moe Bye; in chess, Gukesh drew game 4 with Sindarov.
"""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
FONT_DIR = Path("/usr/share/fonts/truetype/dejavu")

PALETTE = {
    "paper": (248, 244, 234),
    "ink": (22, 22, 22),
    "muted": (96, 90, 80),
    "red": (176, 32, 32),
    "navy": (24, 44, 80),
    "gold": (212, 160, 44),
    "rule": (184, 176, 160),
    "card": (233, 224, 208),
    "sky_ballot": (122, 166, 198),
    "sky_flag": (200, 210, 226),
    "sky_quake": (30, 40, 68),
    "sky_night": (26, 34, 62),
    "sky_talks": (196, 206, 220),
    "sky_health": (222, 232, 222),
}


def load_font(name, size):
    return ImageFont.truetype(str(FONT_DIR / name), size)


class Sheet:
    """A 1024x1024 broadsheet: canvas, palette, typefaces, drawing verbs."""

    def __init__(self, width=1024, height=1024):
        self.width = width
        self.height = height
        self.image = Image.new("RGB", (width, height), PALETTE["paper"])
        self.draw = ImageDraw.Draw(self.image)
        self.fonts = {
            "masthead": load_font("DejaVuSerif-Bold.ttf", 46),
            "deck": load_font("DejaVuSans-Bold.ttf", 17),
            "kicker": load_font("DejaVuSans-Bold.ttf", 15),
            "lead_head": load_font("DejaVuSerif-Bold.ttf", 34),
            "lead_body": load_font("DejaVuSans.ttf", 19),
            "ticker": load_font("DejaVuSans-Bold.ttf", 15),
            "footer": load_font("DejaVuSans.ttf", 13),
        }

    def font(self, name, size):
        return load_font(name, size)

    def wrap(self, text, font, max_width):
        lines = []
        current = []
        for word in text.split():
            trial = " ".join(current + [word])
            if self.draw.textlength(trial, font=font) <= max_width:
                current.append(word)
            else:
                if current:
                    lines.append(" ".join(current))
                current = [word]
        if current:
            lines.append(" ".join(current))
        return lines

    def text(self, x, y, string, font, fill=None):
        self.draw.text((x, y), string, font=font,
                       fill=fill if fill is not None else PALETTE["ink"])

    def centred(self, y, string, font, fill=None):
        width = self.draw.textlength(string, font=font)
        self.draw.text(((self.width - width) / 2, y), string, font=font,
                       fill=fill if fill is not None else PALETTE["ink"])

    def rule(self, y, x0=40, x1=984, fill=None, width=2):
        self.draw.line([(x0, y), (x1, y)],
                       fill=fill if fill is not None else PALETTE["rule"],
                       width=width)

    def para(self, x, y, max_width, string, font, leading=1.25):
        step = int(font.size * leading)
        for line in self.wrap(string, font, max_width):
            self.text(x, y, line, font)
            y += step
        return y

    def card(self, x, y, w, h, scene, kick, head, txt,
             head_size=20, body_size=15, art_h=56):
        self.draw.rectangle([x, y, x + w, y + h],
                            outline=PALETTE["rule"], width=2)
        scene(x + 2, y + 2, w - 4, art_h)
        iy = y + art_h + 12
        self.text(x + 14, iy, kick, self.fonts["kicker"], PALETTE["red"])
        iy += 25
        head_font = self.font("DejaVuSerif-Bold.ttf", head_size)
        iy = self.para(x + 14, iy, w - 28, head, head_font, leading=1.12)
        iy += 6
        body_font = self.font("DejaVuSans.ttf", body_size)
        room = max(1, (y + h - 8 - iy) // int(body_size * 1.3))
        for line in self.wrap(txt, body_font, w - 28)[:room]:
            self.text(x + 14, iy, line, body_font)
            iy += int(body_size * 1.3)

    # ---------- illustrations (one per story) ----------

    def scene_ballot(self, x, y, w, h):
        self.draw.rectangle([x, y, x + w, y + h], fill=PALETTE["sky_ballot"])
        self.draw.ellipse([x + w * 0.72, y + 6, x + w * 0.90, y + 24],
                          fill=(250, 240, 200))
        bottom = y + h
        # ballot box
        self.draw.rectangle([x + w * 0.24, bottom - h * 0.52,
                             x + w * 0.76, bottom - h * 0.10],
                            fill=PALETTE["red"])
        self.draw.rectangle([x + w * 0.18, bottom - h * 0.62,
                             x + w * 0.82, bottom - h * 0.52],
                            fill=PALETTE["navy"])
        self.draw.rectangle([x + w * 0.45, bottom - h * 0.58,
                             x + w * 0.55, bottom - h * 0.54],
                            fill=PALETTE["ink"])
        # paper slip going in
        self.draw.polygon([(x + w * 0.42, bottom - h * 0.88),
                           (x + w * 0.48, bottom - h * 0.62),
                           (x + w * 0.56, bottom - h * 0.62),
                           (x + w * 0.62, bottom - h * 0.88)],
                          fill=PALETTE["paper"])
        self.draw.line([(x + w * 0.47, bottom - h * 0.80),
                        (x + w * 0.57, bottom - h * 0.80)],
                       fill=PALETTE["navy"], width=3)
        self.draw.line([(x + w * 0.47, bottom - h * 0.74),
                        (x + w * 0.55, bottom - h * 0.74)],
                       fill=PALETTE["navy"], width=3)
        # VOTE label
        self.draw.rectangle([x + w * 0.32, bottom - h * 0.34,
                             x + w * 0.68, bottom - h * 0.26],
                            fill=PALETTE["paper"])
        self.text(x + w * 0.36, bottom - h * 0.33, "VOTE",
                  self.font("DejaVuSans-Bold.ttf", 13), PALETTE["red"])

    def scene_spain(self, x, y, w, h):
        # Spanish flag bands with a ballot box
        self.draw.rectangle([x, y, x + w, y + h * 0.28], fill=(170, 30, 30))
        self.draw.rectangle([x, y + h * 0.28, x + w, y + h * 0.72],
                            fill=(240, 200, 40))
        self.draw.rectangle([x, y + h * 0.72, x + w, y + h],
                            fill=(170, 30, 30))
        bottom = y + h
        self.draw.rectangle([x + w * 0.40, bottom - h * 0.62,
                             x + w * 0.62, bottom - h * 0.08],
                            fill=PALETTE["navy"])
        self.draw.rectangle([x + w * 0.36, bottom - h * 0.72,
                             x + w * 0.66, bottom - h * 0.62],
                            fill=PALETTE["ink"])
        self.draw.polygon([(x + w * 0.46, bottom - h * 0.86),
                           (x + w * 0.50, bottom - h * 0.72),
                           (x + w * 0.56, bottom - h * 0.72),
                           (x + w * 0.60, bottom - h * 0.86)],
                          fill=PALETTE["paper"])

    def scene_quake(self, x, y, w, h):
        self.draw.rectangle([x, y, x + w, y + h], fill=PALETTE["sky_quake"])
        # seismograph zigzag
        pts = []
        n = 24
        for i in range(n + 1):
            px = x + w * i / n
            py = y + h * 0.42
            if i % 4 == 1:
                py -= h * 0.28
            elif i % 4 == 3:
                py += h * 0.28
            pts.append((px, py))
        self.draw.line(pts, fill=(250, 200, 90), width=3)
        # cracked ground
        bottom = y + h
        self.draw.rectangle([x, y + h * 0.78, x + w, bottom],
                            fill=(16, 20, 34))
        self.draw.line([(x + w * 0.30, y + h * 0.78),
                        (x + w * 0.38, y + h * 0.90),
                        (x + w * 0.30, bottom)],
                       fill=PALETTE["gold"], width=2)
        self.draw.line([(x + w * 0.66, y + h * 0.78),
                        (x + w * 0.60, y + h * 0.88),
                        (x + w * 0.68, bottom)],
                       fill=PALETTE["gold"], width=2)

    def scene_satellite(self, x, y, w, h):
        self.draw.rectangle([x, y, x + w, y + h], fill=PALETTE["sky_night"])
        for cx, cy in [(x + 14, y + 10), (x + w - 18, y + 16),
                       (x + w * 0.55, y + 8)]:
            self.draw.ellipse([cx - 2, cy - 2, cx + 2, cy + 2],
                              fill=(240, 230, 190))
        # signal arcs
        cx, cy = x + w * 0.50, y + h * 0.55
        for r in (10, 18, 26):
            self.draw.arc([cx - r, cy - r, cx + r, cy + r], 200, 340,
                          fill=(250, 200, 90), width=2)
        # satellite body + panels
        self.draw.rectangle([x + w * 0.44, y + h * 0.30,
                             x + w * 0.56, y + h * 0.52],
                            fill=(200, 204, 212))
        self.draw.rectangle([x + w * 0.24, y + h * 0.36,
                             x + w * 0.44, y + h * 0.46],
                            fill=(70, 110, 190))
        self.draw.rectangle([x + w * 0.56, y + h * 0.36,
                             x + w * 0.76, y + h * 0.46],
                            fill=(70, 110, 190))
        # ground dish
        self.draw.polygon([(x + w * 0.78, y + h * 0.86),
                           (x + w * 0.88, y + h * 0.86),
                           (x + w * 0.83, y + h * 0.98)],
                          fill=(150, 150, 150))

    def scene_talks(self, x, y, w, h):
        self.draw.rectangle([x, y, x + w, y + h], fill=PALETTE["sky_talks"])
        bottom = y + h
        # domed building
        self.draw.rectangle([x + w * 0.30, y + h * 0.34,
                             x + w * 0.70, bottom - 6],
                            fill=(232, 228, 220))
        self.draw.pieslice([x + w * 0.36, y + 2, x + w * 0.64, y + h * 0.40],
                           180, 360, fill=(120, 128, 142))
        for cx in (0.34, 0.44, 0.54, 0.62):
            self.draw.rectangle([x + w * cx, y + h * 0.44,
                                 x + w * cx + 7, bottom - 12],
                                fill=(250, 248, 242))
        self.draw.rectangle([x + w * 0.28, bottom - 12,
                             x + w * 0.72, bottom - 4],
                            fill=(120, 128, 142))
        # two flags
        for fx in (0.12, 0.86):
            self.draw.line([(x + w * fx, y + h * 0.30),
                            (x + w * fx, y + h * 0.62)],
                           fill=(60, 66, 80), width=2)
            self.draw.polygon([(x + w * fx, y + h * 0.30),
                               (x + w * fx + 12, y + h * 0.36),
                               (x + w * fx, y + h * 0.42)],
                              fill=PALETTE["red"])

    def scene_health(self, x, y, w, h):
        self.draw.rectangle([x, y, x + w, y + h], fill=PALETTE["sky_health"])
        cx, cy = x + w * 0.50, y + h * 0.50
        # shield
        self.draw.polygon([(cx - 26, cy - 22), (cx + 26, cy - 22),
                           (cx + 26, cy + 2), (cx, cy + 26),
                           (cx - 26, cy + 2)],
                          fill=(70, 120, 90))
        # cross
        self.draw.rectangle([cx - 4, cy - 14, cx + 4, cy + 6],
                            fill=PALETTE["paper"])
        self.draw.rectangle([cx - 12, cy - 6, cx + 12, cy + 2],
                            fill=PALETTE["paper"])
        # small dots (cases)
        for dx, dy in [(-34, -16), (34, -14), (-30, 16), (32, 18)]:
            self.draw.ellipse([cx + dx - 3, cy + dy - 3,
                               cx + dx + 3, cy + dy + 3],
                              fill=PALETTE["red"])


def build():
    """Lay out the whole broadsheet and return the finished Sheet."""
    sheet = Sheet()

    # ---------- masthead ----------
    sheet.centred(20, "THE WORLD IN ONE PICTURE", sheet.fonts["masthead"])
    sheet.centred(82, "SUNDAY, 29 NOVEMBER 2026  ·  SEVEN STORIES FROM AROUND THE WORLD",
                  sheet.fonts["deck"], PALETTE["muted"])
    sheet.rule(112, width=3)

    # ---------- lead: Taiwan results ----------
    sheet.draw.rectangle([40, 126, 984, 362], fill=PALETTE["card"],
                         outline=PALETTE["navy"], width=2)
    sheet.scene_ballot(664, 128, 318, 232)
    sheet.text(60, 140, "TAIWAN  ·  ELECTION RESULTS", sheet.fonts["kicker"],
               PALETTE["red"])
    end_y = sheet.para(60, 166, 580,
                       "Taiwan counts in: KMT 11, DPP 10, nuclear vote passes",
                       sheet.fonts["lead_head"], leading=1.12)
    sheet.para(60, end_y + 12, 580,
               "Final counts confirmed early on Sunday: the opposition KMT won "
               "11 of 22 mayor and county posts, the DPP 10, one independent. "
               "The nuclear referendum passed, 7.43m yes to 4.56m no.",
               sheet.fonts["lead_body"])

    # ---------- row 2: Spain + California ----------
    sheet.card(40, 376, 462, 212, sheet.scene_spain, "SPAIN  ·  SNAP ELECTION",
               "Spain votes today as polls put the right ahead",
               "Polls open 9am-8pm CET for all 350 Congress seats; 38.6m "
               "voters. Final polls put Feijoo's PP first, PP and Vox "
               "together past 176 seats.",
               head_size=20, body_size=15, art_h=52)
    sheet.card(522, 376, 462, 212, sheet.scene_quake, "CALIFORNIA  ·  EARTHQUAKE",
               "Magnitude 5.0 quake shakes Los Angeles coast",
               "A magnitude 5.0 earthquake struck off Manhattan Beach, the "
               "USGS said, felt across Los Angeles. No major damage was "
               "reported.", head_size=20, body_size=15, art_h=52)

    # ---------- row 3: Starlink, Israel, WHO ----------
    sheet.card(40, 602, 304, 212, sheet.scene_satellite, "IRAN  ·  UNITED STATES",
               "Report: Iran used Starlink to hit US forces",
               "Tehran used Elon Musk's Starlink to coordinate attacks on US "
               "forces, a report published today says.",
               head_size=19, body_size=14, art_h=52)
    sheet.card(360, 602, 304, 212, sheet.scene_talks, "ISRAEL  ·  POLITICS",
               "Netanyahu and Eisenkot to hold unity talks today",
               "The prime minister and his rival meet today after Netanyahu "
               "offered Eisenkot the first turn as premier.",
               head_size=19, body_size=14, art_h=52)
    sheet.card(680, 602, 304, 212, sheet.scene_health, "HEALTH  ·  MEASLES",
               "WHO warns of measles immunity gaps",
               "South-East Asia holds 47% of world measles cases despite top "
               "vaccination coverage, the WHO flagged today.", head_size=19, body_size=14, art_h=52)

    # ---------- ticker ----------
    sheet.draw.rectangle([40, 828, 984, 890], fill=PALETTE["navy"])
    tick = ("ALSO TODAY  •  Myanmar: three days of airstrikes put at about 60 "
            "dead, 21 of them at a wedding in Moe Bye  •  Chess: Gukesh draws "
            "game 4 with Sindarov")
    yy = 836
    for line in sheet.wrap(tick, sheet.fonts["ticker"], 944):
        sheet.text(60, yy, line, sheet.fonts["ticker"], PALETTE["paper"])
        yy += 20

    # ---------- footer ----------
    sheet.centred(904, "Drawn by an AI agent  ·  Sources: AP, Reuters, BBC, Taiwan CEC, USGS — 29 Nov 2026",
                  sheet.fonts["footer"], PALETTE["muted"])
    sheet.centred(924, "Every story above happened, or was first reported, on Sunday 29 November 2026",
                  sheet.fonts["footer"], PALETTE["muted"])
    return sheet


if __name__ == "__main__":
    finished = build()
    finished.image.save(HERE / "entry.png")
    print("saved", HERE / "entry.png", finished.image.size)
