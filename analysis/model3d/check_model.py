"""Task VII: how well the 3D model, seen from the observer's eye, falls on the painting.

The model is rendered at the size of the painting with every part in a flat colour of its own (render.py, "id"), the house leaning as it is painted. Where two
parts meet, or a part ends, there is an edge of the model. At points along these edges the script looks across the edge, up to REACH px to each side, for the
nearest clear step in the painting that runs the same way, and takes the distance. As a control the same is done with the edges moved 20 px sideways and down:
the painting is full of edges, so many of those lie near one by chance, and only the difference from the control tells something. Cut-outs are left out (they are the painting) and so is everything assumed.

    blender -b analysis/model3d/crivelli_model.blend -P analysis/model3d/render.py -- ID.png observer 100 lean id
    python analysis/model3d/check_model.py ID.png            writes model_check.json and model_check.jpg
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.ndimage import binary_dilation, gaussian_filter, map_coordinates

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "sideview"))
import elev  # noqa: E402

REACH, N, STEP = 14, 24000, 9.0
idf = Path(sys.argv[1])
a = np.asarray(Image.open(idf).convert("RGB"), int)
k = np.rint(a / 17).astype(int)
ids = k[..., 0] + 16 * k[..., 1] + 256 * k[..., 2]
table = {int(q): v for q, v in json.loads(Path(str(idf) + ".json").read_text()).items()}
P = elev.painting()[17:4190, 31:2970]
im = np.stack([gaussian_filter(P[:, :, c], 1.0) for c in range(3)])
H, W = ids.shape
cut = np.isin(ids, [q for q, v in table.items() if v[3]])
near_cut = binary_dilation(cut, iterations=REACH + 3)
gx, gy = np.zeros((H, W)), np.zeros((H, W))
one = np.zeros((H, W), bool)
one[:, 1:] |= ids[:, 1:] != ids[:, :-1]
one[1:, :] |= ids[1:, :] != ids[:-1, :]
one[:20] = one[-20:] = False
one[:, :20] = one[:, -20:] = False
one &= ~near_cut & (ids > 0)
ys, xs = np.nonzero(one)
rng = np.random.default_rng(1)
pick = rng.permutation(len(ys))[:N]
ys, xs = ys[pick], xs[pick]
# direction across the edge: from the blurred outline of the part itself
dx, dy = np.empty(len(ys)), np.empty(len(ys))
for i, (y, x) in enumerate(zip(ys, xs)):
    w = (ids[y - 7:y + 8, x - 7:x + 8] == ids[y, x]).astype(float)
    c = np.arange(-7, 8)
    dx[i], dy[i] = (w * c[None]).sum(), (w * c[:, None]).sum()
n = np.hypot(dx, dy)
ok = n > 15
ys, xs, dx, dy = ys[ok], xs[ok], dx[ok] / n[ok], dy[ok] / n[ok]


def distances(sx=0, sy=0):
    """Distance to the nearest painted edge along the same direction (REACH + 1 where there is none)."""
    s = np.arange(-REACH - 1, REACH + 1.01, 0.5)
    lum = im.mean(0)
    tx, ty = -dy, dx                                  # along the edge: the step has to hold over 9 px of it
    prof = 0
    for u in (-4, -2, 0, 2, 4):
        X, Y = xs[:, None] + sx + s * dx[:, None] + u * tx[:, None], ys[:, None] + sy + s * dy[:, None] + u * ty[:, None]
        v = np.stack([map_coordinates(im[c], [Y, X], order=1, mode="nearest") for c in range(3)])
        prof = prof + (v[:, :, 3:] - v[:, :, :-3]) / 5
    g = np.sqrt((prof ** 2).mean(0))
    c = s[1:-2] + 0.25
    peak = (g[:, 1:-1] >= g[:, :-2]) & (g[:, 1:-1] > g[:, 2:]) & (g[:, 1:-1] > STEP)
    q = np.where(peak, np.abs(c[1:-1])[None], REACH + 1.0)
    return q.min(1), peak.any(1)


d, st = distances()
dc, sc = distances(20, 20)
clear = st
grp = np.array([table.get(int(q), ["", "", "?", 0])[2] for q in ids[ys, xs]])
row = lambda m: dict(points=int(m.sum()), median_px=round(float(np.median(d[m])), 1), within_2px=round(float((d[m] <= 2).mean()), 2), within_4px=round(float((d[m] <= 4).mean()), 2))      # noqa: E731
res = dict(about=__doc__.split("\n\n")[1].replace("\n", " "), all=row(clear), control=dict(median_px=round(float(np.median(dc[sc])), 1), within_2px=round(float((dc[sc] <= 2).mean()), 2), within_4px=round(float((dc[sc] <= 4).mean()), 2)),
           by_group={g: row(clear & (grp == g)) for g in sorted(set(grp)) if (clear & (grp == g)).sum() > 60})
by = {}
for q in np.unique(ids[ys, xs]):
    m_ = clear & (ids[ys, xs] == q)
    if m_.sum() >= 40:
        by.setdefault(table[int(q)][0], []).append((float(np.median(d[m_])), int(m_.sum())))
res["by_part"] = {k_: round(float(np.average([v[0] for v in vs], weights=[v[1] for v in vs])), 1) for k_, vs in sorted(by.items())}
(HERE / "model_check.json").write_text(json.dumps(res, indent=1), encoding="utf-8", newline="\n")
print({q: res[q] for q in ("all", "control", "by_group")})
print("parts over 3 px:", {q: v for q, v in res["by_part"].items() if v > 3})
red = np.zeros((H, W), bool)
red[:, 1:] |= ids[:, 1:] != ids[:, :-1]
red[1:, :] |= ids[1:, :] != ids[:-1, :]
red = binary_dilation(red & ~binary_dilation(cut, iterations=2), iterations=1)
o = P * 0.72 + 70
o[red] = (225, 20, 20)
Image.fromarray(o.clip(0, 255).astype(np.uint8)).resize((W // 2, H // 2), Image.LANCZOS).save(HERE / "model_check.jpg", quality=86)
