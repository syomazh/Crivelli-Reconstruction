"""Check the pavement against the perspective construction, from the pixels only.

Four questions:
  1. Do the orthogonal joints of the pavement really converge on the vanishing point V?
  2. Which transversal joints (rows) can be measured, and do they follow one grid?
  3. Do the diagonals of the tiles converge on the distance points D1 and D2?
  4. Does the strip of pavement beyond the figures continue the near pavement?

Method. Each joint is a thin dark line. I read two rough points on every visible joint
from enlarged, gridded crops of the painting (table SEEDS below). The script then takes
the dark-line pixels within a few pixels of that rough line and fits a straight line to
them by total least squares, so the result does not depend on how well I read the seed.
Tile corners are intersections of fitted joints; near a corner the transversal joint is
fitted locally (within +/-220 px), because the long joints are not perfectly straight.

Reads measurements.json (for V). Writes floor_check.json.

Usage: python check_floor.py [folder]
"""
import json
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import least_squares

from measure import load_grey, ridge_pixels

# Rough readings (x, y) of two points on each visible joint. c = column, r = row.
# Columns: 0 is the left-most joint at the front edge; 4 is the foot of the house wall;
# -1 is one more joint to the left, visible only between rows 4 and 5.
ORTH_SEEDS = {
    -1: ((105, 3225), (185, 3130)),
    0: ((28, 3885), (168, 3560)),
    1: ((403, 3886), (457, 3650)),
    2: ((785, 3886), (786, 3665)),
    3: ((1137, 3795), (1058, 3462)),
    4: ((1537, 3880), (1222, 3200)),
}
# Rows: 0 is the front edge of the pavement. Each row is listed as its visible pieces.
ROW_SEEDS = {
    0: [((35, 3894), (1040, 3889)), ((1230, 3888), (1535, 3886))],
    1: [((30, 3662), (500, 3659)), ((690, 3657), (1433, 3654))],
    2: [((30, 3490), (113, 3489)), ((1050, 3480), (1352, 3478))],
    3: [((70, 3355), (268, 3352)), ((1150, 3346), (1290, 3345))],
    4: [((118, 3249), (335, 3247)), ((1185, 3237), (1238, 3237))],
    5: [((100, 3163), (300, 3160))],
    6: [((265, 3088), (335, 3088))],
    7: [((300, 3026), (362, 3026))],
    8: [((310, 2971), (355, 2971))],
}
# Beyond the figures the pavement shows again, with every joint visible, as far as a step at y = 2626.
# The joints are listed from near to far; each as its piece left of the angel's hair and right of his face.
FAR_ROW_SEEDS = [
    [((452, 2784), (492, 2784)), ((722, 2781), (758, 2781))],
    [((455, 2760), (520, 2760)), ((702, 2756), (800, 2756))],
    [((420, 2737), (590, 2737)), ((727, 2734), (830, 2734))],
    [((390, 2717), (600, 2717)), ((732, 2714), (858, 2713))],
    [((380, 2698), (620, 2698)), ((747, 2694), (868, 2693))],
    [((350, 2679), (640, 2679)), ((752, 2676), (858, 2675))],
    [((350, 2661), (650, 2661)), ((752, 2658), (858, 2657))],
    [((490, 2644), (600, 2644)), ((762, 2641), (868, 2640))],
]
# The same orthogonal joints where they show again in that far part (column: two rough points).
FAR_ORTH_SEEDS = {-2: ((443, 2650), (372, 2725)), -1: ((530, 2648), (455, 2757)), 2: ((788, 2630), (786.5, 2745))}
# Corners where both joints can be seen at, or close to, the crossing.
CORNERS = [(0, 0), (1, 0), (2, 0), (3, 0), (4, 0),
           (0, 1), (1, 1), (2, 1), (3, 1), (4, 1),
           (3, 2), (4, 2), (0, 3), (4, 3), (0, 4), (4, 4), (-1, 5)]
CORNER_SIGMA = 1.0   # assumed error of a corner position, px, for the Monte Carlo ranges


