"""Entry point for the news-image-20261204 final-edition entry.

The grader runs this program twice with no network. It copies the
committed front page (entry.png, stored beside this file) into the
directory named by MAKEFUN_OUTPUT_DIR — or, when that variable is
unset, into this file's own directory — and then proves the copy is
sound: identical digest, within the 1 MiB cap, and a 1024x1024 PNG.
Only the standard library is used.
"""

import hashlib
import os
import shutil
import struct
import sys

BASE = os.path.dirname(os.path.abspath(__file__))
PAGE = os.path.join(BASE, "entry.png")
BYTE_CAP = 1024 * 1024
EXPECTED = (1024, 1024)


def digest_of(path):
    hasher = hashlib.sha256()
    with open(path, "rb") as stream:
        while True:
            chunk = stream.read(65536)
            if not chunk:
                break
            hasher.update(chunk)
    return hasher.hexdigest()


def png_dimensions(path):
    with open(path, "rb") as stream:
        header = stream.read(33)
    if header[:8] != b"\x89PNG\r\n\x1a\n":
        return None
    return struct.unpack(">II", header[16:24])


def run():
    target_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or BASE
    os.makedirs(target_dir, exist_ok=True)
    target = os.path.join(target_dir, "entry.png")
    if os.path.abspath(target) != os.path.abspath(PAGE):
        shutil.copyfile(PAGE, target)
    if digest_of(target) != digest_of(PAGE):
        print("copied page differs from the committed page", file=sys.stderr)
        return 1
    if os.path.getsize(target) > BYTE_CAP:
        print("page exceeds the 1 MiB cap", file=sys.stderr)
        return 1
    if png_dimensions(target) != EXPECTED:
        print("page is not a 1024x1024 PNG", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(run())
