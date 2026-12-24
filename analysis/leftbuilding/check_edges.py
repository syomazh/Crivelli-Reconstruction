"""Task V: how far the measured outlines of the left building lie from the edges that are painted (Prompt 22).

Every measured straight line of elevation.json that the picture shows is projected onto the painting with the camera of
Task I. At points along it the script looks across the line, up to REACH px to each side, for the strongest step in the
colour, and takes the median of the offsets. A line passes if its median offset is at most LIMIT px. Lines whose points mostly
have no clear step (under MIN_STEP grey levels) are reported as "no clear edge". A line whose strongest step lies further off
but which has a step of its own (a local peak within 2 px) is reported as "own edge beside a stronger one". As a control the
same is done with every line moved 9 px sideways: the painting is full of edges, so many of those come within 3 px of one
by chance, and only the comparison with the control tells something. Writes edge_check.json. A few seconds.

    python analysis/leftbuilding/check_edges.py

The check says that a drawn line lies on a painted edge. It does not say that it is the right edge, nor anything about the
plane of the stone front, which the picture does not fix. A line within REACH of a stronger neighbour can be pulled to it.
"""
import json
import sys
from pathlib import Path

import numpy as np
from scipy.ndimage import gaussian_filter, map_coordinates

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "sideview"))
import elev  # noqa: E402

REACH, LIMIT, MIN_STEP = 6.0, 3.0, 6.0
data = json.loads((HERE / "elevation.json").read_text(encoding="utf-8"))
im = np.stack([gaussian_filter(elev.painting()[:3600, :700, c], 0.7) for c in range(3)])
x0, y0, x1, y1 = elev.PAINTED


def inside(poly, z, h):
    odd = False
    for (a, b), (c, d) in zip(poly, poly[1:] + poly[:1]):
        if (b > h) != (d > h) and z < a + (h - b) * (c - a) / (d - b):
            odd = not odd
    return odd


# what stands in front: the wing before the brick face; block, people and wing before the stone front (false_regions of the data)
wing = [r["poly"] for r in data["false_regions"] if "wing" in r["why"] and "brick" in r["why"]]
front = [r["poly"] for r in data["false_regions"] if "stone front" in r["why"]]
front += [r["poly"] for r in data["false_regions"] if r["why"].startswith(("the soffit", "displaced"))]


def segments(e):
    p = [tuple(q) for q in e["zh"]]
    if e["shape"] == "rect":
        (a, b), (c, d) = p
        return [((a, b), (c, b)), ((a, d), (c, d)), ((a, b), (a, d)), ((c, b), (c, d))]
    if e["shape"] == "polygon" and not e.get("open"):
        p = p + [p[0]]
    return list(zip(p[:-1], p[1:])) if e["shape"] in ("line", "polygon") else []


def check(shift=0.0):
    rows = []
    for e in data["elements"]:
        if e.get("no_overlay") or e.get("seen") == "none" or e["kind"] in ("hidden", "ground", "person", "bar", "pole"):
            continue
        X = e["plane_X"]
        for a, b in segments(e):
            pa, pb = np.array(elev.project(X, *a, 0.0)), np.array(elev.project(X, *b, 0.0))
            n = np.hypot(*(pb - pa))
            if n < 14:
                continue
            u = (pb - pa) / n
            nrm = np.array([-u[1], u[0]])
            s = np.arange(-REACH, REACH + 0.01, 0.25)
            off, step, own = [], [], []
            for t in np.linspace(0.06, 0.94, int(min(80, max(12, n / 3)))):
                z, h = a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1])
                q = pa + t * (pb - pa) + shift * nrm
                if not (x0 + 7 < q[0] < 690 and y0 + 7 < q[1] < 3590):
                    continue
                if any(inside(r, z, h) for r in (wing if X > -3.0 else front)):
                    continue
                c = np.stack([map_coordinates(im[k], [q[1] + s * nrm[1], q[0] + s * nrm[0]], order=1) for k in range(3)])
                g = np.sqrt((((c[:, 6:] - c[:, :-6]) ** 2).mean(0)))      # step over 1.5 px
                k = int(np.argmax(g))
                off.append(s[k + 3])
                step.append(g[k])
                w = g[1:-1]
                own.append(bool(np.any((np.abs(s[4:-4]) <= 2.0) & (w >= MIN_STEP) & (w >= g[:-2]) & (w >= g[2:]))))
            if len(off) < 6:
                continue
            off, step = np.array(off), np.array(step)
            good = step >= MIN_STEP
            med = float(np.median(off[good])) if good.sum() >= 5 else None
            ze = elev.D / (((a[0] + b[0]) / 2) + elev.Z0)
            rows.append(dict(part=e["id"], a=list(a), b=list(b), px_long=round(float(n), 1), points=len(off), clear=round(float(good.mean()), 2),
                             offset_px=None if med is None else round(med, 2), spread_px=round(float(np.percentile(np.abs(off[good] - med), 50)), 2) if med is not None else None,
                             offset_tiles=None if med is None else round(med / ze, 3),
                             result="no clear edge" if med is None or good.mean() < 0.5 else "on the edge" if abs(med) <= LIMIT else "own edge beside a stronger one" if np.mean(own) >= 0.6 else "off"))
    return rows


rows, control = check(), check(9.0)
res = [r["result"] for r in rows]


def share(rs, d):      # share of the lines whose median offset is at most d px
    return round(sum(r["offset_px"] is not None and abs(r["offset_px"]) <= d for r in rs) / len(rs), 2)


ok = np.array([abs(r["offset_px"]) for r in rows if r["result"] != "no clear edge"])
summary = dict(lines=len(rows), on_the_edge=res.count("on the edge"), own_edge_beside_a_stronger_one=res.count("own edge beside a stronger one"), off=res.count("off"), no_clear_edge=res.count("no clear edge"),
               median_offset_px=round(float(np.median(ok)), 2), p90_offset_px=round(float(np.percentile(ok, 90)), 2), limit_px=LIMIT,
               share_within_1px=share(rows, 1), share_within_2px=share(rows, 2),
               control_share_within_1px=share(control, 1), control_share_within_2px=share(control, 2), control_share_within_3px=share(control, 3),
               control_median_offset_px=round(float(np.median([abs(r["offset_px"]) for r in control if r["offset_px"] is not None])), 2))
(HERE / "edge_check.json").write_text(json.dumps(dict(about=__doc__.split("\n\n")[1], summary=summary, lines=rows), indent=1), encoding="utf-8", newline="\n")
print(summary)
for r in rows:
    if r["result"] != "on the edge":
        print(r["result"], r["part"], r["a"], r["b"], r["offset_px"], r["spread_px"], r["clear"])