def fit_guided(p, p1, p2, band=4.0, ang=6.0, iters=5, search=15.0):
    """Straight line through the dark-line pixels that lie along the rough segment p1-p2."""
    p1, p2 = np.array(p1, float), np.array(p2, float)
    seed_u = (p2 - p1) / np.hypot(*(p2 - p1))
    seed_c, half = (p1 + p2) / 2, np.hypot(*(p2 - p1)) / 2
    x, y, tx, ty = p["x"], p["y"], p["tx"], p["ty"]
    t = (x - seed_c[0]) * seed_u[0] + (y - seed_c[1]) * seed_u[1]
    near = np.nonzero((np.abs(t) <= half) & (np.abs((x - seed_c[0]) * -seed_u[1] + (y - seed_c[1]) * seed_u[0]) < 25))[0]
    x, y, tx, ty, t = x[near], y[near], tx[near], ty[near], t[near]
    c, u = seed_c.copy(), seed_u.copy()
    # A rough reading can be several pixels off: start from the densest line parallel to the seed.
    along = np.abs(tx * u[0] + ty * u[1]) > np.cos(np.radians(ang))
    d = ((x - c[0]) * -u[1] + (y - c[1]) * u[0])[along]
    if len(d) < 12:
        return None
    offsets = np.arange(-search, search + 0.5, 0.5)
    hist = np.array([(np.abs(d - o) < 2.0).sum() for o in offsets])
    c = c + np.array([-u[1], u[0]]) * offsets[int(hist.argmax())]
    sel = None
    for _ in range(iters):
        d = (x - c[0]) * -u[1] + (y - c[1]) * u[0]
        sel = (np.abs(d) < band) & (np.abs(tx * u[0] + ty * u[1]) > np.cos(np.radians(ang)))
        if sel.sum() < 12:
            return None
        c = np.array([x[sel].mean(), y[sel].mean()])
        w, vec = np.linalg.eigh(np.cov(np.stack([x[sel] - c[0], y[sel] - c[1]])))
        u = vec[:, 1] if vec[:, 1] @ u >= 0 else -vec[:, 1]
        band = 3.0
    return {"c": c, "u": u, "n": int(sel.sum()), "rms": float(np.sqrt(max(w[0], 0))),
            "px": np.stack([x[sel], y[sel]], 1), "t": t[sel]}


def tls(px):
    c = px.mean(0)
    w, vec = np.linalg.eigh(np.cov((px - c).T))
    return c, vec[:, 1]


def x_at(c, u, y):
    return c[0] + u[0] / u[1] * (y - c[1])


def y_at(c, u, x):
    return c[1] + u[1] / u[0] * (x - c[0])


def cross(a, b):
    """Intersection of two lines given as (c, u)."""
    (c1, u1), (c2, u2) = a, b
    s = np.linalg.solve(np.stack([u1, -u2], 1), c2 - c1)
    return c1 + u1 * s[0]


def bootstrap(fit, fn, rng, n=400, block=20.0):
    """Spread of fn(c, u) when the joint is refitted from resampled 20 px stretches of itself."""
    blocks = np.floor((fit["t"] - fit["t"].min()) / block).astype(int)
    ids = np.unique(blocks)
    groups = [fit["px"][blocks == i] for i in ids]
    out = []
    for _ in range(n):
        pick = rng.integers(0, len(groups), len(groups))
        out.append(fn(*tls(np.concatenate([groups[i] for i in pick]))))
    return np.array(out)


def common_point(lines):
    """Least-squares point closest to all lines (c, u)."""
    a = np.array([[-u[1], u[0]] for c, u in lines])
    b = np.array([-u[1] * c[0] + u[0] * c[1] for c, u in lines])
    sol, *_ = np.linalg.lstsq(a, b, rcond=None)
    return sol


