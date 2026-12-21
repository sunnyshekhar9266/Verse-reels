"""Checks the ready-made styles. Run: python3 tests/test_quick.py"""
import os
import subprocess
import sys
import tempfile

import cv2

SCRIPTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts")
sys.path.insert(0, SCRIPTS)
from check_config import problems
from quick import STYLES, build, split_rows


def test_styles_build_valid_configs():
    with tempfile.TemporaryDirectory() as d:
        open(os.path.join(d, "a.png"), "w").close()
        for style in STYLES:
            cfg = build("one / two words / a much longer third line here", ["a.png"], style)
            assert problems(cfg, d) == [], (style, problems(cfg, d))
            assert len(cfg["shots"]) == len(cfg["lines"]) == 3


def test_split_rows():
    assert split_rows("short line") == ["short line"]
    assert split_rows("a much longer line of text") == ["a much longer", "line of text"]


def test_empty_text():
    try:
        build(" / ", ["a.png"], "sunset")
    except ValueError:
        return
    raise AssertionError("empty text must be refused")


def test_command():
    with tempfile.TemporaryDirectory() as d:
        out = os.path.join(d, "p.jpg")
        subprocess.check_call([sys.executable, os.path.join(SCRIPTS, "quick.py"), "Hello / *there*", "--style", "snow", "--sheet", "-o", out])
        assert cv2.imread(out) is not None


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
    print("ok")
