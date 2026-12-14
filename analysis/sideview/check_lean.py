"""Task III: how much do painted verticals lean, and do level lines of the house front slope?

Tracks straight edges in the painting (sub-pixel position of the strongest step across the edge,
row by row or column by column) and fits a line to each. Writes lean_check.json.

Result: the verticals of the house lean about 0.006 px per px to the left going up; the edges
of the painted panel, the gate and the left building do not. The level lines of the house front
slope the other way and far less. So the lean is a property of how the house is drawn, not of
the photograph, and it is a shear, not a rotation. elev.py builds it into the camera.

Usage: python check_lean.py
"""
import json
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter

HERE = Path(__file__).resolve().parent
IMAGE = HERE.parents[1] / "The_Annunciation,_with_Saint_Emidius_-_Carlo_Crivelli_-_National_Gallery.jpg"

# name, x near the edge, first row, last row, group
VERTICALS = [
    ("panel, left edge", 31, 600, 3900, "panel"),
    ("panel, right edge", 2970, 600, 3900, "panel"),
    ("left building, far corner", 346, 1400, 2680, "other buildings"),
    ("gate, left pier, outer edge", 399, 1650, 2250, "other buildings"),
    ("gate, left pier, inner edge", 549, 1900, 2420, "other buildings"),
    ("gate, right pier, inner edge", 1036, 2150, 2420, "other buildings"),
    ("house, far corner of the street wall", 1056, 2110, 2530, "house street wall"),
    ("street door, far edge of the frame", 1097, 2060, 2500, "house street wall"),
    ("street door, far jamb", 1110, 2080, 2500, "house street wall"),
    ("street door, near jamb", 1137, 2080, 2500, "house street wall"),
    ("street door, near edge of the frame", 1161, 2060, 2500, "house street wall"),
    ("street window, far edge of the frame", 1300, 1900, 2850, "house street wall"),
    ("street window, far jamb", 1332, 1950, 2800, "house street wall"),
    ("street window, near jamb", 1394, 1950, 2800, "house street wall"),
    ("street window, near edge of the frame", 1444, 1880, 2880, "house street wall"),
    ("house, near corner of the street wall", 1553, 2000, 3800, "house street wall"),
    ("front, left pilaster, left edge of the shaft", 1594, 2000, 3700, "house front"),
    ("front, left pilaster, right edge of the shaft", 1823, 2000, 3700, "house front"),
    ("front, right edge of the doorway", 2543, 2000, 3700, "house front"),
    ("front, right pilaster, left edge of the shaft", 2724, 2000, 3700, "house front"),
]
# name, y near the edge, first column, last column
LEVELS = [
    ("front entablature, line 1", 1456, 1620, 2940), ("front entablature, line 2", 1467, 1620, 2940),
    ("front entablature, line 3", 1493, 1620, 2940), ("front entablature, line 4", 1515, 1620, 2940),
    ("front entablature, line 5", 1566, 1620, 2940), ("front entablature, line 6", 1574, 1620, 2940),
    ("doorway sill, upper edge", 3856, 1870, 2700), ("doorway sill, lower edge", 3896, 1870, 2700),
    ("ledge, front edge under the house", 3974, 1870, 2700),
]


def track(g, pos, a0, a1, half=9, min_step=1.0):
    """Edge that runs along the first image axis of g near position pos (second axis), from a0 to a1.
    Returns centre, slope (second axis per first axis), rms and the share of rows used."""
    rows = np.arange(a0, a1, 3)
    a, b = float(pos), 0.0
    for _ in range(4):
        ps, rr = [], []
        for r in rows:
            lo = int(round(a + b * r)) - half
            seg = np.abs(g[r, lo:lo + 2 * half + 1])
            i = int(np.argmax(seg))
            if 0 < i < len(seg) - 1 and seg[i] > min_step:
                d = (seg[i - 1] - seg[i + 1]) / (2 * (seg[i - 1] - 2 * seg[i] + seg[i + 1]) + 1e-9)
                ps.append(lo + i + d)
                rr.append(r)
        ps, rr = np.array(ps), np.array(rr)
        if len(ps) < 20:
            return None
        for _ in range(5):                               # robust straight-line fit
            b, a = np.polyfit(rr, ps, 1)
            res = ps - (a + b * rr)
            keep = np.abs(res) < max(1.5, 2.0 * np.std(res))
            ps, rr = ps[keep], rr[keep]
        half = max(4, half - 2)
    res = ps - (a + b * rr)
    return a + b * (a0 + a1) / 2, float(b), float(np.std(res)), len(ps) / len(rows)


def main():
    im = np.asarray(Image.open(IMAGE).convert("L"), float)
    gx = np.gradient(gaussian_filter(im, (4.0, 1.2)), axis=1)        # steps across vertical edges
    gy = np.gradient(gaussian_filter(im, (1.2, 4.0)), axis=0).T      # steps across level edges, transposed
    out = {"how": "slope of a straight line fitted to each tracked edge; verticals: px of x per px of y "
                  "(positive = the top leans to the left); level lines: px of y per px of x (positive = the right end is lower)",
           "verticals": [], "level_lines": []}
    print("verticals (px of x per 1000 px of y; positive: the top leans left)")
    for name, x, y0, y1, group in VERTICALS:
        t = track(gx, x, y0, y1)
        if t:
            out["verticals"].append({"edge": name, "group": group, "x": round(t[0], 1), "rows": [y0, y1],
                                     "lean_px_per_px": round(t[1], 5), "degrees": round(float(np.degrees(np.arctan(t[1]))), 2),
                                     "rms_px": round(t[2], 2), "share_of_rows_used": round(t[3], 2)})
            print(f"  {name:46s} x {t[0]:7.1f}  {t[1] * 1000:+6.2f}  rms {t[2]:.2f}")
    print("level lines of the house front (px of y per 1000 px of x; positive: the right end is lower)")
    for name, y, x0, x1 in LEVELS:
        t = track(gy, y, x0, x1, half=7)
        if t:
            out["level_lines"].append({"edge": name, "y": round(t[0], 1), "columns": [x0, x1], "slope_px_per_px": round(t[1], 5),
                                       "rms_px": round(t[2], 2), "share_of_columns_used": round(t[3], 2)})
            print(f"  {name:46s} y {t[0]:7.1f}  {t[1] * 1000:+6.2f}  rms {t[2]:.2f}")
    summary = {}
    for group in ("panel", "other buildings", "house street wall", "house front"):
        v = [e["lean_px_per_px"] for e in out["verticals"] if e["group"] == group]
        summary[group] = {"edges": len(v), "mean": round(float(np.mean(v)), 4), "min": round(min(v), 4), "max": round(max(v), 4)}
    lv = [e["slope_px_per_px"] for e in out["level_lines"]]
    summary["level lines of the house front"] = {"edges": len(lv), "mean": round(float(np.mean(lv)), 4), "min": round(min(lv), 4), "max": round(max(lv), 4)}
    out["summary"] = summary
    out["lean_used_in_elev_py"] = 0.006
    (HERE / "lean_check.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
