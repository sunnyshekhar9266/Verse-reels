"""Renders a one-second reel and checks size, frame rate, length and silence. Run: python3 tests/test_render.py"""
import json
import os
import subprocess
import sys
import tempfile

import cv2
import numpy as np

REEL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts", "reel.py")


def test_render():
    with tempfile.TemporaryDirectory() as d:
        cv2.imwrite(os.path.join(d, "bg.png"), np.full((1920, 1600, 3), 120, np.uint8))
        cfg, out = os.path.join(d, "c.json"), os.path.join(d, "o.mp4")
        with open(cfg, "w") as f:
            json.dump({"layout": "square", "length": 1, "shots": [{"at": 0, "src": "bg.png", "fx": "snow"}],
                       "lines": [{"at": 0.1, "until": 0.9, "rows": ["hello"]}]}, f)
        subprocess.check_call([sys.executable, REEL, cfg, out])
        info = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-show_streams", "-of", "json", out]))["streams"]
        assert [s["codec_type"] for s in info] == ["video"], "output must have no audio"
        v = info[0]
        assert (v["width"], v["height"], v["r_frame_rate"]) == (1080, 1920, "30/1")
        assert abs(float(v["duration"]) - 1) < 0.1


if __name__ == "__main__":
    test_render()
    print("ok")
