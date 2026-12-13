"""Measure the linear perspective of the painting from its pixels only.

No outside data is used: the only input is the image file in the repository root.

Steps
  1. Pixels on straight features.
       edges  - Gaussian-derivative gradient, thinned to local maxima, kept where the
                local gradient direction is coherent (straight edges, not texture);
       ridges - thin dark lines (pavement and brick joints) from the Hessian.
  2. First estimate of the central vanishing point: every oblique edge pixel votes for
     the points its direction passes through (coarse-to-fine grid search).
  3. Lines. Pixels whose direction passes within CAND_DEG of the first estimate seed
     lines; each line is then grown along itself over ALL pixels and fitted freely by
     total least squares. No line is forced through the vanishing point.
  4. Each line is assigned to a building element by where it lies (table GROUPS).
  5. Vanishing point: weighted least-squares intersection of the lines with outlier
     rejection, for all elements together and for each element alone.
  6. Frontal lines: tilt of long horizontals and verticals.
  7. Pavement: rows of joints, row spacing against the horizon, tile width, and the
     distance points that follow if the tiles are square.

Writes measurements.json and lines.csv next to this file (or into the folder given).

Usage: python measure.py [output folder]
"""
import csv
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from scipy.optimize import least_squares

ROOT = Path(__file__).resolve().parents[2]
IMAGE = ROOT / "The_Annunciation,_with_Saint_Emidius_-_Carlo_Crivelli_-_National_Gallery.jpg"

CAND_DEG = 4.0     # seeds may point this far from the first estimate
MIN_EXTENT = 110   # shortest line kept, px
USE_EXTENT = 150   # shortest line used for the vanishing point, px

# Building elements. Each line is assigned by the position of its midpoint (see classify()).
GROUPS = [
    ("left_building", "A", "Left building: eaves, cornices, string courses"),
    ("far_strip", "B", "Grey wall strip at top centre (x 900-1090)"),
    ("facade_upper", "C", "Right building, street side: upper wall edges"),
    ("facade_entablature", "D", "Right building, street side: cornice, frieze, architrave"),
    ("loggia_side", "E", "Loggia: parapet and pier on the street side"),
    ("loggia_ceiling", "F", "Loggia: ceiling beams"),
    ("room", "G", "Virgin's room: ceiling beams, door head, bed, lectern base"),
    ("street_wall", "H", "Right building, street side below the cornice: sill, bricks, wall foot"),
    ("pavement", "J", "Pavement joints"),
    ("background", "K", "Far buildings on the left of the street"),
]


def load_grey():
    rgb = np.asarray(Image.open(IMAGE).convert("RGB"), dtype=np.float32)
    return rgb @ np.array([0.299, 0.587, 0.114], dtype=np.float32)


def thin(strength, across_angle):
    """Keep pixels that are local maxima of strength across the feature."""
    q = np.round(np.mod(across_angle, np.pi) / (np.pi / 4)).astype(np.int8) % 4
    keep = np.zeros(strength.shape, bool)
    for k, (dy, dx) in enumerate([(0, 1), (1, 1), (1, 0), (1, -1)]):
        keep |= (q == k) & (strength >= np.roll(strength, (dy, dx), (0, 1))) \
                         & (strength >= np.roll(strength, (-dy, -dx), (0, 1)))
    return keep


def edge_pixels(grey, sigma=1.5):
    gx = ndi.gaussian_filter(grey, sigma, order=(0, 1))
    gy = ndi.gaussian_filter(grey, sigma, order=(1, 0))
    mag = np.hypot(gx, gy)
    ang = np.arctan2(gy, gx)
    c2 = ndi.uniform_filter(np.cos(2 * ang) * mag, 9)
    s2 = ndi.uniform_filter(np.sin(2 * ang) * mag, 9)
    coherence = np.hypot(c2, s2) / (ndi.uniform_filter(mag, 9) + 1e-6)
    mask = thin(mag, ang) & (mag > np.percentile(mag, 68)) & (coherence > 0.85)
    ys, xs = np.nonzero(mask)
    m = mag[ys, xs]
    return {"x": xs.astype(float), "y": ys.astype(float), "tx": -gy[ys, xs] / m, "ty": gx[ys, xs] / m}


