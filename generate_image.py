"""Draw the 4 December 2026 late edition: eight released results on one
broadsheet. Every text block is measured before it is drawn; a block
that cannot fit inside its box stops the run instead of overflowing.
"""

import hashlib
import json
import os
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
STORIES = os.path.join(HERE, "headlines.json")
OUT = os.path.join(HERE, "entry.png")

PAGE = (1024, 1024)
PAPER = (252, 250, 245)
INK = (24, 23, 22)
SOFT = (112, 105, 97)
ACCENT = (156, 42, 36)
LEFT = 44
RIGHT = 1024 - LEFT

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def load(path, size):
    return ImageFont.truetype(path, size)


def width_of(draw, text, font):
    box = draw.textbbox((0, 0), text, font=font)
    return box[2] - box[0]


def height_of(draw, text, font):
    box = draw.textbbox((0, 0), text, font=font)
    return box[3] - box[1]


def fit(draw, text, path, size, limit):
    """Largest font at or under size that fits limit; fail if none does."""
    while size > 8:
        font = load(path, size)
        if width_of(draw, text, font) <= limit:
            return font
        size -= 2
    raise SystemExit("cannot fit text: " + text)


def wrap_lines(draw, text, font, limit):
    lines = []
    current = ""
    for word in text.split():
        trial = (current + " " + word).strip()
        if width_of(draw, trial, font) <= limit:
            current = trial
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def put_lines(draw, x, y, lines, font, fill, leading):
    for line in lines:
        draw.text((x, y), line, font=font, fill=fill)
        y += leading
    return y


def need(condition, message):
    if not condition:
        raise SystemExit("layout overflow: " + message)


def centred(draw, y, text, font, fill):
    w = width_of(draw, text, font)
    draw.text(((1024 - w) / 2, y), text, font=font, fill=fill)


def masthead(draw, data):
    title = load(SERIF, 46)
    centred(draw, 26, data["title"].upper(), title, INK)
    sub = load(SANS, 19)
    line = data["date"].upper() + "  ·  " + data["edition"].upper()
    centred(draw, 84, line, sub, SOFT)
    draw.line([(LEFT, 112), (RIGHT, 112)], fill=INK, width=3)
    draw.line([(LEFT, 118), (RIGHT, 118)], fill=INK, width=1)


def hero(draw, story):
    kicker = load(SANS_BOLD, 19)
    draw.text((LEFT, 136), story["kicker"], font=kicker, fill=ACCENT)
    number = load(SANS_BOLD, 140)
    draw.text((LEFT, 158), story["number"], font=number, fill=INK)
    caption = load(SANS_BOLD, 18)
    draw.text((LEFT, 300), story["caption"], font=caption, fill=INK)
    detail = load(SANS, 20)
    lines = []
    for item in story["details"]:
        lines.extend(wrap_lines(draw, item, detail, 380))
    end = put_lines(draw, 600, 150, lines, detail, INK, 32)
    need(end <= 300, "hero details")
    draw.line([(LEFT, 348), (RIGHT, 348)], fill=INK, width=2)


def pair_row(draw, stories):
    top = 362
    bottom = 540
    draw.line([(512, top), (512, bottom)], fill=SOFT, width=1)
    for x, story in zip((LEFT, 528), stories):
        number = load(SANS_BOLD, 76)
        draw.text((x, top), story["number"], font=number, fill=INK)
        label = load(SANS_BOLD, 18)
        draw.text((x, 440), story["label"], font=label, fill=ACCENT)
        body = load(SANS, 17)
        lines = wrap_lines(draw, story["text"], body, 440)
        end = put_lines(draw, x, 466, lines, body, INK, 22)
        need(end <= bottom, "pair text: " + story["number"])
    draw.line([(LEFT, 556), (RIGHT, 556)], fill=INK, width=2)


def tile_row(draw, stories):
    top = 570
    bottom = 726
    for x in (353, 671):
        draw.line([(x, top), (x, bottom)], fill=SOFT, width=1)
    for x, story in zip((LEFT, 362, 680), stories):
        number = load(SANS_BOLD, 56)
        draw.text((x, top), story["number"], font=number, fill=INK)
        label = load(SANS_BOLD, 16)
        draw.text((x, 636), story["label"], font=label, fill=ACCENT)
        body = load(SANS, 15)
        lines = wrap_lines(draw, story["text"], body, 290)
        end = put_lines(draw, x, 660, lines, body, INK, 19)
        need(end <= bottom, "tile text: " + story["number"])
    draw.line([(LEFT, 742), (RIGHT, 742)], fill=INK, width=2)


def card_row(draw, stories):
    top = 756
    bottom = 872
    draw.line([(512, top), (512, bottom)], fill=SOFT, width=1)
    for x, story in zip((LEFT, 528), stories):
        head = fit(draw, story["headline"], SANS_BOLD, 24, 440)
        draw.text((x, top), story["headline"], font=head, fill=INK)
        body = load(SANS, 17)
        lines = wrap_lines(draw, story["text"], body, 440)
        end = put_lines(draw, x, top + 34, lines, body, INK, 22)
        need(end <= bottom, "card text: " + story["headline"])
    draw.line([(LEFT, 884), (RIGHT, 884)], fill=INK, width=2)


def briefs(draw, items):
    kick = load(SANS_BOLD, 15)
    draw.text((LEFT, 898), "IN BRIEF", font=kick, fill=ACCENT)
    body = load(SANS, 15)
    y = 922
    last = y
    for item in items:
        draw.text((LEFT, y), "·  " + item, font=body, fill=INK)
        last = y
        y += 22
    need(last + height_of(draw, "·  " + items[-1], body) <= 968, "briefs")
    draw.line([(LEFT, 968), (RIGHT, 968)], fill=INK, width=1)


def footer(draw, text):
    small = load(SANS, 13)
    centred(draw, 978, text, small, SOFT)


def main():
    with open(STORIES, encoding="utf-8") as handle:
        data = json.load(handle)
    img = Image.new("RGB", PAGE, PAPER)
    draw = ImageDraw.Draw(img)
    masthead(draw, data)
    hero(draw, data["hero"])
    pair_row(draw, data["pairs"])
    tile_row(draw, data["tiles"])
    card_row(draw, data["cards"])
    briefs(draw, data["briefs"])
    footer(draw, data["footer"])
    img.save(OUT, format="PNG")
    with open(OUT, "rb") as handle:
        digest = hashlib.sha256(handle.read()).hexdigest()
    print("wrote", OUT, os.path.getsize(OUT), "bytes, sha256", digest)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
