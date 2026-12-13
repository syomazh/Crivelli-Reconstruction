"""Check the ceiling of the Virgin's room against the perspective construction, from the pixels only.

The visible piece of the ceiling (x 1830-2200, y 1785-1935) carries a grid of bead mouldings
(red strips with a row of light pearls): three run level across the picture (T1, T2, T3 from the
top down; T1 is nearest the viewer) and three run into depth (a, b, c from left to right).
Thin gold lines run along the sides of the receding beams.

Questions:
  1. Where do the receding lines of the ceiling converge? (They should meet at V.)
  2. Where do the diagonals of the cells of the grid meet the horizon? (For square cells:
     at the distance points of the picture.)

Method, as for the pavement (check_floor.py): two rough points were read on every line from
enlarged, gridded crops (tables below); the script takes the bright-line pixels along each rough
line and fits a straight line to them. The pearls and the gold lines are bright in the green
channel, so the fit is made on that channel.

Reads measurements.json (V) and floor_check.json (floor distance, for comparison).
Writes ceiling_check.json.

Usage: python check_ceiling.py [folder]
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

from check_floor import bootstrap, common_point, cross, fit_guided, tls, x_at
from measure import IMAGE, ridge_pixels

REGION = (1760, 1740, 2260, 1980)   # x0, y0, x1, y1: the part of the image that is searched
# Level bead mouldings: visible pieces, two rough points on the row of pearls of each.
LEVEL_SEEDS = {
    1: [((1905, 1814), (2150, 1814))],
    2: [((1840, 1878), (1960, 1878)), ((1990, 1877), (2185, 1877))],
    3: [((1850, 1928), (1920, 1929)), ((1965, 1929), (2190, 1929))],
}
# Receding bead mouldings: visible pieces of each.
BEAD_SEEDS = {
    "a": [((1848, 1832), (1886, 1817)), ((1903, 1810), (1958, 1788))],
    "b": [((1845, 1924), (1966, 1881)), ((1990, 1873), (2155, 1818))],
    "c": [((2042, 1924), (2188, 1881))],
}
# Thin gold lines on the sides of the receding beams.
GOLD_SEEDS = {
    "gold 1 (top band, left)": ((1882, 1801), (1910, 1790)),
    "gold 2 (middle band)": ((1968, 1866), (2086, 1827)),
    "gold 3 (lower band, left)": ((1840, 1908), (1908, 1889)),
    "gold 4 (lower band, right)": ((2024, 1919), (2128, 1889)),
}
CORNERS = [("a", 1), ("b", 1), ("b", 2), ("c", 2), ("b", 3), ("c", 3)]   # crossings that can be seen
CORNER_SIGMA = 1.5   # assumed error of a crossing, px (a pearl is about 3 px across)


def bright_line_pixels():
    """Pixels on thin bright lines of the green channel inside REGION, in image coordinates."""
    x0, y0, x1, y1 = REGION
    green = np.asarray(Image.open(IMAGE).convert("RGB"), dtype=np.float32)[y0:y1, x0:x1, 1]
    p = ridge_pixels(255.0 - green, sigma=1.8, min_strength=3.0)
    p["x"], p["y"] = p["x"] + x0, p["y"] + y0
    return p


def fit_pieces(p, seeds, search=5.0):
    """One straight line through all visible pieces of a moulding. Also returns the pieces."""
    pieces = [fit_guided(p, a, b, band=3.0, ang=12.0, search=search) for a, b in seeds]
    pieces = [f for f in pieces if f is not None]
    px = np.concatenate([f["px"] for f in pieces])
    c, u = tls(px)
    if u[0] < 0:
        u = -u
    t = (px - c) @ u
    rms = float(np.sqrt((((px - c) @ np.array([-u[1], u[0]])) ** 2).mean()))
    return {"c": c, "u": u, "px": px, "t": t, "n": len(px), "rms": rms, "pieces": pieces}


def main():
    folder = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent
    vx, vy = json.loads((folder / "measurements.json").read_text())["vp"]
    floor = json.loads((folder / "floor_check.json").read_text())
    d_floor = floor["viewer"]["viewing_distance_px"]["from_rows_and_tile_width"]
    rng = np.random.default_rng(2)
    p = bright_line_pixels()
    out = {"vp": [vx, vy], "floor_viewing_distance_px": d_floor}

    # ---------- 1. receding lines and the vanishing point
    beads = {name: fit_pieces(p, seeds) for name, seeds in BEAD_SEEDS.items()}
    golds = {name: fit_pieces(p, [seed]) for name, seed in GOLD_SEEDS.items()}
    rec = []
    print("RECEDING LINES OF THE CEILING      n   rms  length   x at horizon   +/-   passes V at   angle off V")
    for name, f in list(beads.items()) + list(golds.items()):
        label = f"bead moulding {name}" if name in beads else name
        xs = bootstrap(f, lambda cc, uu: x_at(cc, uu, vy), rng, block=10.0)
        xh = x_at(f["c"], f["u"], vy)
        miss = (vx - f["c"][0]) * -f["u"][1] + (vy - f["c"][1]) * f["u"][0]
        dist = np.hypot(vx - f["c"][0], vy - f["c"][1])
        ends = [(f["c"] + f["u"] * f["t"].min()).round(1).tolist(), (f["c"] + f["u"] * f["t"].max()).round(1).tolist()]
        rec.append({"name": label, "n_pixels": f["n"], "rms_px": round(f["rms"], 2), "length_px": round(float(np.ptp(f["t"]))),
                    "ends": ends, "x_at_horizon": round(float(xh), 1), "x_at_horizon_sd": round(float(xs.std()), 1),
                    "miss_px": round(float(miss), 1), "angle_off_deg": round(float(np.degrees(np.arctan2(miss, dist))), 2),
                    "c": f["c"].tolist(), "u": f["u"].tolist()})
        print(f"  {label:30s} {f['n']:4d} {f['rms']:.2f}  {np.ptp(f['t']):5.0f}   {xh:8.1f}  {xs.std():6.1f}   {miss:+7.1f} px   {rec[-1]['angle_off_deg']:+.2f} deg")
    out["receding_lines"] = rec

    def meeting(fits, n=400):
        pt = common_point([(f["c"], f["u"]) for f in fits])
        sims = []
        for _ in range(n):
            ls = []
            for f in fits:
                blocks = np.floor((f["t"] - f["t"].min()) / 10.0).astype(int)
                ids = np.unique(blocks)
                ls.append(tls(np.concatenate([f["px"][blocks == i] for i in rng.choice(ids, len(ids))])))
            sims.append(common_point(ls))
        return pt, np.array(sims).std(0)

    for key, fits in (("bead_mouldings", list(beads.values())), ("all_receding_lines", list(beads.values()) + list(golds.values()))):
        pt, sd = meeting(fits)
        out[f"meeting_point_{key}"] = {"point": pt.round(1).tolist(), "sd": sd.round(1).tolist(),
                                       "offset_from_vp": (pt - [vx, vy]).round(1).tolist()}
        print(f"  {key.replace('_', ' ')} meet at ({pt[0]:.1f}, {pt[1]:.1f}) +/- ({sd[0]:.1f}, {sd[1]:.1f});  V = ({vx}, {vy})")

    # ---------- 2. level mouldings: are the cells equally deep?
    levels = {n: fit_pieces(p, seeds, search=4.0) for n, seeds in LEVEL_SEEDS.items()}
    lev = []
    for n, f in levels.items():
        yv = float(f["c"][1] + f["u"][1] / f["u"][0] * (2000 - f["c"][0]))
        lev.append({"number": n, "y_at_x2000": round(yv, 1), "slope_deg": round(float(np.degrees(np.arctan2(f["u"][1], f["u"][0]))), 2),
                    "visible_x": [float(f["px"][:, 0].min()), float(f["px"][:, 0].max())], "n_pixels": f["n"], "rms_px": round(f["rms"], 2),
                    "c": f["c"].tolist(), "u": f["u"].tolist()})
    inv = np.array([1 / (vy - t["y_at_x2000"]) for t in lev])
    out["level_mouldings"] = lev
    out["depth_steps_of_inverse_height"] = np.diff(inv).tolist()
    print("LEVEL MOULDINGS  " + ";  ".join(f"T{t['number']}: y = {t['y_at_x2000']} (slope {t['slope_deg']:+.2f} deg)" for t in lev))
    print(f"  steps of 1/(horizon - y): {np.diff(inv)[0]:.3e}, {np.diff(inv)[1]:.3e}  (equal steps = equally deep cells); ratio {np.diff(inv)[1] / np.diff(inv)[0]:.3f}")

    # ---------- 3. crossings and diagonals
    corner = {}
    print("CROSSINGS")
    for name, n in CORNERS:
        o, t = beads[name], levels[n]
        pt = cross((o["c"], o["u"]), (t["c"], t["u"]))
        gap = float(np.abs(o["px"][:, 1] - pt[1]).min())
        corner[(name, n)] = pt
        print(f"  ({name},{n}): ({pt[0]:7.1f}, {pt[1]:7.1f})   nearest fitted pixels of the receding moulding {gap:.0f} px away")
        out.setdefault("crossings", []).append({"bead": name, "level": n, "x": round(float(pt[0]), 1), "y": round(float(pt[1]), 1),
                                                "gap_px": round(gap)})
    hidden = cross((beads["a"]["c"], beads["a"]["u"]), (levels[2]["c"], levels[2]["u"]))
    out["hidden_crossing_a2"] = hidden.round(1).tolist()
    print(f"  (a,2), hidden behind the capital, by continuing a and T2: ({hidden[0]:.1f}, {hidden[1]:.1f})")
    # width of a cell: spacing of the receding mouldings along each level moulding, as a fraction of its height above the horizon
    ratios = []
    for n, pair in ((1, ("a", "b")), (2, ("b", "c")), (3, ("b", "c"))):
        wpx = corner[(pair[1], n)][0] - corner[(pair[0], n)][0]
        ratios.append(wpx / (vy - np.mean([corner[(pair[0], n)][1], corner[(pair[1], n)][1]])))
        print(f"  cell width along T{n}: {wpx:.1f} px = {ratios[-1]:.4f} x height above the horizon")
    out["cell_width_over_height_above_horizon"] = [round(float(t), 4) for t in ratios]

    def crossing_x(pa, pb):
        return pa[0] + (pb[0] - pa[0]) * (vy - pa[1]) / (pb[1] - pa[1])

    diags = []
    print("DIAGONALS OF THE CELLS")
    table = [("right-going", [("a", 1), ("b", 2), ("c", 3)], "two cells"), ("right-going", [("a", 1), ("b", 2)], "one cell"),
             ("right-going", [("b", 2), ("c", 3)], "one cell"), ("left-going", [("c", 2), ("b", 3)], "one cell")]
    for direction, keys, span in table:
        pts = np.array([corner[k_] for k_ in keys])
        xh = crossing_x(pts[0], pts[-1])
        sims = []
        for _ in range(2000):
            q = pts + rng.normal(0, CORNER_SIGMA, pts.shape)
            sims.append(crossing_x(q[0], q[-1]))
        u = (pts[-1] - pts[0]) / np.hypot(*(pts[-1] - pts[0]))
        off = [round(float((q[0] - pts[0][0]) * -u[1] + (q[1] - pts[0][1]) * u[0]), 1) for q in pts[1:-1]]
        diags.append({"direction": direction, "through": [list(k_) for k_ in keys], "span": span, "x_at_horizon": round(float(xh), 1),
                      "sd": round(float(np.std(sims)), 1), "distance_from_vp": round(float(abs(xh - vx)), 1),
                      "middle_crossing_off_line_px": off, "p": pts[0].tolist(), "q": pts[-1].tolist()})
        print(f"  {direction:11s} {keys}: meets the horizon at x = {xh:.1f} +/- {np.std(sims):.1f}  ({abs(xh - vx):.0f} px from V)"
              + (f"; middle crossing {off[0]:+.1f} px off the line" if off else ""))
    pa, pb = corner[("b", 1)], hidden
    diags.append({"direction": "left-going", "through": [["b", 1], ["a", 2]], "span": "one cell, far end hidden",
                  "x_at_horizon": round(float(crossing_x(pa, pb)), 1), "distance_from_vp": round(float(abs(crossing_x(pa, pb) - vx)), 1),
                  "p": pa.tolist(), "q": pb.tolist()})
    print(f"  left-going  (b,1) to the hidden (a,2): x = {crossing_x(pa, pb):.1f}  ({abs(crossing_x(pa, pb) - vx):.0f} px from V)")
    out["diagonals"] = diags

    # ---------- 4. what the grid implies
    step = float(np.mean(np.diff(inv)))
    ratio = float(np.mean(ratios))
    d_square = ratio / step
    out["summary"] = {"distance_if_cells_square_from_width_and_depth": round(d_square, 0),
                      "distance_from_two_cell_diagonal": diags[0]["distance_from_vp"],
                      "cell_depth_over_width_if_seen_from_floor_distance": round(d_floor / d_square, 3),
                      "ratio_to_floor_distance": round(d_square / d_floor, 3)}
    print(f"SUMMARY  if the cells are square: distance {d_square:.0f} px from width and depth spacing, {diags[0]['distance_from_vp']:.0f} px from the"
          f" two-cell diagonal;  the floor gives {d_floor:.0f} px.")
    print(f"  seen from the floor's distance the cells are {d_floor / d_square:.2f} times as deep as wide")
    (folder / "ceiling_check.json").write_text(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
