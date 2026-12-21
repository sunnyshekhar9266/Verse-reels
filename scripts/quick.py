#!/usr/bin/env python3
"""Make a reel in one command, without writing a config.

quick.py "First line / Second line / *Last* line" --style sunset -o out.mp4
quick.py "First line / Second line" photo1.jpg photo2.jpg --style rain -o out.mp4
"""
import argparse
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))

# scene: (sky colours from top to bottom, hill colours from back to front, sun height)
STYLES = {
    "sunset": dict(about="warm evening light and floating dust", layout="full", fx=["dust"], look=None, amount=0,
                   scene=([(60, 70, 120), (214, 130, 120), (255, 205, 150)], [(120, 80, 100), (76, 52, 76), (36, 28, 46)], 0.5)),
    "night": dict(about="deep blue night with soft drifting light", layout="full", fx=["dust"], look="night", amount=0.5,
                  scene=([(6, 9, 28), (20, 28, 66), (52, 62, 112)], [(30, 38, 72), (18, 24, 50), (8, 10, 24)], 0.3)),
    "snow": dict(about="cold sky and falling snow", layout="square", fx=["snow"], look="cold", amount=0.5,
                 scene=([(70, 90, 120), (130, 150, 175), (200, 210, 222)], [(120, 138, 158), (74, 92, 114), (36, 48, 66)], 0.45)),
    "rain": dict(about="grey-blue rain", layout="tall", fx=["rain"], look="cold", amount=0.7,
                 scene=([(28, 36, 48), (60, 74, 88), (104, 116, 124)], [(54, 66, 76), (34, 44, 52), (16, 22, 28)], 0.5)),
    "rose": dict(about="pink sky and falling petals", layout="full", fx=["petals"], look="rose", amount=0.35,
                 scene=([(120, 70, 100), (226, 140, 150), (255, 214, 196)], [(160, 90, 112), (110, 56, 80), (56, 26, 44)], 0.48)),
    "ember": dict(about="dark red dusk and rising sparks", layout="tall", fx=["embers"], look="ember", amount=0.5,
                  scene=([(20, 8, 12), (90, 28, 24), (210, 96, 48)], [(70, 26, 24), (40, 14, 16), (16, 6, 8)], 0.56)),
}


def split_rows(line, limit=17):
    """Break a long line into two rows of similar length."""
    words = line.split()
    if len(line.replace("*", "")) <= limit or len(words) < 2:
        return [line]
    size = lambda ws: len(" ".join(ws).replace("*", ""))
    cut = min(range(1, len(words)), key=lambda i: max(size(words[:i]), size(words[i:])))
    return [" ".join(words[:cut]), " ".join(words[cut:])]


def build(text, media, style, font="Great Vibes"):
    """Return a reel config. Each line of text gets its own shot."""
    s = STYLES[style]
    parts = [p.strip() for p in text.replace("\n", "/").split("/") if p.strip()]
    if not parts:
        raise ValueError("There is no text to show.")
    at, shots, lines = 0.0, [], []
    for i, part in enumerate(parts):
        seconds = max(2.8, 1.8 + 0.42 * len(part.split())) + (1.4 if i == len(parts) - 1 else 0)
        a, b = ([0.45, 0.5, 1.0], [0.55, 0.5, 1.12]) if i % 2 == 0 else ([0.55, 0.5, 1.12], [0.45, 0.5, 1.0])
        shot = {"at": round(at, 2), "src": media[i % len(media)], "from": a, "to": b, "fx": s["fx"]}
        if s["look"]:
            shot.update(look=s["look"], amount=s["amount"])
        shots.append(shot)
        lines.append({"at": round(at + 0.4, 2), "until": round(at + seconds - 0.1, 2), "rows": split_rows(part)})
        at += seconds
    return {"layout": s["layout"], "font": font, "size": 130, "text_y": 0.48, "length": round(at + 0.3, 2), "shots": shots, "lines": lines}


def main():
    styles = "\n".join(f"  {name:8}{s['about']}" for name, s in STYLES.items())
    p = argparse.ArgumentParser(description="Make a silent vertical reel from one command.", epilog="styles:\n" + styles,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("text", help='lines separated by "/", with *stars* around gold words')
    p.add_argument("media", nargs="*", help="your pictures or clips (optional)")
    p.add_argument("--style", choices=STYLES, default="sunset")
    p.add_argument("--font", default="Great Vibes", help="an installed font")
    p.add_argument("-o", "--output", default="reel.mp4")
    p.add_argument("--sheet", action="store_true", help="save a quick preview picture (.jpg) instead of a video")
    p.add_argument("--save-config", metavar="FILE", help="also save the config, to fine-tune it later (needs your own media)")
    a = p.parse_args()
    if a.save_config and not a.media:
        p.error("--save-config needs your own pictures or clips")
    missing = [m for m in a.media if not os.path.isfile(m)]
    if missing:
        p.error("file not found: " + ", ".join(missing))

    with tempfile.TemporaryDirectory() as tmp:
        media = [os.path.abspath(m) for m in a.media]
        if not media:
            from backgrounds import landscape
            sky, hills, height = STYLES[a.style]["scene"]
            for i, x in enumerate((0.62, 0.32, 0.5)):
                media.append(os.path.join(tmp, f"bg{i}.png"))
                landscape(media[-1], sky, hills, (x, height), i + 1)
        try:
            cfg = build(a.text, media, a.style, a.font)
        except ValueError as e:
            p.error(str(e))
        path = os.path.join(tmp, "config.json")
        for target in [path] + ([a.save_config] if a.save_config else []):
            with open(target, "w", encoding="utf-8") as f:
                json.dump(cfg, f, indent=2, ensure_ascii=False)
        out = os.path.abspath(a.output)
        if a.sheet and not out.lower().endswith((".jpg", ".png")):
            out = os.path.splitext(out)[0] + ".jpg"
        cmd = [sys.executable, os.path.join(HERE, "reel.py"), path] + (["--sheet", out] if a.sheet else [out])
        code = subprocess.call(cmd)
        if code == 0 and a.sheet:
            print("preview saved to", out)
        return code


if __name__ == "__main__":
    sys.exit(main())
