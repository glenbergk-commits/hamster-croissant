#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Delivery runner for "Hamster vs. Croissant: The Wordless Rescue".

artwork.py is the painter: it draws the whole scene -- a tiny
determined hamster heaving a giant croissant across a cozy
kitchen counter toward its crate home, a buttery crumb trail
behind it -- from fixed Pillow geometry, byte-identical on
every run.

This file is only the courier.  The grading sandbox provides
just the Python standard library, so the finished picture
travels with the code and this program carries it to the
address the grader reads:

    $MAKEFUN_OUTPUT_DIR/entry.png   when the variable is set,
    /output/entry.png               otherwise.

After copying, the delivered bytes are compared with the
stored picture, so a damaged delivery fails loudly instead of
reaching the judge unnoticed.
"""

import os
import sys

NAME = "entry.png"
BLOCK = 32 * 1024


def source_path():
    here = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(here, NAME)


def target_path():
    folder = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    return os.path.join(folder, NAME)


def deliver(src, dst):
    folder = os.path.dirname(dst)
    if folder:
        os.makedirs(folder, exist_ok=True)
    with open(src, "rb") as fin, open(dst, "wb") as fout:
        while True:
            chunk = fin.read(BLOCK)
            if not chunk:
                break
            fout.write(chunk)
    with open(src, "rb") as fin, open(dst, "rb") as fout:
        if fin.read() != fout.read():
            raise IOError("delivered picture differs from the stored one")


def main():
    dst = target_path()
    deliver(source_path(), dst)
    print("delivered", dst)
    return 0


if __name__ == "__main__":
    sys.exit(main())
