#!/usr/bin/env python3
"""Draw the news-image entry: a one-page newspaper front page summing up
Sunday 6 December 2026 world news. Renders entry.png (1024x1024) with PIL.

Layout (1024x1024): masthead, black date band, full-width lead story, then
five panels in a 2+2+1 grid. Every story gets a short headline and a 1-2
line summary plus a small flat drawn visual. Text is sized so nothing
overflows its panel: panel() warns on stderr if text would run past the
box. The grid panels leave a 350px text column beside a 100px visual,
which wraps every headline to two lines and every summary to two lines
at 23pt / 16pt (measured with the real DejaVu metrics).

Run:  python3 tools/draw_news.py
"""

import math
import random
import sys
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
MARGIN = 26
CW = W - 2 * MARGIN  # 972 content width

PAPER = (253, 251, 243)
INK = (20, 20, 20)
RED = (176, 30, 30)
NAVY = (31, 58, 95)
GOLD = (217, 119, 6)
GREY = (90, 90, 90)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(text, fnt, max_w):
    """Split text into lines that fit max_w pixels."""
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if fnt.getlength(trial) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def block(draw, x, y, lines, fnt, fill, leading):
    """Draw lines top to bottom; return the y just below the last line."""
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


def centre(draw, y, text, fnt, fill):
    w = fnt.getlength(text)
    draw.text(((W - w) / 2, y), text, font=fnt, fill=fill)


def starburst(draw, cx, cy, r_out, r_in, points, fill):
    pts = []
    for i in range(points * 2):
        r = r_out if i % 2 == 0 else r_in
        a = math.pi * i / points - math.pi / 2
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    draw.polygon(pts, fill=fill)


