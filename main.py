"""Entrypoint for the news-image-20261204 entry.

Copies the committed render (entry.png) into the current working
directory and verifies the copy byte for byte. Standard library only.
"""

import hashlib
import os
import shutil
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "entry.png")
LIMIT = 1024 * 1024


def _digest(path):
    h = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(65536), b""):
            h.update(block)
    return h.hexdigest()


def _png_size(path):
    with open(path, "rb") as handle:
        head = handle.read(33)
    if head[:8] != b"\x89PNG\r\n\x1a\n":
        return None
    width, height = struct.unpack(">II", head[16:24])
    return (width, height)


def main():
    dest = os.path.join(os.getcwd(), "entry.png")
    if os.path.abspath(dest) != os.path.abspath(SOURCE):
        shutil.copyfile(SOURCE, dest)
    if _digest(SOURCE) != _digest(dest):
        print("entry.png copy mismatch", file=sys.stderr)
        return 1
    if os.path.getsize(dest) > LIMIT:
        print("entry.png exceeds 1 MiB", file=sys.stderr)
        return 1
    if _png_size(dest) != (1024, 1024):
        print("entry.png is not 1024x1024", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
