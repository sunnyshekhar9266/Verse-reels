#!/usr/bin/env python3
"""Draws three simple landscape backgrounds so the example runs without any downloads."""
import os

import cv2
import numpy as np

W, H = 1600, 1920
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "media")


def scene(name, sky, hills, sun, seed):
    """Paint a graded sky, a soft sun and layered hills. Colours are RGB."""
    rng = np.random.default_rng(seed)
    y = np.linspace(0, 1, H)
    row = np.stack([np.interp(y, [0, 0.4, 0.7], [c[k] for c in sky]) for k in (2, 1, 0)], 1)
    img = np.repeat(row[:, None], W, 1).astype(np.float32)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    d2 = (xx - sun[0] * W) ** 2 + (yy - sun[1] * H) ** 2
    img += (np.exp(-d2 / 70**2) * 150 + np.exp(-d2 / 380**2) * 80)[..., None] * np.array((0.6, 0.85, 1), np.float32)
    x = np.arange(W)
    for i, colour in enumerate(hills):
        base = H * (0.60 + 0.11 * i)
        ridge = base + sum(rng.uniform(15, 60) / k * np.sin(x * k * rng.uniform(0.002, 0.005) + rng.uniform(0, 6)) for k in (1, 2, 4))
        mask = np.clip(yy - ridge[None], 0, 1)[..., None]
        img = img * (1 - mask) + np.array(colour[::-1], np.float32) * mask
    os.makedirs(OUT, exist_ok=True)
    cv2.imwrite(os.path.join(OUT, name), np.clip(img, 0, 255).astype(np.uint8))


if __name__ == "__main__":
    scene("dawn.png", [(60, 70, 120), (214, 130, 120), (255, 205, 150)], [(120, 80, 100), (76, 52, 76), (36, 28, 46)], (0.62, 0.5), 1)
    scene("day.png", [(90, 140, 180), (170, 196, 200), (240, 224, 190)], [(120, 146, 140), (74, 104, 96), (34, 56, 52)], (0.3, 0.42), 2)
    scene("dusk.png", [(18, 20, 52), (92, 56, 104), (226, 120, 96)], [(70, 42, 78), (40, 26, 54), (16, 12, 28)], (0.5, 0.57), 3)
    print("wrote 3 pictures to", OUT)