def ridge_pixels(grey, sigma=2.0):
    hxx = ndi.gaussian_filter(grey, sigma, order=(0, 2))
    hyy = ndi.gaussian_filter(grey, sigma, order=(2, 0))
    hxy = ndi.gaussian_filter(grey, sigma, order=(1, 1))
    half_tr, d = (hxx + hyy) / 2, np.sqrt(((hxx - hyy) / 2) ** 2 + hxy ** 2)
    l1 = half_tr + d                               # large and positive across a dark line
    th = 0.5 * np.arctan2(2 * hxy, hxx - hyy)      # direction across the line
    strength = l1 * sigma ** 2
    mask = thin(strength, th) & (strength > 6.0) & (l1 > 3 * np.abs(half_tr - d))
    ys, xs = np.nonzero(mask)
    return {"x": xs.astype(float), "y": ys.astype(float), "tx": -np.sin(th[ys, xs]), "ty": np.cos(th[ys, xs])}


def deviation_deg(p, v):
    """Angle between each pixel's direction and the direction from the pixel to v; and the distance to v."""
    dx, dy = v[0] - p["x"], v[1] - p["y"]
    r = np.hypot(dx, dy) + 1e-9
    return np.degrees(np.arcsin(np.clip(np.abs(dx * p["ty"] - dy * p["tx"]) / r, 0, 1))), r


def direction_deg(p):
    return np.degrees(np.arctan2(p["ty"], p["tx"])) % 180


def vote_vanishing_point(shape, p, rng):
    a = direction_deg(p)
    idx = np.nonzero((np.minimum(a, 180 - a) > 2.5) & (np.abs(a - 90) > 2.5))[0]
    idx = rng.choice(idx, size=min(60000, len(idx)), replace=False)
    q = {k: v[idx] for k, v in p.items()}

    def best(xr, yr, tol):
        top = (-1, 0.0, 0.0)
        for vy in yr:
            for vx in xr:
                dev, r = deviation_deg(q, (vx, vy))
                n = int(((dev < tol) & (r > 60)).sum())
                if n > top[0]:
                    top = (n, vx, vy)
        return top[1], top[2]

    h, w = shape
    vx, vy = best(np.arange(-w, 2 * w, 40.0), np.arange(-0.25 * h, 1.25 * h, 40.0), 1.0)
    vx, vy = best(np.arange(vx - 60, vx + 61, 6.0), np.arange(vy - 60, vy + 61, 6.0), 0.6)
    return best(np.arange(vx - 9, vx + 9.1, 1.5), np.arange(vy - 9, vy + 9.1, 1.5), 0.4)


def grow_lines(shape, p, cand, min_extent, gap, region=None):
    """Seed lines from connected runs of candidate pixels, grow each along itself, fit freely.

    Returns rows [x1, y1, x2, y2, cx, cy, ux, uy, extent, n_pixels, rms].
    """
    x, y, tx, ty = p["x"], p["y"], p["tx"], p["ty"]
    if region is not None:
        inside = (x >= region[0]) & (x < region[2]) & (y >= region[1]) & (y < region[3])
        x, y, tx, ty, cand = x[inside], y[inside], tx[inside], ty[inside], cand[inside]
    h, w = shape
    xc, yc = x[cand], y[cand]
    grid = np.zeros((h, w), bool)
    grid[yc.astype(int), xc.astype(int)] = True
    lab, n = ndi.label(ndi.binary_dilation(grid, np.ones((3, 3), bool)), structure=np.ones((3, 3), bool))
    li = lab[yc.astype(int), xc.astype(int)]
    cnt = np.bincount(li, minlength=n + 1).astype(float)
    cnt[cnt == 0] = 1
    mx, my = np.bincount(li, xc, n + 1) / cnt, np.bincount(li, yc, n + 1) / cnt
    cxx = np.bincount(li, xc * xc, n + 1) / cnt - mx * mx
    cyy = np.bincount(li, yc * yc, n + 1) / cnt - my * my
    cxy = np.bincount(li, xc * yc, n + 1) / cnt - mx * my
    tr, det = cxx + cyy, cxx * cyy - cxy * cxy
    disc = np.sqrt(np.maximum(tr * tr / 4 - det, 0))
    length, rms = np.sqrt(12 * (tr / 2 + disc)), np.sqrt(np.maximum(tr / 2 - disc, 0))
    phi = 0.5 * np.arctan2(2 * cxy, cxx - cyy)
    ok = (length >= 30) & (rms <= 1.2) & (cnt >= 0.5 * length)
    ok[0] = False
    seeds = np.stack([mx, my, np.cos(phi), np.sin(phi), cnt], 1)[ok]
    seeds = seeds[np.argsort(-seeds[:, 4])]

    claimed = np.zeros(len(x), bool)
    lines = []
    for s in seeds:
        fit = fit_along(x, y, tx, ty, s[:2], s[2:4], gap)
        if fit is None:
            continue
        c, u, t0, t1, sel, rms_ = fit
        ext = t1 - t0
        if ext < min_extent or len(sel) < 0.3 * ext or rms_ > 1.3 or claimed[sel].mean() > 0.5:
            continue
        claimed[sel] = True
        lines.append([c[0] + u[0] * t0, c[1] + u[1] * t0, c[0] + u[0] * t1, c[1] + u[1] * t1,
                      c[0], c[1], u[0], u[1], ext, len(sel), rms_])
    return np.array(lines).reshape(-1, 11)


