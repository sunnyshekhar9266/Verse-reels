"""Checks a reel config and explains problems in plain words before any rendering starts."""
import os
import shutil
import subprocess

LAYOUTS = {"square", "full", "tall", "wide"}
FX = {"rain", "glow", "stars", "dust", "embers", "snow", "petals", "redpetals", "leaves", "wheat"}
LOOKS = {"none", "gold", "dusk", "rose", "mist", "cold", "night", "ember", "mono"}


def _number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def problems(cfg, base):
    """Return a list of messages. An empty list means the config can be rendered."""
    out = []
    length = cfg.get("length")
    if not _number(length) or length <= 0:
        out.append('"length" must be a number of seconds above 0')
        length = None
    if cfg.get("layout", "square") not in LAYOUTS:
        out.append(f'unknown layout "{cfg["layout"]}", use one of: {", ".join(sorted(LAYOUTS))}')

    shots = cfg.get("shots") or []
    if not shots:
        out.append('"shots" needs at least one picture or video')
    last = None
    for i, s in enumerate(shots, 1):
        at = s.get("at")
        if not _number(at):
            out.append(f'shot {i}: "at" must be a number')
        else:
            if i == 1 and at != 0:
                out.append('shot 1: "at" must be 0')
            if last is not None and at <= last:
                out.append(f'shot {i}: "at" must be later than the shot before it')
            if length and at >= length:
                out.append(f"shot {i}: starts after the video ends")
            last = at
        src = s.get("src")
        if not src:
            out.append(f'shot {i}: "src" is missing')
        elif not os.path.isfile(src if os.path.isabs(src) else os.path.join(base, src)):
            out.append(f"shot {i}: file not found: {src}")
        fx = s.get("fx", [])
        for name in [fx] if isinstance(fx, str) else fx:
            if name not in FX:
                out.append(f'shot {i}: unknown fx "{name}", use one of: {", ".join(sorted(FX))}')
        if s.get("look") and s["look"] not in LOOKS:
            out.append(f'shot {i}: unknown look "{s["look"]}", use one of: {", ".join(sorted(LOOKS))}')

    lines = cfg.get("lines") or []
    if not lines:
        out.append('"lines" needs at least one line of text')
    for i, l in enumerate(lines, 1):
        if not _number(l.get("at")) or not _number(l.get("until")):
            out.append(f'line {i}: "at" and "until" must be numbers')
        elif l["until"] <= l["at"]:
            out.append(f'line {i}: "until" must be later than "at"')
        if not l.get("rows") or not all(isinstance(r, str) and r.strip() for r in l["rows"]):
            out.append(f'line {i}: "rows" must be a list of text')
    return out


def font_missing(name):
    """True only when fontconfig is available and does not know the font."""
    if not shutil.which("fc-list"):
        return False
    found = subprocess.run(["fc-list", ":", "family"], capture_output=True, text=True).stdout
    return name.lower() not in {f.strip().lower() for row in found.splitlines() for f in row.split(",")}