def main():
    folder = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent
    m = json.loads((folder / "measurements.json").read_text())
    vx, vy = m["vp"]
    rng = np.random.default_rng(1)
    grey = load_grey()
    p = ridge_pixels(grey)
    out = {"vp": [vx, vy]}

    # ---------- 1. orthogonal joints and the vanishing point
    orth = {c: fit_guided(p, *seed) for c, seed in ORTH_SEEDS.items()}
    names = {-1: "joint -1 (far left, rows 4-5)", 0: "joint 0 (left-most)", 1: "joint 1 (central, left)",
             2: "joint 2 (central, middle)", 3: "joint 3 (central, right)", 4: "foot of the house wall"}
    rows_out = []
    print("ORTHOGONAL JOINTS            n   rms   visible y        x at horizon   +/-    miss V (px)  angle off V")
    for c, f in orth.items():
        xs = bootstrap(f, lambda cc, uu: x_at(cc, uu, vy), rng)
        xh = x_at(f["c"], f["u"], vy)
        miss = (vx - f["c"][0]) * -f["u"][1] + (vy - f["c"][1]) * f["u"][0]
        dist = np.hypot(vx - f["c"][0], vy - f["c"][1])
        ymin, ymax = f["px"][:, 1].min(), f["px"][:, 1].max()
        rows_out.append({"col": c, "name": names[c], "n_pixels": f["n"], "rms_px": round(f["rms"], 2),
                         "visible_y": [float(ymin), float(ymax)], "length_px": round(float(np.ptp(f["t"])), 0),
                         "x_at_horizon": round(float(xh), 1), "x_at_horizon_sd": round(float(xs.std()), 1),
                         "miss_px": round(float(miss), 1), "angle_off_deg": round(float(np.degrees(np.arctan2(miss, dist))), 3),
                         "c": f["c"].tolist(), "u": f["u"].tolist()})
        print(f"  {names[c]:28s} {f['n']:4d} {f['rms']:.2f}  {ymin:.0f}-{ymax:.0f}   {xh:8.1f}  {xs.std():6.1f}   {miss:+7.1f}     {rows_out[-1]['angle_off_deg']:+.3f} deg")
    out["orthogonal_joints"] = rows_out
    central = [1, 2, 3]
    cp = common_point([(orth[c]["c"], orth[c]["u"]) for c in central])
    # spread of that point when each joint is refitted from resampled stretches of itself
    sims = []
    for _ in range(400):
        ls = []
        for c in central:
            f = orth[c]
            blocks = np.floor((f["t"] - f["t"].min()) / 20.0).astype(int)
            ids = np.unique(blocks)
            pick = rng.choice(ids, len(ids))
            ls.append(tls(np.concatenate([f["px"][blocks == i] for i in pick])))
        sims.append(common_point(ls))
    sims = np.array(sims)
    pairs = {f"{a}x{b}": cross((orth[a]["c"], orth[a]["u"]), (orth[b]["c"], orth[b]["u"])).round(1).tolist()
             for a, b in ((1, 2), (1, 3), (2, 3))}
    allp = common_point([(orth[c]["c"], orth[c]["u"]) for c in (0, 1, 2, 3, 4)])
    out["central_three"] = {"common_point": cp.round(1).tolist(), "sd": sims.std(0).round(1).tolist(),
                            "pairwise_intersections": pairs,
                            "offset_from_vp": (cp - [vx, vy]).round(1).tolist()}
    out["all_five_common_point"] = allp.round(1).tolist()
    print(f"central three joints meet at ({cp[0]:.1f}, {cp[1]:.1f}) +/- ({sims[:, 0].std():.1f}, {sims[:, 1].std():.1f});"
          f"  V = ({vx}, {vy});  pairwise {pairs}")
    print(f"joints 0-4 together meet at ({allp[0]:.1f}, {allp[1]:.1f})")

    # ---------- 1b. the same joints where they reappear beyond the figures
    far_out = []
    print("FAR PIECES OF THE ORTHOGONAL JOINTS")
    far_orth = {}
    for c, seed in FAR_ORTH_SEEDS.items():
        f = far_orth[c] = fit_guided(p, *seed)
        xs = bootstrap(f, lambda cc, uu: x_at(cc, uu, vy), rng)
        xh = x_at(f["c"], f["u"], vy)
        miss = (vx - f["c"][0]) * -f["u"][1] + (vy - f["c"][1]) * f["u"][0]
        rec = {"col": c, "n_pixels": f["n"], "visible_y": [float(f["px"][:, 1].min()), float(f["px"][:, 1].max())],
               "x_at_horizon": round(float(xh), 1), "x_at_horizon_sd": round(float(xs.std()), 1), "miss_px": round(float(miss), 1),
               "c": f["c"].tolist(), "u": f["u"].tolist()}
        text = f"  joint {c:2d}, y {rec['visible_y'][0]:.0f}-{rec['visible_y'][1]:.0f}: meets horizon at x = {xh:.1f} +/- {xs.std():.1f}, passes V at {miss:+.1f} px"
        if c in orth:   # is it the straight continuation of the near piece?
            o = orth[c]
            off = (f["c"][0] - o["c"][0]) * -o["u"][1] + (f["c"][1] - o["c"][1]) * o["u"][0]
            both = tls(np.concatenate([o["px"], f["px"]]))
            rec["offset_from_near_piece_extended_px"] = round(float(off), 1)
            rec["whole_joint_x_at_horizon"] = round(float(x_at(*both, vy)), 1)
            text += f"; lies {off:+.1f} px off the near piece extended; near and far pieces together meet the horizon at x = {rec['whole_joint_x_at_horizon']:.1f}"
        far_out.append(rec)
        print(text)
    out["far_pieces_of_orthogonal_joints"] = far_out

    # ---------- 2. rows
    pieces = {r: [fit_guided(p, *seed) for seed in seeds] for r, seeds in ROW_SEEDS.items()}
    far_pieces = [[fit_guided(p, *seed, search=6.0) for seed in seeds] for seeds in FAR_ROW_SEEDS]
    long_ = [(r, f) for r, fs in pieces.items() for f in fs if f and np.ptp(f["px"][:, 0]) > 250]
    slope = float(np.median([f["u"][1] / f["u"][0] for r, f in long_ if np.ptp(f["px"][:, 0]) > 400]))

    def row_record(fs):
        ys, ws, spans = [], [], []
        for f in fs:
            if f is None:
                continue
            span = np.ptp(f["px"][:, 0])
            s = f["u"][1] / f["u"][0] if span > 400 else slope
            ys.append(f["c"][1] + s * (vx - f["c"][0]))
            ws.append(span)
            spans.append([float(f["px"][:, 0].min()), float(f["px"][:, 0].max()), float(y_at(f["c"], f["u"], f["px"][:, 0].min())),
                          float(y_at(f["c"], f["u"], f["px"][:, 0].max())), f["n"], round(f["rms"], 2)])
        return {"y_at_vp_x": round(float(np.average(ys, weights=ws)), 1), "pieces": spans}

    row_list = [dict(row=r, **row_record(fs)) for r, fs in pieces.items()]
    far_list = [row_record(fs) for fs in far_pieces if any(f is not None for f in fs)]
    k = np.array([r["row"] for r in row_list], float)
    y = np.array([r["y_at_vp_x"] for r in row_list])
    yf = np.array([r["y_at_vp_x"] for r in far_list])
    inv0, step0 = 1 / (y[0] - vy), 1 / (y[1] - vy) - 1 / (y[0] - vy)

    def series(kk, yy, horizon=None):
        """Fit y = horizon + 1 / (a + b k): rows of equal tiles. horizon=None lets it float."""
        if horizon is not None:
            s = least_squares(lambda q: horizon + 1 / (q[0] + q[1] * kk) - yy, [inv0, step0], x_scale=[1e-4, 1e-5])
            return s.x, s.fun, None
        s = least_squares(lambda q: q[0] + 1 / (q[1] + q[2] * kk) - yy, [vy, inv0, step0], x_scale=[1, 1e-4, 1e-5])
        cov = np.linalg.inv(s.jac.T @ s.jac) * (s.fun ** 2).sum() / max(len(yy) - 3, 1)
        return s.x, s.fun, float(np.sqrt(cov[0, 0]))

    (a, b), res, _ = series(k, y, vy)
    free, _, free_sd = series(k, y)
    print(f"ROWS OF THE NEAR PAVEMENT (the long joints slope {np.degrees(np.arctan(slope)):+.3f} deg; listed y is taken at x = {vx:.0f})")
    for r, e in zip(row_list, res):
        r["model_minus_measured_px"] = round(float(e), 1)
        print(f"  row {r['row']}: y = {r['y_at_vp_x']:7.1f};  equal-tile grid {r['y_at_vp_x'] + e:7.1f}  ({e:+.1f});  visible x "
              + ", ".join(f"{s[0]:.0f}-{s[1]:.0f}" for s in r["pieces"]))
    print(f"  equal tiles with the horizon at V: rms {np.sqrt((res ** 2).mean()):.1f} px, largest {np.abs(res).max():.1f} px;"
          f"  horizon from these rows alone: y = {free[0]:.1f} +/- {free_sd:.1f}")
    slopes = [(r, round(float(np.degrees(np.arctan(f['u'][1] / f['u'][0]))), 3), round(float(np.ptp(f['px'][:, 0])))) for r, f in long_]
    print(f"  slope of each joint piece longer than 250 px (row, degrees, length): {slopes}")
    predicted = {int(kk): round(float(vy + 1 / (a + b * kk)), 1) for kk in range(9, 24)}
    out["rows"] = row_list
    out["row_slope_deg"] = round(float(np.degrees(np.arctan(slope))), 3)
    out["long_joint_slopes_deg"] = slopes
    out["row_model"] = {"a": float(a), "b": float(b), "rms_residual_px": round(float(np.sqrt((res ** 2).mean())), 1),
                        "max_residual_px": round(float(np.abs(res).max()), 1),
                        "horizon_from_rows_alone": round(float(free[0]), 1), "horizon_from_rows_sd": round(free_sd, 1),
                        "predicted_y_of_rows_9_to_23": predicted}

    # far pavement, beyond the figures: every joint is visible there, but its row number is not certain
    j = np.arange(len(yf), dtype=float)
    (af, bf), resf, _ = series(j, yf, vy)
    freef, _, freef_sd = series(j, yf)
    print(f"ROWS OF THE FAR PAVEMENT: y = {yf.tolist()}")
    print(f"  spacing {np.round(-np.diff(yf), 1).tolist()}")
    print(f"  rows 9-23 if the near grid simply continued: {predicted}")
    print(f"  as equal tiles with the horizon at V: rms {np.sqrt((resf ** 2).mean()):.1f} px; tile depth = {bf / b:.3f} x the near tile depth;"
          f"  horizon from these rows alone: y = {freef[0]:.1f} +/- {freef_sd:.1f}")
    far = {"y_at_vp_x": yf.tolist(), "pieces": [r["pieces"] for r in far_list],
           "tile_depth_relative_to_near": round(float(bf / b), 3), "rms_as_equal_tiles_px": round(float(np.sqrt((resf ** 2).mean())), 1),
           "horizon_from_far_rows_alone": round(float(freef[0]), 1), "horizon_from_far_rows_sd": round(freef_sd, 1), "numbering": []}
    for first in (13, 14):
        kf = first + j
        off = yf - (vy + 1 / (a + b * kf))
        (_, _), r_all, _ = series(np.concatenate([k, kf]), np.concatenate([y, yf]), vy)
        f_all, r_free, sd_all = series(np.concatenate([k, kf]), np.concatenate([y, yf]))
        far["numbering"].append({"first_far_row": first, "hidden_rows": first - 9,
                                 "measured_minus_near_grid_px": off.round(1).tolist(),
                                 "rms_all_rows_horizon_at_vp": round(float(np.sqrt((r_all ** 2).mean())), 1),
                                 "horizon_from_all_rows": round(float(f_all[0]), 1), "horizon_from_all_rows_sd": round(sd_all, 1),
                                 "rms_all_rows_horizon_free": round(float(np.sqrt((r_free ** 2).mean())), 1)})
        print(f"  if the first far joint is row {first} ({first - 9} rows hidden): measured minus near grid {off.round(1).tolist()};"
              f" all rows as one grid with the horizon at V: rms {far['numbering'][-1]['rms_all_rows_horizon_at_vp']} px;"
              f" horizon free: y = {f_all[0]:.1f} +/- {sd_all:.1f}, rms {far['numbering'][-1]['rms_all_rows_horizon_free']} px")
    out["far_rows"] = far

    # ---------- 3. corners and diagonals
    corners = {}
    print("CORNERS")
    for c, r in CORNERS:
        o = orth[c]
        fs = [f for f in pieces[r] if f is not None]
        guess = [cross((o["c"], o["u"]), (f["c"], f["u"])) for f in fs]
        gaps = [max(f["px"][:, 0].min() - g[0], g[0] - f["px"][:, 0].max(), 0) for f, g in zip(fs, guess)]
        g = guess[int(np.argmin(gaps))]
        local = fit_guided(p, (g[0] - 220, g[1] - slope * 220), (g[0] + 220, g[1] + slope * 220))
        f = local if local is not None and local["n"] >= 25 else fs[int(np.argmin(gaps))]
        pt = cross((o["c"], o["u"]), (f["c"], f["u"]))
        gap_row = float(np.abs(f["px"][:, 0] - pt[0]).min())
        gap_orth = float(np.abs(o["px"][:, 1] - pt[1]).min())
        corners[(c, r)] = pt
        print(f"  ({c:2d},{r}): ({pt[0]:7.1f}, {pt[1]:7.1f})   nearest joint pixels: row {gap_row:4.0f} px, orthogonal {gap_orth:4.0f} px away")
        out.setdefault("corners", []).append({"col": c, "row": r, "x": round(float(pt[0]), 1), "y": round(float(pt[1]), 1),
                                              "gap_to_row_pixels": round(gap_row), "gap_to_orthogonal_pixels": round(gap_orth)})

    def diag_table(sign):
        """sign = +1 right diagonals (c - r constant), -1 left diagonals (c + r constant)."""
        fam = {}
        for (c, r), pt in corners.items():
            fam.setdefault(c - sign * r, []).append(((c, r), pt))
        pairs_, chains = [], []
        for key, pts in sorted(fam.items()):
            pts.sort(key=lambda t: t[0][1])
            for i in range(len(pts)):
                for j in range(i + 1, len(pts)):
                    (ca, pa), (cb, pb) = pts[i], pts[j]
                    xh = pa[0] + (pb[0] - pa[0]) * (vy - pa[1]) / (pb[1] - pa[1])
                    pairs_.append({"from": list(ca), "to": list(cb), "tiles": cb[1] - ca[1],
                                   "baseline_px": round(float(np.hypot(*(pb - pa)))), "x_at_horizon": round(float(xh), 1)})
            if len(pts) >= 2:
                pa, pb = pts[0][1], pts[-1][1]
                u = (pb - pa) / np.hypot(*(pb - pa))
                off = [round(float((q[0] - pa[0]) * -u[1] + (q[1] - pa[1]) * u[0]), 1) for _, q in pts[1:-1]]
                chains.append({"corners": [list(t[0]) for t in pts], "tiles": pts[-1][0][1] - pts[0][0][1],
                               "x_at_horizon": round(float(pa[0] + (pb[0] - pa[0]) * (vy - pa[1]) / (pb[1] - pa[1])), 1),
                               "inner_corners_off_line_px": off, "p": pa.tolist(), "u": u.tolist()})
        return pairs_, chains

    def monte_carlo(sign, n=2000):
        """Spread of the horizon crossing of each full diagonal, and of their common point, for CORNER_SIGMA."""
        keys = list(corners)
        base = np.array([corners[k] for k in keys])
        fam = {}
        for i, (c, r) in enumerate(keys):
            fam.setdefault(c - sign * r, []).append(i)
        fam = {k_: sorted(v, key=lambda i: keys[i][1]) for k_, v in fam.items() if len(v) >= 2}
        xs, pts = [], []
        for _ in range(n):
            q = base + rng.normal(0, CORNER_SIGMA, base.shape)
            ls, row = [], []
            for v_ in fam.values():
                c0, u0 = tls(q[v_]) if len(v_) > 2 else (q[v_[0]], (q[v_[1]] - q[v_[0]]) / np.hypot(*(q[v_[1]] - q[v_[0]])))
                ls.append((c0, u0))
                row.append(c0[0] + u0[0] / u0[1] * (vy - c0[1]))
            xs.append(row)
            pts.append(common_point(ls))
        return np.array(xs).std(0), np.array(pts).std(0)

    dist_model = None
    for sign, label in ((1, "right"), (-1, "left")):
        pairs_, chains = diag_table(sign)
        sd_each, sd_pt = monte_carlo(sign)
        lines = []
        for ch in chains:
            idx = [tuple(t) for t in ch["corners"]]
            pts = np.array([corners[t] for t in idx])
            lines.append(tls(pts) if len(pts) > 2 else (pts[0], (pts[1] - pts[0]) / np.hypot(*(pts[1] - pts[0]))))
        pt = common_point(lines)
        w = np.array([c_["baseline_px"] for c_ in pairs_], float) ** 2
        xh = np.array([c_["x_at_horizon"] for c_ in pairs_])
        best = float(np.average([c_["x_at_horizon"] for c_ in chains], weights=1 / sd_each ** 2))
        best_sd = float(1 / np.sqrt((1 / sd_each ** 2).sum()))
        for ch, s in zip(chains, sd_each):
            ch["x_at_horizon_sd"] = round(float(s), 1)
        out[f"{label}_diagonals"] = {
            "pairs": pairs_, "full_diagonals": chains,
            "x_at_horizon_weighted_mean_of_full_diagonals": round(best, 1), "sd": round(best_sd, 1),
            "x_at_horizon_median_of_all_pairs": round(float(np.median(xh)), 1),
            "x_at_horizon_range_of_all_pairs": [round(float(xh.min()), 1), round(float(xh.max()), 1)],
            "x_at_horizon_baseline_weighted_mean_of_pairs": round(float(np.average(xh, weights=w)), 1),
            "common_point_without_horizon": pt.round(1).tolist(), "common_point_sd": sd_pt.round(1).tolist()}
        print(f"{label.upper()} DIAGONALS")
        for ch in chains:
            print(f"  {ch['corners']}: {ch['tiles']} tiles, meets horizon at x = {ch['x_at_horizon']:.1f} +/- {ch['x_at_horizon_sd']:.1f};"
                  f" inner corners off the line by {ch['inner_corners_off_line_px']} px")
        print(f"  single tiles and all other pairs: median {np.median(xh):.1f}, range {xh.min():.1f} to {xh.max():.1f} ({len(xh)} pairs)")
        print(f"  best estimate on the horizon: x = {best:.1f} +/- {best_sd:.1f}   (distance from V: {abs(best - vx):.1f})")
        # the same diagonals met with a horizon through V that slopes like the rows of the pavement
        tilted = []
        for ch in chains:
            pa, u = np.array(ch["p"]), np.array(ch["u"])
            t = (vy + slope * (pa[0] - vx) - pa[1]) / (u[1] - slope * u[0])
            tilted.append(np.hypot(*(pa + u * t - [vx, vy])))
        best_t = float(np.average(tilted, weights=1 / sd_each ** 2))
        out[f"{label}_diagonals"]["distance_from_vp_along_horizon_tilted_like_rows"] = round(best_t, 1)
        print(f"  on a horizon through V sloping like the rows ({np.degrees(np.arctan(slope)):+.2f} deg): distance from V {best_t:.1f}")
        print(f"  common point of the full diagonals, horizon not used: ({pt[0]:.1f}, {pt[1]:.1f}) +/- ({sd_pt[0]:.1f}, {sd_pt[1]:.1f})")

    # ---------- 4. the far strip on its own: corners and diagonals, rows counted inside the strip only
    far_corner = {}
    for c, fo in far_orth.items():
        for jj, fs in enumerate(far_pieces):
            for f in fs:
                if f is None:
                    continue
                pt = cross((fo["c"], fo["u"]), (f["c"], f["u"]))
                gap_row = max(f["px"][:, 0].min() - pt[0], pt[0] - f["px"][:, 0].max(), 0)
                gap_orth = max(fo["px"][:, 1].min() - pt[1], pt[1] - fo["px"][:, 1].max(), 0)
                if gap_row <= 15 and gap_orth <= 15:
                    far_corner[(c, jj)] = pt
    far_diag = {"right": [], "left": []}
    keys = sorted(far_corner)
    for ka in keys:
        for kb in keys:
            dc, dj = kb[0] - ka[0], kb[1] - ka[1]
            if dj <= 0 or abs(dc) != dj:
                continue
            pa, pb = far_corner[ka], far_corner[kb]
            sims = []
            for _ in range(300):
                qa, qb = pa + rng.normal(0, CORNER_SIGMA, 2), pb + rng.normal(0, CORNER_SIGMA, 2)
                sims.append(qa[0] + (qb[0] - qa[0]) * (vy - qa[1]) / (qb[1] - qa[1]))
            far_diag["right" if dc > 0 else "left"].append(
                {"from": list(ka), "to": list(kb), "tiles": dj, "x_at_horizon": round(float(pa[0] + (pb[0] - pa[0]) * (vy - pa[1]) / (pb[1] - pa[1])), 1),
                 "sd": round(float(np.std(sims)), 1), "p": pa.tolist(), "q": pb.tolist()})
    out["far_strip"] = {"corners": [{"col": c, "far_row": jj, "x": round(float(pt[0]), 1), "y": round(float(pt[1]), 1)}
                                    for (c, jj), pt in sorted(far_corner.items())]}
    print(f"FAR STRIP: {len(far_corner)} corners (columns -2, -1 and 2 are 1 and 3 tiles apart)")
    for label, ds in far_diag.items():
        xs = np.array([t["x_at_horizon"] for t in ds])
        sd = np.array([t["sd"] for t in ds])
        long_ = np.array([t["tiles"] >= 3 for t in ds])
        mean = float(np.average(xs, weights=1 / sd ** 2))
        mean_long = float(np.average(xs[long_], weights=1 / sd[long_] ** 2)) if long_.any() else None
        out["far_strip"][f"{label}_diagonals"] = {"diagonals": ds, "weighted_mean_x_at_horizon": round(mean, 1),
                                                  "weighted_mean_sd": round(float(1 / np.sqrt((1 / sd ** 2).sum())), 1),
                                                  "scatter_sd": round(float(xs.std()), 1),
                                                  "weighted_mean_of_3_and_4_tile_diagonals": None if mean_long is None else round(mean_long, 1),
                                                  "n_3_and_4_tile": int(long_.sum()),
                                                  "scatter_sd_3_and_4_tile": None if mean_long is None else round(float(xs[long_].std()), 1)}
        print(f"  {label} diagonals: {len(ds)} pairs, weighted mean x = {mean:.1f} (distance from V {abs(mean - vx):.0f});"
              f" the {long_.sum()} of 3 or 4 tiles: mean {mean_long:.1f}, scatter {xs[long_].std():.1f}, each +/- {np.median(sd[long_]):.0f};"
              f" 1-tile ones: {sorted(xs[~long_].round().tolist())}")

    # ---------- the ideal grid, for comparison and for drawing
    front = np.array([[c, corners[(c, 0)][0]] for c in range(5)])
    width, x_first = np.polyfit(front[:, 0], front[:, 1], 1)
    y0 = float(np.mean([corners[(c, 0)][1] + slope * (vx - corners[(c, 0)][0]) for c in range(5)]))
    dist_model = width / (y0 - vy) / b
    out["grid"] = {"front_edge_x_of_joints_0_to_4": front[:, 1].round(1).tolist(),
                   "tile_widths_at_front_edge": np.diff(front[:, 1]).round(1).tolist(),
                   "mean_tile_width": round(float(width), 1), "x_of_joint_0_fitted": round(float(x_first), 1),
                   "front_edge_y_at_vp_x": round(y0, 1),
                   "distance_from_width_and_row_spacing": round(float(dist_model), 1),
                   "d2_predicted": round(float(vx + dist_model), 1), "d1_predicted": round(float(vx - dist_model), 1)}
    print(f"GRID  joints meet the front edge at {front[:, 1].round(1).tolist()}; widths {np.diff(front[:, 1]).round(1).tolist()}; mean {width:.1f}")
    print(f"  distance from tile width and row spacing (square tiles): {dist_model:.1f} -> D1 = {vx - dist_model:.1f}, D2 = {vx + dist_model:.1f}")

    # ---------- 5. where the viewer's eye is, in tiles
    # A floor point at depth z (from the eye) is drawn at y - horizon = h D / z, and a tile of side s there is s D / z wide
    # (h = eye height, D = distance of the eye from the picture in px). So rows give 1/(y - horizon) = a + b k with
    # a / b = depth of row 0 in tile DEPTHS (no square tiles needed), and width / (y0 - horizon) = s / h.
    keep_all = np.ones(len(k), bool)

    def front_distance(horizon, keep=keep_all):
        (a_, b_), _, _ = series(k[keep], y[keep], horizon)
        return float(a_ / b_)

    from_rows = front_distance(vy)
    leave_one_out = [front_distance(vy, np.arange(len(k)) != i) for i in range(len(k))]
    horizon_moved = {dh: front_distance(vy + dh) for dh in (-8, -4, 4, 8)}
    d_right = abs(out["right_diagonals"]["x_at_horizon_weighted_mean_of_full_diagonals"] - vx)
    d_left = abs(out["left_diagonals"]["x_at_horizon_weighted_mean_of_full_diagonals"] - vx)
    med = {fam: float(np.median([t["x_at_horizon"] for t in out[fam]["pairs"] if t["tiles"] >= 2])) for fam in ("right_diagonals", "left_diagonals")}
    d_med = (abs(med["right_diagonals"] - vx) + abs(med["left_diagonals"] - vx)) / 2
    d_tilt = (out["right_diagonals"]["distance_from_vp_along_horizon_tilted_like_rows"]
              + out["left_diagonals"]["distance_from_vp_along_horizon_tilted_like_rows"]) / 2
    # the stone ledge in front of the tiles: its front edge is the strongest light-to-dark step between y 3940 and 3990
    from scipy import ndimage as ndi
    step = ndi.gaussian_filter1d(ndi.gaussian_filter1d(grey, 2, axis=0, order=1), 6, axis=1)
    ledge = {x: 3940 + int(step[3940:3990, x].argmin()) for x in range(100, 1501, 100)}
    y_ledge = float(3940 + step[3940:3990, int(round(vx))].argmin())
    ledge_rows = (1 / (y_ledge - vy) - a) / b            # row number of the ledge's front edge (negative: in front of row 0)
    width_at_ledge = width * (y_ledge - vy) / (y0 - vy)   # px width of a tile lying at the ledge's front edge
    size = grey.shape[::-1]
    viewer = {
        "eye_to_first_row_in_tile_depths_from_rows": round(from_rows, 2),
        "from_rows_leave_one_row_out": [round(t, 2) for t in leave_one_out],
        "from_rows_horizon_moved_px": {str(dh): round(t, 2) for dh, t in horizon_moved.items()},
        "eye_to_first_row_in_tile_widths_from_diagonals": {
            "right_family": round(d_right / width, 2), "left_family": round(d_left / width, 2),
            "mean_of_the_two": round((d_right + d_left) / 2 / width, 2),
            "mean_of_medians_of_diagonals_over_2_or_more_tiles": round(d_med / width, 2),
            "on_horizon_sloping_like_rows": round(d_tilt / width, 2)},
        "viewing_distance_px": {"from_rows_and_tile_width": round(from_rows * width, 0), "from_diagonals_mean": round((d_right + d_left) / 2, 0),
                                "from_diagonal_medians": round(d_med, 0)},
        "eye_height_in_tile_widths": round((y0 - vy) / width, 2),
        "eye_height_horizon_moved_8px": [round((y0 - vy - 8) / width, 2), round((y0 - vy + 8) / width, 2)],
        "eye_sideways_tiles_right_of_joint_0": round((vx - front[0, 1]) / width, 2),
        "eye_sideways_px_from_joint_2": round(float(vx - corners[(2, 0)][0]), 1),
        "ledge_front_edge_y_at_vp_x": y_ledge, "ledge_front_edge_y_by_x": ledge,
        "ledge_depth_in_tiles": round(float(-ledge_rows), 2),
        "eye_to_ledge_front_edge_in_tiles": round(float(from_rows + ledge_rows), 2),
        "tile_width_px_at_ledge_front_edge": round(float(width_at_ledge), 1),
        "picture_size_in_tiles_if_picture_plane_at_ledge_front": [round(size[0] / width_at_ledge, 2), round(size[1] / width_at_ledge, 2)],
        "picture_size_in_tiles_if_picture_plane_at_first_row": [round(size[0] / width, 2), round(size[1] / width, 2)],
        "viewing_distance_over_picture_width": round(from_rows * width / size[0], 3),
    }
    viewer = json.loads(json.dumps(viewer, default=float))   # plain numbers
    out["viewer"] = viewer
    print("VIEWER")
    for key, val in viewer.items():
        print(f"  {key}: {val}")
    (folder / "floor_check.json").write_text(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