def fit_along(x, y, tx, ty, c, u, gap, band=3.0, ang=3.0, iters=4):
    """Collect pixels near the line (c, u) that run along it, without gaps longer than `gap`; refit; repeat."""
    c, u = np.array(c, float), np.array(u, float)
    sel, w = None, None
    for _ in range(iters):
        dist = (x - c[0]) * -u[1] + (y - c[1]) * u[0]
        idx = np.nonzero(np.abs(dist) < band)[0]
        idx = idx[np.abs(tx[idx] * u[0] + ty[idx] * u[1]) > np.cos(np.radians(ang))]
        if len(idx) < 20:
            return None
        t = (x[idx] - c[0]) * u[0] + (y[idx] - c[1]) * u[1]
        order = np.argsort(t)
        t, idx = t[order], idx[order]
        k = min(max(np.searchsorted(t, 0.0), 0), len(t) - 1)
        lo = hi = k
        while lo > 0 and t[lo] - t[lo - 1] <= gap:
            lo -= 1
        while hi < len(t) - 1 and t[hi + 1] - t[hi] <= gap:
            hi += 1
        idx = idx[lo:hi + 1]
        if len(idx) < 20:
            return None
        c = np.array([x[idx].mean(), y[idx].mean()])
        w, vec = np.linalg.eigh(np.cov(np.stack([x[idx] - c[0], y[idx] - c[1]])))
        u = vec[:, 1] if vec[:, 1] @ u >= 0 else -vec[:, 1]
        sel, band = idx, 2.5
    t = (x[sel] - c[0]) * u[0] + (y[sel] - c[1]) * u[1]
    return c, u, t.min(), t.max(), sel, float(np.sqrt(max(w[0], 0)))


def drop_duplicates(lines):
    """An edge line and a ridge line can follow the same feature; keep the one with more pixels."""
    keep = []
    for i in np.argsort(-lines[:, 9]):
        l = lines[i]
        dup = False
        for j in keep:
            m = lines[j]
            perp = abs((l[4] - m[4]) * -m[7] + (l[5] - m[5]) * m[6])
            along = abs((l[4] - m[4]) * m[6] + (l[5] - m[5]) * m[7])
            if perp < 3.0 and abs(l[6] * m[7] - l[7] * m[6]) < 0.01 and along < (l[8] + m[8]) / 2:
                dup = True
                break
        if not dup:
            keep.append(i)
    return lines[sorted(keep)]


def miss_px(lines, v):
    """Signed perpendicular distance from point v to each line."""
    return -lines[:, 7] * (v[0] - lines[:, 4]) + lines[:, 6] * (v[1] - lines[:, 5])


def wall_foot_x(y):
    """Approximate x of the foot of the right-hand street wall at height y (separates wall from pavement)."""
    return 1548 - 0.473 * (3880 - y)


def classify(line, is_ridge, v):
    cx, cy = line[4], line[5]
    ang = np.degrees(np.arctan2(line[7], line[6])) % 180
    flat = min(ang, 180 - ang)
    if flat < 3 and abs(cy - v[1]) < 250:
        return "excluded: frontal line near the horizon"
    if 1780 < cx < 2010 and 2950 < cy < 3100:
        return "excluded: sloping top of the lectern"
    if 2500 < cx < 2800 and 3700 < cy < 3950:
        return "excluded: open door leaf"
    if cx < 330 and 2450 < cy < 2650:
        return "excluded: stair parapet on the left"
    if 380 < cx < 1000 and 1700 < cy < 2450:
        return "background"
    if 380 < cx < 650 and 600 < cy < 1100:
        return "background"
    if cx < 700 and cy < 1800:
        return "left_building"
    if 900 < cx < 1090 and cy < 800 and ang < 100:
        return "far_strip"
    if 1000 < cx < 1340 and cy < 1000:
        return "facade_upper"
    if 1000 < cx < 1560 and 1000 <= cy < 2120:
        return "facade_entablature"
    if 1380 < cx < 1700 and cy < 1000:
        return "loggia_side"
    if cx >= 1900 and cy < 700:
        return "loggia_ceiling"
    if cx >= 1700 and 1650 < cy < 3950:
        return "room"
    if cy >= 2120 and cx < 1700:
        if cx >= wall_foot_x(cy) - 15:
            return "street_wall"
        if is_ridge and cy > 2600:
            return "pavement"
    return "unassigned"


