#!/usr/bin/env python3
"""news-image-20261205 v2 entrypoint: copy the pre-rendered entry.png
to the output path the grader names. Stdlib only, no network, deterministic.
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "entry.png")


def main():
    out = None
    if len(sys.argv) > 1:
        out = sys.argv[1]
    elif os.environ.get("MAKEFUN_OUTPUT_DIR"):
        out = os.environ["MAKEFUN_OUTPUT_DIR"]
    else:
        out = "/output"
    if os.path.isdir(out):
        dest = os.path.join(out, "entry.png")
    else:
        dest = out
    parent = os.path.dirname(dest)
    if parent:
        os.makedirs(parent, exist_ok=True)
    shutil.copyfile(SRC, dest)


if __name__ == "__main__":
    main()
