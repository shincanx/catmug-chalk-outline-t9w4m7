#!/usr/bin/env python3
"""Outside the Chalk Outline — entry picture writer.

The picture ships in this repository as entry.png: an orange tabby sits
calmly on a kitchen table, pointedly outside a white chalk outline drawn
around a freshly knocked-over coffee mug and its glossy spill, two tiny
yellow evidence markers beside the puddle, paws neat, huge innocent eyes
on the camera. This program validates the PNG (1024x1024, at most 1 MiB,
whole file) and copies it to $MAKEFUN_OUTPUT_DIR/entry.png for judging.
"""

import hashlib
import os
import struct
import sys

SIZE_CAP = 1_048_576
WANT_W = 1024
WANT_H = 1024
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
IEND_TRAILER = b"IEND\xaeB`\x82"


def check_picture(data):
    """Return a problem string, or None when the picture passes the gate."""
    if not data.startswith(PNG_MAGIC):
        return "entry.png is not a PNG"
    if len(data) < 24 or data[12:16] != b"IHDR":
        return "entry.png has no IHDR chunk"
    width, height = struct.unpack(">II", data[16:24])
    if (width, height) != (WANT_W, WANT_H):
        return f"entry.png is {width}x{height}, want {WANT_W}x{WANT_H}"
    if len(data) > SIZE_CAP:
        return f"entry.png is {len(data)} bytes, cap is {SIZE_CAP}"
    if not data.endswith(IEND_TRAILER):
        return "entry.png is truncated (no IEND trailer)"
    return None


def main():
    repo_dir = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(repo_dir, "entry.png"), "rb") as source:
        picture = source.read()

    problem = check_picture(picture)
    if problem:
        print(problem)
        return 1

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    destination = os.path.join(out_dir, "entry.png")
    with open(destination, "wb") as sink:
        sink.write(picture)
    digest = hashlib.sha256(picture).hexdigest()[:16]
    print(f"entry.png -> {destination} ({len(picture)} bytes, {WANT_W}x{WANT_H}, sha256:{digest})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