def intersect(lines, trim=2.5, rounds=10):
    """Weighted least-squares common point; lines missing by more than trim x MAD-sigma are rejected.

    Returns point, 2x2 covariance, signed miss of every line, mask of lines used.
    """
    nx, ny = -lines[:, 7], lines[:, 6]
    c = nx * lines[:, 4] + ny * lines[:, 5]
    wgt = np.minimum(lines[:, 8], 1000.0)  # a longer line fixes its direction better
    use = np.ones(len(lines), bool)
    sol = np.zeros(2)
    miss = np.zeros(len(lines))
    for _ in range(rounds):
        a = np.stack([nx, ny], 1)[use] * wgt[use, None]
        sol, *_ = np.linalg.lstsq(a, c[use] * wgt[use], rcond=None)
        miss = nx * sol[0] + ny * sol[1] - c
        sigma = 1.4826 * np.median(np.abs(miss[use] - np.median(miss[use])))
        new = np.abs(miss) < trim * max(sigma, 1.5)
        if (new == use).all():
            break
        use = new
    a = np.stack([nx, ny], 1)[use]
    if use.sum() >= 3:
        s2 = (wgt[use] ** 2 * miss[use] ** 2).sum() / (use.sum() - 2)
        cov = s2 * np.linalg.inv((a * wgt[use, None] ** 2).T @ a)
    else:
        cov = np.full((2, 2), np.nan)
    return sol, cov, miss, use


def tilt_deg(lines, vertical):
    a = np.degrees(np.arctan2(lines[:, 7], lines[:, 6]))
    return a % 180 - 90 if vertical else (a + 90) % 180 - 90


def weighted_median(values, weights):
    order = np.argsort(values)
    return float(values[order][np.searchsorted(np.cumsum(weights[order]), weights.sum() / 2)])


def frontal_summary(shape, edges, ridges):
    """Tilt of long horizontal and vertical lines, by region. Negative = turned anticlockwise on screen."""
    a = direction_deg(edges)
    hor = grow_lines(shape, edges, np.minimum(a, 180 - a) < 4, 300, 120)
    ver = grow_lines(shape, edges, np.abs(a - 90) < 4, 300, 120)
    ar = direction_deg(ridges)
    pav = grow_lines(shape, ridges, np.minimum(ar, 180 - ar) < 4, 60, 120, region=(0, 2600, 1500, 3960))
    th, tv, tp = tilt_deg(hor, False), tilt_deg(ver, True), tilt_deg(pav, False)

    def stat(lines, tilt, mask):
        if mask.sum() == 0:
            return None
        return {"n": int(mask.sum()), "median_tilt_deg": round(weighted_median(tilt[mask], lines[mask, 8]), 3)}

    hx, hy, vx, vy = hor[:, 4], hor[:, 5], ver[:, 4], ver[:, 5]
    out = {
        "horizontals, right building (x>1500, y<3900)": stat(hor, th, (hx > 1500) & (hy < 3900)),
        "horizontals, bottom band, left half (x<1400)": stat(hor, th, (hx < 1400) & (hy > 3940) & (hy < 4170)),
        "horizontals, bottom band, right half (x>1700)": stat(hor, th, (hx > 1700) & (hy > 3940) & (hy < 4170)),
        "pavement joints >= 400 px": stat(pav, tp, pav[:, 8] >= 400),
        "verticals, all": stat(ver, tv, np.ones(len(ver), bool)),
        "verticals, right building (x>1500, y>1500)": stat(ver, tv, (vx > 1500) & (vy > 1500)),
        "verticals, loggia (x>1380, y<600)": stat(ver, tv, (vx > 1380) & (vy < 600)),
        "verticals, left lower buildings (100<x<600, y>1700)": stat(ver, tv, (vx > 100) & (vx < 600) & (vy > 1700)),
    }
    return out, hor, ver, pav


