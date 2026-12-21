#!/usr/bin/env python3
"""Draws three landscape backgrounds so the examples run without any downloads."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "scripts"))
from backgrounds import landscape

if __name__ == "__main__":
    out = os.path.join(HERE, "media")
    os.makedirs(out, exist_ok=True)
    landscape(os.path.join(out, "dawn.png"), [(60, 70, 120), (214, 130, 120), (255, 205, 150)], [(120, 80, 100), (76, 52, 76), (36, 28, 46)], (0.62, 0.5), 1)
    landscape(os.path.join(out, "day.png"), [(90, 140, 180), (170, 196, 200), (240, 224, 190)], [(120, 146, 140), (74, 104, 96), (34, 56, 52)], (0.3, 0.42), 2)
    landscape(os.path.join(out, "dusk.png"), [(18, 20, 52), (92, 56, 104), (226, 120, 96)], [(70, 42, 78), (40, 26, 54), (16, 12, 28)], (0.5, 0.57), 3)
    print("wrote 3 pictures to", out)
