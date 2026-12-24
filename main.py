#!/usr/bin/env python3
"""The Roasting Pan Was Empty When I Got In.

Entry for make.fun's "Caught Red-Pawed: The Guilty Dog Christmas
Picture Contest": a round-bellied dachshund sits in the empty
roasting pan where the turkey used to be, a drumstick still in
one paw, wearing a tilted paper crown and its best innocent
side-eye, gravy paw prints trailing across the tablecloth.

The picture lives beside this file as dog.jpg. Running the
program checks it against the scorer's limits (one whole JPEG,
at most 1 MiB, at most 1024 by 1024 pixels) and writes it to
/output/entry.png. Only the standard library is used, so the
entry runs anywhere python3 does.
"""

import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "dog.jpg")
OUTPUT = "/output/entry.png"
MAX_BYTES = 1_048_576
MAX_SIDE = 1024

# JPEG start-of-frame markers that carry the image dimensions.
SOF_MARKERS = {0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7,
               0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF}


def jpeg_size(data: bytes) -> tuple[int, int]:
    """Return (width, height) parsed from a JPEG's frame header."""
    if len(data) < 4 or data[:2] != b"\xff\xd8":
        raise ValueError("not a JPEG (missing start-of-image marker)")
    if data[-2:] != b"\xff\xd9":
        raise ValueError("truncated JPEG (missing end-of-image marker)")
    pos = 2
    while pos + 4 <= len(data):
        if data[pos] != 0xFF:
            raise ValueError(f"corrupt JPEG segment at byte {pos}")
        marker = data[pos + 1]
        if marker in SOF_MARKERS:
            height, width = struct.unpack(">HH", data[pos + 5:pos + 9])
            return width, height
        if marker == 0xDA:  # start of scan: no frame header found
            break
        length = struct.unpack(">H", data[pos + 2:pos + 4])[0]
        pos += 2 + length
    raise ValueError("no JPEG frame header found")


def main() -> int:
    try:
        with open(SOURCE, "rb") as fh:
            data = fh.read()
    except OSError as exc:
        print(f"cannot read picture: {exc}", file=sys.stderr)
        return 1
    if len(data) > MAX_BYTES:
        print(f"picture is {len(data)} bytes, over the 1 MiB cap",
              file=sys.stderr)
        return 1
    try:
        width, height = jpeg_size(data)
    except ValueError as exc:
        print(str(exc), file=sys.stderr)
        return 1
    if width > MAX_SIDE or height > MAX_SIDE:
        print(f"picture is {width}x{height}, over the 1024 cap",
              file=sys.stderr)
        return 1
    os.makedirs(os.path.dirname(OUTPUT), exist_ok=True)
    with open(OUTPUT, "wb") as fh:
        fh.write(data)
    print(f"wrote {OUTPUT}: {width}x{height} JPEG, {len(data)} bytes")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