def pavement_analysis(pav, lines, groups, v):
    """Rows of the pavement, their recession, tile width and the distance that square tiles imply."""
    # --- transversal joints: height of each at the x of the vanishing point
    tilt = tilt_deg(pav, False)
    long_tilt = weighted_median(tilt[pav[:, 8] >= 400], pav[pav[:, 8] >= 400, 8])
    rows = []
    for l, t in zip(pav, tilt):
        if l[4] > wall_foot_x(l[5]) or abs(t) > 1.5:
            continue  # on the wall, or not a joint
        use_t = t if l[8] >= 400 else long_tilt
        rows.append([l[5] + np.tan(np.radians(use_t)) * (v[0] - l[4]), l[8]])
    rows.sort(key=lambda r: -r[0])
    merged = []
    for r in rows:  # pieces of one joint on both sides of the figures
        if merged and abs(merged[-1][0] - r[0]) < 12:
            m = merged[-1]
            m[0] = (m[0] * m[1] + r[0] * r[1]) / (m[1] + r[1])
            m[1] += r[1]
        else:
            merged.append(list(r))
    y = np.array([m[0] for m in merged])
    # --- row numbers: front edge = 0; equal tiles give equal steps of 1/(y - horizon)
    inv = 1.0 / (y - v[1])
    step = inv[1] - inv[0]
    k = np.round((inv - inv[0]) / step).astype(int)

    fit = least_squares(lambda p: p[0] + 1.0 / (p[1] + p[2] * k) - y, [v[1], inv[0], step], x_scale=[1, 1e-4, 1e-5])
    yh, a, b = fit.x
    cov = np.linalg.inv(fit.jac.T @ fit.jac) * (fit.fun ** 2).sum() / max(len(y) - 3, 1)
    # the same with the horizon fixed at the vanishing point
    fit2 = least_squares(lambda p: v[1] + 1.0 / (p[0] + p[1] * k) - y, [inv[0], step], x_scale=[1e-4, 1e-5])
    a2, b2 = fit2.x

    # --- orthogonal joints (and the wall foot): x where each meets the front edge of the pavement
    y0 = y[0]
    pick = [(g == "pavement") or (g == "street_wall" and l[8] > 800 and l[5] > 3200) for g, l in zip(groups, lines)]
    orth = lines[pick]
    x0 = np.sort(orth[:, 4] + orth[:, 6] / orth[:, 7] * (y0 - orth[:, 5]))
    x0 = x0[np.concatenate([[True], np.diff(x0) > 40])]
    gaps = np.diff(x0)
    n_tiles = np.round(gaps / np.median(gaps))
    width = float(gaps.sum() / n_tiles.sum())
    # --- viewing distance if the tiles are square:
    #     width/(y0 - yh) = side/eye height   and   b = side/(distance * eye height)
    return {
        "row_y_at_vp_x": [round(float(t), 1) for t in y],
        "row_number": [int(t) for t in k],
        "row_fit_residual_px_horizon_fixed": [round(float(t), 1) for t in fit2.fun],
        "joint_tilt_deg_long_joints": round(long_tilt, 3),
        "horizon_y_from_rows_alone": round(float(yh), 1),
        "horizon_y_from_rows_sd": round(float(np.sqrt(cov[0, 0])), 1),
        "orthogonal_joint_x_at_front_edge": [round(float(t), 1) for t in x0],
        "front_edge_y": round(float(y0), 1),
        "tile_width_at_front_edge_px": round(width, 1),
        "tiles_between_measured_joints": [int(t) for t in n_tiles],
        "viewing_distance_px_if_square_tiles": round(float(width / (y0 - v[1]) / b2)),
        "viewing_distance_px_if_square_tiles_horizon_from_rows": round(float(width / (y0 - yh) / b)),
        "row_model_a": float(a2), "row_model_b": float(b2),
    }


