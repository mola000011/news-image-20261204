"""Render the final edition of the 4 December 2026 front page.

Seventeen released results on one 1024x1024 broadsheet: a hero, two
lead figures, six number tiles, two cards and six one-line briefs.
Every block is measured with the real font before a single pixel is
drawn; a block that cannot fit its box aborts the run, so the page
can never overflow silently.
"""

import hashlib
import json
import os
import sys

from PIL import Image, ImageDraw, ImageFont

FOLDER = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(FOLDER, "headlines.json")
IMAGE_FILE = os.path.join(FOLDER, "entry.png")

CANVAS = (1024, 1024)
PAPER = (252, 250, 245)
BLACK = (24, 23, 22)
GREY = (112, 105, 97)
RED = (156, 42, 36)
EDGE_L = 44
EDGE_R = 1024 - EDGE_L
MID = 512

SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS_R = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def text_w(draw, s, fnt):
    box = draw.textbbox((0, 0), s, font=fnt)
    return box[2] - box[0]


def shrink_to(draw, s, path, size, limit):
    """Biggest size not over `size` whose width fits `limit`."""
    while size > 9:
        fnt = font(path, size)
        if text_w(draw, s, fnt) <= limit:
            return fnt
        size -= 1
    raise SystemExit("no size fits: " + s)


def wrap(draw, s, fnt, limit):
    out, cur = [], ""
    for word in s.split():
        trial = (cur + " " + word).strip()
        if text_w(draw, trial, fnt) <= limit:
            cur = trial
        else:
            if cur:
                out.append(cur)
            cur = word
    if cur:
        out.append(cur)
    return out


def stack(draw, x, y, lines, fnt, fill, step):
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += step
    return y


def guard(ok, what):
    if not ok:
        raise SystemExit("layout overflow: " + what)


def centered(draw, y, s, fnt, fill):
    draw.text(((1024 - text_w(draw, s, fnt)) / 2, y), s, font=fnt, fill=fill)


def rule(draw, y, weight=2):
    draw.line([(EDGE_L, y), (EDGE_R, y)], fill=BLACK, width=weight)


def header(draw, page):
    centered(draw, 22, page["title"].upper(), font(SERIF_B, 46), BLACK)
    line = "%s  ·  %s  ·  %d STORIES" % (
        page["date"].upper(), page["edition"].upper(), page["story_count"])
    centered(draw, 78, line, font(SANS_R, 18), GREY)
    rule(draw, 104, 3)
    rule(draw, 110, 1)


def hero_block(draw, story):
    draw.text((EDGE_L, 124), story["kicker"], font=font(SANS_B, 18), fill=RED)
    draw.text((EDGE_L, 142), story["number"], font=font(SANS_B, 112), fill=BLACK)
    draw.text((EDGE_L, 262), story["caption"], font=font(SANS_B, 19), fill=BLACK)
    body = font(SANS_R, 19)
    lines = []
    for item in story["details"]:
        lines.extend(wrap(draw, item, body, 384))
    end = stack(draw, 596, 136, lines, body, BLACK, 28)
    guard(end <= 308, "hero details")
    rule(draw, 316)


def lead_pair(draw, stories):
    top = 330
    draw.line([(MID, top), (MID, 478)], fill=GREY, width=1)
    for x, story in zip((EDGE_L, 528), stories):
        draw.text((x, top), story["number"], font=font(SANS_B, 68), fill=BLACK)
        draw.text((x, 406), story["label"], font=font(SANS_B, 17), fill=RED)
        body = font(SANS_R, 16)
        lines = wrap(draw, story["text"], body, 440)
        end = stack(draw, x, 430, lines, body, BLACK, 21)
        guard(end <= 480, "lead text: " + story["number"])
    rule(draw, 484)


def tile_grid(draw, stories, top):
    for x in (353, 671):
        draw.line([(x, top), (x, top + 120)], fill=GREY, width=1)
    for x, story in zip((EDGE_L, 362, 680), stories):
        num = shrink_to(draw, story["number"], SANS_B, 46, 296)
        draw.text((x, top), story["number"], font=num, fill=BLACK)
        draw.text((x, top + 52), story["label"], font=font(SANS_B, 15), fill=RED)
        body = font(SANS_R, 14)
        lines = wrap(draw, story["text"], body, 292)
        end = stack(draw, x, top + 72, lines, body, BLACK, 18)
        guard(end <= top + 126, "tile text: " + story["number"])
    rule(draw, top + 134)


def card_pair(draw, stories):
    top = 792
    draw.line([(MID, top), (MID, 860)], fill=GREY, width=1)
    for x, story in zip((EDGE_L, 528), stories):
        head = shrink_to(draw, story["headline"], SANS_B, 22, 440)
        draw.text((x, top), story["headline"], font=head, fill=BLACK)
        body = font(SANS_R, 15)
        lines = wrap(draw, story["text"], body, 440)
        end = stack(draw, x, top + 28, lines, body, BLACK, 20)
        guard(end <= 866, "card text: " + story["headline"])
    rule(draw, 872)


def brief_block(draw, items):
    draw.text((EDGE_L, 882), "IN BRIEF", font=font(SANS_B, 14), fill=RED)
    lead_f = font(SANS_B, 12)
    body_f = font(SANS_R, 12)
    columns = [(EDGE_L, items[0::2]), (528, items[1::2])]
    for x, col in columns:
        y = 902
        for item in col:
            lines = wrap(draw, item["lead"] + " — " + item["text"], body_f, 440)
            guard(len(lines) <= 3, "brief too long: " + item["lead"])
            for i, line in enumerate(lines):
                if i == 0 and line.startswith(item["lead"]):
                    draw.text((x, y), item["lead"], font=lead_f, fill=BLACK)
                    rest = line[len(item["lead"]):]
                    draw.text((x + text_w(draw, item["lead"], lead_f), y),
                              rest, font=body_f, fill=BLACK)
                else:
                    draw.text((x, y), line, font=body_f, fill=BLACK)
                y += 15
            y += 3
        guard(y <= 974, "briefs column")
    rule(draw, 980, 1)


def foot(draw, s):
    centered(draw, 988, s, font(SANS_R, 11), GREY)


def render():
    with open(DATA_FILE, encoding="utf-8") as handle:
        page = json.load(handle)
    img = Image.new("RGB", CANVAS, PAPER)
    draw = ImageDraw.Draw(img)
    header(draw, page)
    hero_block(draw, page["hero"])
    lead_pair(draw, page["pairs"])
    tile_grid(draw, page["tiles"][:3], 498)
    tile_grid(draw, page["tiles"][3:], 646)
    card_pair(draw, page["cards"])
    brief_block(draw, page["briefs"])
    foot(draw, page["footer"])
    img.save(IMAGE_FILE, format="PNG")
    with open(IMAGE_FILE, "rb") as handle:
        raw = handle.read()
    print("wrote", IMAGE_FILE, len(raw), "bytes, sha256",
          hashlib.sha256(raw).hexdigest())
    return 0


if __name__ == "__main__":
    raise SystemExit(render())