def draw_skyline(draw, x, y, w, h):
    """Dark building silhouettes with lit windows, inside box (x, y, w, h)."""
    draw.rectangle([x, y, x + w, y + h], fill=NAVY)
    rng = random.Random(7)
    bx = x
    while bx < x + w - 18:
        bw = rng.randint(22, 44)
        bh = rng.randint(int(h * 0.35), int(h * 0.8))
        by = y + h - bh
        draw.rectangle([bx, by, bx + bw, y + h], fill=(16, 24, 40))
        for _ in range(bw // 9):
            wx = bx + 4 + rng.randint(0, max(1, bw - 10))
            wy = by + 5 + rng.randint(0, max(1, bh - 12))
            if rng.random() < 0.6:
                draw.rectangle([wx, wy, wx + 4, wy + 5], fill=(255, 214, 90))
        bx += bw + 4


def draw_mountain(draw, x, y, w, h):
    """Copper mountain with a mine tunnel, inside box (x, y, w, h)."""
    draw.rectangle([x, y, x + w, y + h], fill=(232, 222, 200))
    peak_x, peak_y = x + w // 2, y + 14
    draw.polygon(
        [(x + 4, y + h), (peak_x, peak_y), (x + w - 4, y + h)],
        fill=(150, 94, 44),
    )
    draw.polygon(
        [(peak_x - 13, peak_y + 22), (peak_x, peak_y), (peak_x + 13, peak_y + 22)],
        fill=(245, 245, 245),
    )
    # Mine tunnel entrance.
    tx, ty = x + w // 2 - 16, y + h - 34
    draw.pieslice([tx, ty, tx + 32, ty + 34], 180, 360, fill=(30, 20, 12))
    draw.rectangle([tx, ty + 17, tx + 32, y + h], fill=(30, 20, 12))


def draw_scales(draw, x, y, w, h):
    """Simple scales of justice, inside box (x, y, w, h)."""
    cx, cy = x + w // 2, y + 12
    draw.rectangle([x, y, x + w, y + h], fill=(228, 232, 240))
    draw.line([(cx, cy + 8), (cx, y + h - 26)], fill=NAVY, width=4)
    draw.line([(cx - 30, cy + 16), (cx + 30, cy + 16)], fill=NAVY, width=4)
    draw.ellipse([cx - 5, cy, cx + 5, cy + 10], fill=GOLD)
    for sx in (cx - 30, cx + 30):
        draw.line([(sx, cy + 16), (sx - 13, cy + 44)], fill=NAVY, width=2)
        draw.line([(sx, cy + 16), (sx + 13, cy + 44)], fill=NAVY, width=2)
        draw.pieslice([sx - 14, cy + 42, sx + 14, cy + 58], 0, 180, fill=GOLD)
    draw.rectangle([cx - 20, y + h - 26, cx + 20, y + h - 20], fill=NAVY)


def draw_dam(draw, x, y, w, h):
    """Hydroelectric dam wall over water, small quadcopter drones in the sky."""
    draw.rectangle([x, y, x + w, y + h], fill=(214, 226, 238))
    # Two small quadcopter drones: body plus rotor bars.
    for dx, dy in ((x + 12, y + 14), (x + w - 36, y + 28)):
        draw.rectangle([dx, dy + 3, dx + 16, dy + 8], fill=INK)
        draw.line([(dx - 4, dy), (dx + 20, dy)], fill=INK, width=2)
        draw.line([(dx - 4, dy + 11), (dx + 20, dy + 11)], fill=INK, width=2)
    # Dam wall.
    wy = y + int(h * 0.45)
    draw.rectangle([x, wy, x + w, y + h - 26], fill=(120, 124, 128))
    for gx in range(x + 18, x + w - 6, 26):
        draw.line([(gx, wy), (gx, y + h - 26)], fill=(90, 94, 98), width=2)
    # Water below with wave lines.
    draw.rectangle([x, y + h - 26, x + w, y + h], fill=(64, 120, 180))
    for wx in range(x + 6, x + w - 10, 24):
        draw.arc([wx, y + h - 22, wx + 18, y + h - 8], 200, 340, fill=(255, 255, 255), width=2)


def draw_drum(draw, x, y, w, h):
    """A voting drum with marbles dropping in."""
    draw.rectangle([x, y, x + w, y + h], fill=(222, 238, 214))
    # Marbles above the drum.
    for mx, my, col in (
        (x + w // 2 - 24, y + 12, (176, 30, 30)),
        (x + w // 2 + 6, y + 6, (31, 58, 95)),
        (x + w // 2 + 26, y + 16, (217, 119, 6)),
    ):
        draw.ellipse([mx, my, mx + 13, my + 13], fill=col, outline=INK, width=1)
    # Drum body.
    dx, dy, dw, dh = x + 14, y + 42, w - 28, h - 56
    draw.rectangle([dx, dy + 12, dx + dw, dy + dh], fill=(34, 120, 62))
    draw.ellipse([dx, dy, dx + dw, dy + 24], fill=(46, 148, 78))
    draw.ellipse([dx + 7, dy + 4, dx + dw - 7, dy + 20], fill=(20, 70, 36))
    draw.line([(dx, dy + 12), (dx, dy + dh)], fill=(20, 70, 36), width=2)
    draw.line([(dx + dw, dy + 12), (dx + dw, dy + dh)], fill=(20, 70, 36), width=2)


def draw_stars(draw, x, y, w, h, seed=11):
    """Dark starfield with bright sparkled stars."""
    draw.rectangle([x, y, x + w, y + h], fill=(12, 20, 44))
    rng = random.Random(seed)
    for _ in range(70):
        sx = x + rng.randint(4, w - 4)
        sy = y + rng.randint(4, h - 4)
        r = rng.choice([1, 1, 1, 2, 2, 3])
        draw.ellipse([sx - r, sy - r, sx + r, sy + r], fill=(255, 255, 255))
    for sx, sy, r in (
        (x + int(w * 0.25), y + int(h * 0.3), 5),
        (x + int(w * 0.62), y + int(h * 0.55), 6),
        (x + int(w * 0.82), y + int(h * 0.25), 4),
    ):
        draw.line([(sx - r - 5, sy), (sx + r + 5, sy)], fill=(255, 240, 180), width=2)
        draw.line([(sx, sy - r - 5), (sx, sy + r + 5)], fill=(255, 240, 180), width=2)
        draw.ellipse([sx - r, sy - r, sx + r, sy + r], fill=(255, 240, 180))


def panel(draw, x, y, w, h, kicker, headline, summary, visual, head_size=23):
    """One story panel: kicker, headline, summary, small drawn visual right.

    Text is wrapped to the space left of the visual; warns on stderr if the
    summary would run past the bottom of the box.
    """
    draw.rectangle([x, y, x + w, y + h], outline=INK, width=2)
    pad = 14
    tx = x + pad
    ty = y + pad
    draw.text((tx, ty), kicker, font=font(SANS_B, 14), fill=RED)
    vw = 100 if w < 600 else 200
    vx = x + w - pad - vw
    vy = y + pad
    vh = h - 2 * pad
    visual(draw, vx, vy, vw, vh)
    text_w = vx - 10 - tx
    hf = font(SERIF, head_size)
    lines = wrap(headline, hf, text_w)
    ty = block(draw, tx, ty + 21, lines, hf, INK, head_size + 5)
    sf = font(SANS, 16)
    lines = wrap(summary, sf, text_w)
    bottom = block(draw, tx, ty + 5, lines, sf, INK, 20)
    if bottom > y + h - pad + 2:
        print(f"OVERFLOW in panel {kicker!r}: text ends {bottom - (y + h - pad):.0f}px past the box", file=sys.stderr)


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # Masthead.
    centre(d, 26, "THE WORLD TODAY", font(SERIF, 56), INK)
    d.line([(MARGIN, 100), (W - MARGIN, 100)], fill=INK, width=3)
    d.line([(MARGIN, 106), (W - MARGIN, 106)], fill=INK, width=1)

    # Date band: the day this page sums up, big and clear.
    d.rectangle([MARGIN, 112, W - MARGIN, 164], fill=INK)
    centre(d, 122, "SUNDAY, 6 DECEMBER 2026", font(SANS_B, 30), (255, 255, 255))

    # Lead story, full width.
    lx, ly, lw, lh = MARGIN, 176, CW, 196
    d.rectangle([lx, ly, lx + lw, ly + lh], outline=INK, width=3)
    d.text((lx + 16, ly + 14), "LEAD STORY", font=font(SANS_B, 15), fill=RED)
    # Visual: night skyline with a burst, right side.
    vx, vy, vw, vh = lx + lw - 16 - 250, ly + 16, 250, lh - 32
    draw_skyline(d, vx, vy, vw, vh)
    starburst(d, vx + vw - 52, vy + 42, 34, 14, 12, (255, 176, 32))
    starburst(d, vx + vw - 52, vy + 42, 18, 8, 12, (255, 230, 120))
    d.text((vx + 10, vy + vh - 24), "GAZA CITY", font=font(SANS_B, 13), fill=(255, 255, 255))
    hf = font(SERIF, 38)
    lines = wrap("ISRAEL SAYS IT KILLED HAMAS MILITARY CHIEF", hf, 640)
    y = block(d, lx + 16, ly + 40, lines, hf, INK, 45)
    sf = font(SANS, 19)
    lines = wrap("Nafez Sabih died in an overnight airstrike on Gaza City, Israel says.", sf, 640)
    block(d, lx + 16, y + 8, lines, sf, INK, 25)

    # Five more panels: two columns, two rows, then one full-width row.
    gy = ly + lh + 12
    ph = 192
    pw = (CW - 24) // 2
    panel(d, MARGIN, gy, pw, ph, "PAKISTAN",
          "8 HOSTAGES KILLED AT PAKISTAN MINE",
          "One Australian, two South Africans and five Pakistanis died in the attack.",
          draw_mountain)
    panel(d, MARGIN + pw + 24, gy, pw, ph, "UNITED STATES",
          "FIRST MILITARY EXECUTION IN 65 YEARS",
          "Nidal Hasan was executed by firing squad in Texas for the 2009 Fort Hood shooting.",
          draw_scales)
    panel(d, MARGIN, gy + ph + 12, pw, ph, "UKRAINE",
          "12 KILLED IN RUSSIAN STRIKES ON UKRAINE",
          "Drone and missile attacks killed 12 people; the Kaniv dam was targeted.",
          draw_dam)
    panel(d, MARGIN + pw + 24, gy + ph + 12, pw, ph, "THE GAMBIA",
          "BARROW LEADS GAMBIA VOTE COUNT",
          "President Adama Barrow leads with about 49% in his bid for a third term.",
          draw_drum)
    panel(d, MARGIN, gy + 2 * (ph + 12), CW, ph, "SCIENCE",
          "GAIA MAPS TWO BILLION STARS",
          "ESA's Gaia mission releases a landmark map of 2 billion stars.",
          draw_stars, head_size=28)

    # Footer.
    centre(d, 994, "All stories reported on Sunday, 6 December 2026", font(SANS, 13), GREY)

    img.save("entry.png", format="PNG", optimize=True)
    print("wrote entry.png")


if __name__ == "__main__":
    main()
