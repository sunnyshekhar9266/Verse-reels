"""Draws simple landscape backgrounds, so a reel can be made without any pictures."""
import cv2
import numpy as np


def landscape(path, sky, hills, sun, seed, size=(1600, 1920)):
    """Paint a graded sky, a soft sun or moon and layered hills. Colours are RGB."""
    w, h = size
    rng = np.random.default_rng(seed)
    y = np.linspace(0, 1, h)
    row = np.stack([np.interp(y, [0, 0.4, 0.7], [c[k] for c in sky]) for k in (2, 1, 0)], 1)
    img = np.repeat(row[:, None], w, 1).astype(np.float32)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    d2 = (xx - sun[0] * w) ** 2 + (yy - sun[1] * h) ** 2
    img += (np.exp(-d2 / 70**2) * 150 + np.exp(-d2 / 380**2) * 80)[..., None] * np.array((0.6, 0.85, 1), np.float32)
    x = np.arange(w)
    for i, colour in enumerate(hills):
        base = h * (0.60 + 0.11 * i)
        ridge = base + sum(rng.uniform(15, 60) / k * np.sin(x * k * rng.uniform(0.002, 0.005) + rng.uniform(0, 6)) for k in (1, 2, 4))
        mask = np.clip(yy - ridge[None], 0, 1)[..., None]
        img = img * (1 - mask) + np.array(colour[::-1], np.float32) * mask
    cv2.imwrite(path, np.clip(img, 0, 255).astype(np.uint8))
