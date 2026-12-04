#!/usr/bin/env python3
"""Entry point for the news-image-20261204 make.fun entry.

Standard library only. The repository ships the finished ledger
image as entry.png (rendered at build time by generate_image.py);
this program copies those exact bytes to the output directory —
$MAKEFUN_OUTPUT_DIR when set (the kit's convention), otherwise
/output — under the name entry.png. Copying a held image is the
pattern the bounty itself suggests, and it makes the two sandbox
runs byte-identical by construction. No network access is used.

Revision 2: fail loudly (non-zero exit, message on stderr) when the
shipped entry.png is missing instead of dying on a bare traceback,
and report the copied byte count so the run log shows what landed.
"""

import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "entry.png")


def main():
    if not os.path.isfile(SOURCE):
        print("error: entry.png is missing next to main.py", file=sys.stderr)
        return 1
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "entry.png")
    shutil.copyfile(SOURCE, out_path)
    print("wrote", out_path, os.path.getsize(out_path), "bytes")
    return 0


if __name__ == "__main__":
    sys.exit(main())
