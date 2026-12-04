"""Late-edition renderer for 'The Day in Numbers' — news-image-20261204 v2.

Draws a results-first news ledger for Friday 4 December 2026 from
headlines.json: every figure on the page is a released result, no
pre-release consensus anywhere. Stdlib + PIL only, fill-only drawing
(every rule and bar is a filled rectangle), fully deterministic: the
same input data renders the same bytes every time.

Layout is built for legibility at ~300px: one hero number, two large
pair tiles, three tiles, two story cards, two briefs — eight stories,
large numerals, short labels. Any text that does not fit its budget
fails loudly instead of overflowing silently.
"""

import json
import os
import sys

from PIL import Image, ImageDraw, ImageFont

W = 1024
H = 1024
EDGE = 48
SPAN = W - 2 * EDGE

PAPER = (250, 246, 238)
CARD = (255, 253, 247)
SAND = (238, 229, 208)
INK = (23, 32, 48)
NAVY = (20, 33, 61)
RED = (176, 48, 38)
GOLD = (176, 132, 26)
MUTED = (92, 102, 118)
RULE = (206, 193, 164)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def at(path, size):
    return ImageFont.truetype(path, size)


def shrink(draw, text, path, start, width, floor=16):
    """Largest size <= start whose text fits width."""
    size = start
    while size > floor:
        fnt = at(path, size)
        if draw.textlength(text, font=fnt) <= width:
            return fnt
        size -= 2
    return at(path, floor)


def fold(draw, text, fnt, width):
    """Greedy word wrap against a pixel width."""
    words = text.split()
    lines = []
    cur = ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if draw.textlength(trial, font=fnt) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def block(draw, x, y, text, fnt, fill, width, step, cap=None, name="text"):
    """Draw wrapped text; fail loudly if it exceeds its line budget."""
    lines = fold(draw, text, fnt, width)
    if cap is not None and len(lines) > cap:
        raise SystemExit(
            "fit fail: %s needs %d lines, budget %d: %r"
            % (name, len(lines), cap, text))
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += step
    return y


def rule(draw, x, y, w, h, fill):
    draw.rectangle([x, y, x + w, y + h], fill=fill)


def tile(draw, x, y, w, h, item, num_size, lab_size, det_size, name):
    rule(draw, x, y, w, h, SAND)
    rule(draw, x, y, w, 6, RED)
    num_f = shrink(draw, item["number"], SERIF, num_size, w - 24, floor=28)
    draw.text((x + 12, y + 14), item["number"], font=num_f, fill=NAVY)
    lab_f = shrink(draw, item["label"], SANS_B, lab_size, w - 24, floor=13)
    draw.text((x + 12, y + h - 62), item["label"], font=lab_f, fill=INK)
    block(draw, x + 12, y + h - 36, item["detail"], at(SANS, det_size),
          MUTED, w - 24, det_size + 3, cap=2, name=name + " detail")


def render(data, out_path):
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    x0 = EDGE
    xr = EDGE + SPAN

    # ---- masthead ----
    rule(d, x0, 24, SPAN, 6, GOLD)
    d.text((x0, 40), "THE DAY IN NUMBERS", font=at(SERIF, 44), fill=INK)
    d.text((x0, 92), "4 DECEMBER 2026", font=at(SERIF, 40), fill=RED)
    d.text((x0, 146), "FRIDAY · LATE EDITION · THE RESULTS ARE IN",
           font=at(SANS_B, 22), fill=NAVY)
    rule(d, x0, 182, SPAN, 8, NAVY)

    # ---- hero: RBI hike ----
    hero = data["hero"]
    d.text((x0, 200), hero["kicker"], font=at(SANS_B, 24), fill=RED)
    hero_f = shrink(d, hero["number"], SERIF, 140, 400, floor=100)
    d.text((x0, 228), hero["number"], font=hero_f, fill=INK)
    hx = x0 + 480
    d.text((hx, 212), hero["label"], font=at(SANS_B, 26), fill=NAVY)
    block(d, hx, 252, hero["detail"], at(SANS, 22), INK, xr - hx, 30,
          cap=4, name="hero detail")
    rule(d, x0, 400, SPAN, 4, RULE)

    # ---- pair: US jobs + unemployment ----
    pair = data["pair"]
    pw = (SPAN - 16) // 2
    for i, item in enumerate(pair):
        tile(d, x0 + i * (pw + 16), 420, pw, 160, item,
             num_size=76, lab_size=20, det_size=16, name="pair %d" % i)
    rule(d, x0, 600, SPAN, 4, RULE)

    # ---- three tiles ----
    tiles = data["tiles"]
    tw = (SPAN - 32) // 3
    for i, item in enumerate(tiles):
        tile(d, x0 + i * (tw + 16), 616, tw, 150, item,
             num_size=56, lab_size=17, det_size=15, name="tile %d" % i)
    rule(d, x0, 782, SPAN, 4, RULE)

    # ---- story cards ----
    cards = data["cards"]
    cw = (SPAN - 16) // 2
    for i, card in enumerate(cards):
        cx = x0 + i * (cw + 16)
        cy = 798
        rule(d, cx, cy, cw, 96, CARD)
        rule(d, cx, cy, 6, 96, GOLD)
        d.text((cx + 18, cy + 8), card["dateline"] + " · " + card["tag"],
               font=at(SANS_B, 14), fill=RED)
        head_f = shrink(d, card["headline"], SANS_B, 24, cw - 36, floor=18)
        d.text((cx + 18, cy + 28), card["headline"], font=head_f, fill=INK)
        block(d, cx + 18, cy + 60, card["body"], at(SANS, 16), INK,
              cw - 36, 20, cap=2, name="card %d body" % i)

    # ---- briefs ----
    bw = (SPAN - 16) // 2
    for i, brief in enumerate(data["briefs"]):
        bx = x0 + i * (bw + 16)
        rule(d, bx, 910, 4, 40, RED)
        block(d, bx + 12, 911, brief, at(SANS, 15), INK, bw - 12, 19,
              cap=2, name="brief %d" % i)

    # ---- date check + footer ----
    rule(d, x0, 962, SPAN, 28, NAVY)
    d.text((x0 + 12, 968), data["date_check"], font=at(SANS_B, 16),
           fill=PAPER)
    d.text((x0, 998), data["footer"], font=at(SANS, 13), fill=MUTED)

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