def main():
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent
    out.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(0)
    grey = load_grey()
    shape = grey.shape
    edges, ridges = edge_pixels(grey), ridge_pixels(grey)
    print(f"edge pixels {len(edges['x'])}, ridge pixels {len(ridges['x'])}")

    v0 = vote_vanishing_point(shape, edges, rng)
    print(f"vanishing point by voting: ({v0[0]:.1f}, {v0[1]:.1f})")

    found = []
    for name, p in (("edge", edges), ("ridge", ridges)):
        dev, r = deviation_deg(p, v0)
        ls = grow_lines(shape, p, (dev < CAND_DEG) & (r > 40), MIN_EXTENT, 220)
        found.append(np.column_stack([ls, np.full(len(ls), name == "ridge")]))
    lines = drop_duplicates(np.concatenate(found))
    is_ridge = lines[:, 11] > 0
    groups = [classify(l, r, v0) for l, r in zip(lines, is_ridge)]
    keys = [g[0] for g in GROUPS]
    usable = np.array([g in keys for g in groups]) & (lines[:, 8] >= USE_EXTENT)

    v, cov, _, use = intersect(lines[usable])
    sd = np.sqrt(np.diag(cov))
    miss = miss_px(lines, v)
    dist = np.hypot(lines[:, 4] - v[0], lines[:, 5] - v[1])
    dev_deg = np.degrees(np.arctan2(miss, dist))
    used = np.zeros(len(lines), bool)
    used[np.nonzero(usable)[0][use]] = True
    print(f"lines {len(lines)}, assigned to elements and >= {USE_EXTENT} px: {usable.sum()}, kept: {use.sum()}")
    print(f"VANISHING POINT ({v[0]:.1f}, {v[1]:.1f})  formal sd ({sd[0]:.1f}, {sd[1]:.1f}) px")

    table = []
    for key, letter, label in GROUPS:
        m = np.array([g == key for g in groups]) & (lines[:, 8] >= USE_EXTENT)
        if m.sum() == 0:
            continue
        row = {"key": key, "letter": letter, "label": label, "n_lines": int(m.sum()),
               "total_length_px": round(float(lines[m, 8].sum())),
               "mean_miss_px": round(float(np.average(miss[m], weights=lines[m, 8])), 1),
               "rms_miss_px": round(float(np.sqrt(np.average(miss[m] ** 2, weights=lines[m, 8]))), 1),
               "mean_abs_dev_deg": round(float(np.average(np.abs(dev_deg[m]), weights=lines[m, 8])), 2),
               "max_abs_dev_deg": round(float(np.abs(dev_deg[m]).max()), 2)}
        ang = np.degrees(np.arctan2(lines[m, 7], lines[m, 6])) % 180
        if m.sum() >= 4 and ang.max() - ang.min() > 8:   # enough spread of directions to intersect alone
            gv, gcov, _, _ = intersect(lines[m])
            gsd = np.sqrt(np.diag(gcov))
            row["own_vp"] = [round(float(gv[0]), 1), round(float(gv[1]), 1)]
            row["own_vp_sd"] = [round(float(gsd[0]), 1), round(float(gsd[1]), 1)]
        table.append(row)
        print(f"  {letter} {label}: n={row['n_lines']} mean miss {row['mean_miss_px']:+.1f} px, "
              f"rms {row['rms_miss_px']:.1f} px, mean |dev| {row['mean_abs_dev_deg']:.2f} deg, "
              f"max {row['max_abs_dev_deg']:.2f} deg"
              + (f", own VP {row['own_vp']} +/- {row['own_vp_sd']}" if "own_vp" in row else ""))

    frontal, hor, ver, pav = frontal_summary(shape, edges, ridges)
    for kname, val in frontal.items():
        print(f"  {kname}: {val}")
    pavement = pavement_analysis(pav, lines, groups, v)
    for kname, val in pavement.items():
        print(f"  {kname}: {val}")

    with open(out / "lines.csv", "w", newline="") as f:
        wr = csv.writer(f)
        wr.writerow(["id", "source", "element", "x1", "y1", "x2", "y2", "extent_px", "n_pixels",
                     "rms_px", "miss_px", "deviation_deg", "used_for_vp"])
        for i, l in enumerate(lines):
            wr.writerow([i, "ridge" if is_ridge[i] else "edge", groups[i]] + [f"{t:.1f}" for t in l[:4]]
                        + [f"{l[8]:.0f}", int(l[9]), f"{l[10]:.2f}", f"{miss[i]:+.1f}", f"{dev_deg[i]:+.3f}", int(used[i])])
    result = {"image_size": [shape[1], shape[0]],
              "vp_by_voting": [float(v0[0]), float(v0[1])],
              "vp": [round(float(v[0]), 1), round(float(v[1]), 1)],
              "vp_formal_sd": [round(float(sd[0]), 1), round(float(sd[1]), 1)],
              "n_lines_found": int(len(lines)), "n_lines_assigned": int(usable.sum()), "n_lines_kept": int(use.sum()),
              "elements": table, "frontal": frontal, "pavement": pavement}
    (out / "measurements.json").write_text(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
