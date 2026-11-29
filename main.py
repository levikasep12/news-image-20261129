#!/usr/bin/env python3
"""Copy the finished news image to the output directory.

The image was drawn beforehand by draw.py (Pillow, local render only);
this entrypoint is stdlib-only and deterministic: it copies the same
bytes on every run. It resolves paths from this file's own directory,
never from the process working directory.
"""
import os
import shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    src = HERE / "entry.png"
    dst = OUT / "entry.png"
    shutil.copyfile(src, dst)
    assert dst.stat().st_size == src.stat().st_size, "short copy"


if __name__ == "__main__":
    main()
