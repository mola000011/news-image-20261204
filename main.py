#!/usr/bin/env python3
"""Entrypoint for the news-image-20261204 make.fun entry, v2.

Standard library only. The repository ships the finished late-edition
ledger as entry.png (rendered at build time by generate_image.py);
this program copies those exact bytes to the output directory —
$MAKEFUN_OUTPUT_DIR when set (the kit's convention), otherwise
/output — under the name entry.png. Copying a held image is the
pattern the bounty itself suggests, and it makes the two sandbox
runs byte-identical by construction. No network access is used.

Revision 3: fail loudly (non-zero exit, message on stderr) when the
shipped entry.png is missing instead of dying on a bare traceback,
and report the copied byte count so the run log shows what landed.
"""

import os
import shutil
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
SHIP = os.path.join(ROOT, "entry.png")


def ship():
    if not os.path.isfile(SHIP):
        print("error: entry.png is missing next to main.py", file=sys.stderr)
        return 1
    dest_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(dest_dir, exist_ok=True)
    dest_path = os.path.join(dest_dir, "entry.png")
    shutil.copyfile(SHIP, dest_path)
    if os.path.getsize(dest_path) != os.path.getsize(SHIP):
        print("error: copied entry.png size mismatch", file=sys.stderr)
        return 1
    print("wrote", dest_path, os.path.getsize(dest_path), "bytes")
    return 0


if __name__ == "__main__":
    sys.exit(ship())
