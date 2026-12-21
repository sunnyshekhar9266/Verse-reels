"""Checks that config mistakes are reported. Run: python3 tests/test_config.py"""
import os
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from check_config import problems


def config(**changes):
    cfg = {"length": 5, "shots": [{"at": 0, "src": "a.png", "fx": "snow"}],
           "lines": [{"at": 0, "until": 4, "rows": ["hello"]}]}
    cfg.update(changes)
    return cfg


def test_problems():
    with tempfile.TemporaryDirectory() as d:
        open(os.path.join(d, "a.png"), "w").close()
        assert problems(config(), d) == []
        cases = [
            (config(length=0), "length"),
            (config(layout="round"), "unknown layout"),
            (config(shots=[]), "at least one picture"),
            (config(shots=[{"at": 1, "src": "a.png"}]), "must be 0"),
            (config(shots=[{"at": 0, "src": "no.png"}]), "file not found"),
            (config(shots=[{"at": 0, "src": "a.png", "fx": "snoww"}]), "unknown fx"),
            (config(shots=[{"at": 0, "src": "a.png", "look": "blue"}]), "unknown look"),
            (config(lines=[{"at": 3, "until": 2, "rows": ["x"]}]), "later than"),
            (config(lines=[{"at": 0, "until": 2, "rows": []}]), "list of text"),
        ]
        for cfg, expected in cases:
            found = problems(cfg, d)
            assert len(found) == 1 and expected in found[0], (expected, found)


if __name__ == "__main__":
    test_problems()
    print("ok")
