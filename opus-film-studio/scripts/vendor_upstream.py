#!/usr/bin/env python3
"""Materialize every original file at the pinned revision; never modify upstream content."""
import argparse
from pathlib import Path
import shutil
import sys
from setup_runtime import SKILL, acquire, verify


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--destination", type=Path, default=SKILL / "library")
    args = parser.parse_args()
    destination = args.destination.resolve()
    if destination == SKILL or SKILL in destination.parents and destination != SKILL / "library":
        raise ValueError("Use the library folder or an external destination")
    acquire(destination)
    print(verify(destination))


if __name__ == "__main__":
    main()
