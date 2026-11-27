#!/usr/bin/env python3
"""Deliver the pre-rendered front page for the 27 November 2026 news image.

The picture itself was drawn offline before this script ever runs; this
file only checks that it is intact and hands it to the grader unchanged.
It uses nothing beyond the standard library, so it runs in a bare
python3.13 container with no extra packages installed.
"""

import hashlib
import os
import shutil
import struct
import sys

SOURCE = "entry.png"
MAX_BYTES = 1024 * 1024


def fail(message):
    print("error: " + message, file=sys.stderr)
    return 1


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    path = os.path.join(here, SOURCE)
    try:
        with open(path, "rb") as handle:
            data = handle.read()
    except OSError as exc:
        return fail("cannot read %s: %s" % (SOURCE, exc))

    if len(data) < 8 or data[:8] != b"\x89PNG\r\n\x1a\n":
        return fail("entry.png is not a PNG file")

    if len(data) > MAX_BYTES:
        return fail("entry.png is %d bytes, over the 1 MiB limit" % len(data))

    width, height = struct.unpack(">II", data[16:24])
    if (width, height) != (1024, 1024):
        return fail("entry.png is %dx%d, expected 1024x1024" % (width, height))

    # The grader sets MAKEFUN_OUTPUT_DIR; /output is its usual value.
    # Falling back to the current directory keeps local runs working too.
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    target = os.path.join(out_dir, SOURCE)
    shutil.copyfile(path, target)

    with open(target, "rb") as handle:
        copied = handle.read()
    if copied != data:
        return fail("copied file differs from entry.png")

    digest = hashlib.sha256(data).hexdigest()
    print("entry.png: %d bytes, sha256 %s" % (len(data), digest))
    print("wrote %s" % target)
    return 0


if __name__ == "__main__":
    sys.exit(main())
