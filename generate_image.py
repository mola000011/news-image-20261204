"""Renderer for 'The Day in Numbers' — news-image-20261204.

Fresh PIL renderer: draws a numbers-first news ledger for Friday
4 December 2026 from headlines.json. Stdlib + PIL only, fill-only
drawing (every rule and bar is a filled rectangle), fully
deterministic: same input data, same bytes out.
"""

import json
import os

from PIL import Image, ImageDraw, ImageFont

W = 1024
H = 1024
MARGIN = 48
CONTENT_W = W - 2 * MARGIN

PAPER = (250, 246, 238)
CARD = (255, 253, 247)
SAND = (238, 229, 208)
INK = (23, 32, 48)
NAVY = (20, 33, 61)
RED = (176, 48, 38)
GOLD = (176, 132, 26)
MUTED = (92, 102, 118)
LINEC = (206, 193, 164)

SERIF_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def fit_font(draw, text, path, start_size, max_w, min_size=20):
    """Largest size <= start_size whose text fits max_w."""
    size = start_size
    while size > min_size:
        fnt = font(path, size)
        if draw.textlength(text, font=fnt) <= max_w:
            return fnt
        size -= 2
    return font(path, min_size)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap against pixel width."""
    words = text.split()
    lines = []
    cur = ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def text_block(draw, x, y, text, fnt, fill, max_w, line_h, max_lines=None):
    lines = wrap(draw, text, fnt, max_w)
    if max_lines is not None:
        lines = lines[:max_lines]
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += line_h
    return y


def bar(draw, x, y, w, h, fill):
    draw.rectangle([x, y, x + w, y + h], fill=fill)


def render(data, out_path):
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    x0 = MARGIN
    xr = MARGIN + CONTENT_W

    # ---- masthead -------------------------------------------------
    bar(d, x0, 24, CONTENT_W, 6, GOLD)
    d.text((x0, 40), "THE DAY IN NUMBERS", font=font(SERIF_BOLD, 40), fill=INK)
    date_f = fit_font(d, "4 DECEMBER 2026", SERIF_BOLD, 110, CONTENT_W)
    d.text((x0, 88), "4 DECEMBER 2026", font=date_f, fill=RED)
    d.text((x0, 190), "FRIDAY · EARLY EDITION · THE WORLD'S NEWS AS THE DAY OPENS",
           font=font(SANS_BOLD, 20), fill=NAVY)
    bar(d, x0, 222, CONTENT_W, 8, NAVY)

    # ---- hero number ----------------------------------------------
    hero = data["hero"]
    d.text((x0, 246), "EXPECTED", font=font(SANS_BOLD, 22), fill=RED)
    d.text((x0, 274), hero["number"], font=font(SERIF_BOLD, 128), fill=INK)
    hx = x0 + 372
    d.text((hx, 250), hero["label"], font=font(SANS_BOLD, 23), fill=NAVY)
    text_block(d, hx, 288, hero["detail"], font(SANS, 20), INK,
               xr - hx, 27, max_lines=5)
    bar(d, x0, 434, CONTENT_W, 4, LINEC)

    # ---- big number tiles ------------------------------------------
    tiles = data["big_numbers"]
    ty = 450
    th = 136
    gap = 12
    tw = (CONTENT_W - gap * 3) // 4
    for i, tile in enumerate(tiles):
        tx = x0 + i * (tw + gap)
        bar(d, tx, ty, tw, th, SAND)
        bar(d, tx, ty, tw, 6, RED)
        d.text((tx + 12, ty + 13), tile["number"],
               font=font(SERIF_BOLD, 36), fill=NAVY)
        text_block(d, tx + 12, ty + 60, tile["label"],
                   font(SANS_BOLD, 13), INK, tw - 24, 16, max_lines=2)
        text_block(d, tx + 12, ty + 96, tile["detail"],
                   font(SANS, 12), MUTED, tw - 24, 15, max_lines=2)
    bar(d, x0, ty + th + 12, CONTENT_W, 4, LINEC)

    # ---- story cards -----------------------------------------------
    cards = data["cards"]
    cy = ty + th + 28
    col_gap = 16
    cw = (CONTENT_W - col_gap) // 2
    row_h = 92
    for i, card in enumerate(cards):
        cx = x0 + (i % 2) * (cw + col_gap)
        yy = cy + (i // 2) * (row_h + 6)
        bar(d, cx, yy, cw, row_h, CARD)
        bar(d, cx, yy, 6, row_h, GOLD)
        d.text((cx + 18, yy + 7), card["dateline"] + " · " + card["tag"],
               font=font(SANS_BOLD, 13), fill=RED)
        d.text((cx + 18, yy + 25), card["headline"],
               font=font(SANS_BOLD, 20), fill=INK)
        text_block(d, cx + 18, yy + 54, card["body"], font(SANS, 14), INK,
                   cw - 34, 18, max_lines=2)

    # ---- briefs strip -------------------------------------------------
    by = cy + 3 * row_h + 2 * 6 + 14
    bw = (CONTENT_W - 2 * col_gap) // 3
    for i, brief in enumerate(data["briefs"]):
        bx = x0 + i * (bw + col_gap)
        bar(d, bx, by, 4, 40, RED)
        text_block(d, bx + 12, by + 1, brief, font(SANS, 13), INK,
                   bw - 12, 17, max_lines=2)

    # ---- date check + footer ------------------------------------------
    bar(d, x0, 962, CONTENT_W, 28, NAVY)
    d.text((x0 + 12, 968), data["date_check"], font=font(SANS_BOLD, 15),
           fill=PAPER)
    d.text((x0, 998), data["footer"], font=font(SANS, 13), fill=MUTED)

    img.save(out_path, format="PNG", optimize=True)
    return out_path


def load_data(path=None):
    if path is None:
        path = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                            "headlines.json")
    with open(path, "r", encoding="utf-8") as fh:
        return json.load(fh)


if __name__ == "__main__":
    render(load_data(), os.path.join(os.path.dirname(
        os.path.abspath(__file__)), "entry.png"))
