"""Draw the perspective diagrams from the output of measure.py and check_floor.py.

  perspective_diagram.jpg  the whole painting with the vanishing point, horizon, measured
                           receding lines, pavement joints and tile diagonals
  vp_detail.jpg            8x enlargement around the vanishing point: where every measured
                           line actually passes
  floor_check.jpg          the pavement test: joints against V, tile diagonals against the
                           distance points, with enlargements of the three meeting places
  viewer_position.jpg      where the eye is, in floor tiles: a section and a plan
  ceiling_check.jpg        the ceiling of the Virgin's room: its mouldings and the diagonals
                           of its cells, continued to the horizon (needs ceiling_check.json)

Usage: python draw.py [folder with measurements.json, lines.csv, floor_check.json and ceiling_check.json]
"""
import csv
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
IMAGE = ROOT / "The_Annunciation,_with_Saint_Emidius_-_Carlo_Crivelli_-_National_Gallery.jpg"

GREEN, ORANGE, RED = (0, 135, 60), (235, 130, 0), (215, 20, 30)
BLUE, CYAN, MAGENTA, INK = (20, 60, 210), (0, 150, 190), (190, 0, 170), (25, 25, 25)
VIOLET, GREY = (105, 60, 205), (120, 120, 120)
FAR_EDGE_Y = 2626   # the pavement ends at a step here (read from the image)
TIGHT, LOOSE = 0.35, 0.8   # degrees: green below TIGHT, orange up to LOOSE, red above

# Where the letter of each element is written (image coordinates).
LABELS = {"left_building": [(110, 820)], "far_strip": [(930, 150)], "facade_upper": [(1215, 330)],
          "facade_entablature": [(1400, 1730)], "loggia_side": [(1560, 800)], "loggia_ceiling": [(2610, 420)],
          "room": [(2080, 1700), (2330, 2520)], "street_wall": [(1440, 3420)], "pavement": [(560, 3770)],
          "background": [(560, 690), (640, 1900)]}


def font(size, bold=False):
    try:
        return ImageFont.truetype("arialbd.ttf" if bold else "arial.ttf", size)
    except OSError:
        return ImageFont.load_default()


def colour(dev):
    return GREEN if abs(dev) < TIGHT else (ORANGE if abs(dev) < LOOSE else RED)


def dashed(draw, p, q, fill, width, dash=28, gap=18):
    p, q = np.array(p, float), np.array(q, float)
    n = np.hypot(*(q - p))
    u = (q - p) / max(n, 1e-9)
    t = 0.0
    while t < n:
        a, b = p + u * t, p + u * min(t + dash, n)
        draw.line([tuple(a), tuple(b)], fill=fill, width=width)
        t += dash + gap


def tag(draw, xy, text, fnt, fill, anchor="lm", pad=8, back=(255, 255, 255, 235)):
    box = draw.textbbox(xy, text, font=fnt, anchor=anchor)
    draw.rectangle([box[0] - pad, box[1] - pad, box[2] + pad, box[3] + pad], fill=back)
    draw.text(xy, text, font=fnt, fill=fill, anchor=anchor)


def load(folder):
    m = json.loads((folder / "measurements.json").read_text())
    with open(folder / "lines.csv") as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        for k in ("x1", "y1", "x2", "y2", "extent_px", "miss_px", "deviation_deg"):
            r[k] = float(r[k])
    return m, rows, json.loads((folder / "floor_check.json").read_text())


class Floor:
    """The pavement as measured by check_floor.py, in a form that is easy to draw."""

    def __init__(self, fc, vp):
        self.fc, self.vx, self.vy = fc, vp[0], vp[1]
        self.col = {o["col"]: (np.array(o["c"]), np.array(o["u"])) for o in fc["far_pieces_of_orthogonal_joints"]}
        self.col.update({o["col"]: (np.array(o["c"]), np.array(o["u"])) for o in fc["orthogonal_joints"]})
        self.corner = {(c["col"], c["row"]): np.array([c["x"], c["y"]]) for c in fc["corners"]}
        # mean slope of a row from one side of the pavement to the other
        self.slope = float(np.mean([(self.corner[(4, r)][1] - self.corner[(0, r)][1]) /
                                    (self.corner[(4, r)][0] - self.corner[(0, r)][0]) for r in (0, 1)]))
        self.tile = fc["grid"]["mean_tile_width"]
        self.d2 = fc["right_diagonals"]["x_at_horizon_weighted_mean_of_full_diagonals"]
        self.d1 = fc["left_diagonals"]["x_at_horizon_weighted_mean_of_full_diagonals"]

    def joint_x(self, col, y):
        c, u = self.col[col]
        return c[0] + u[0] / u[1] * (y - c[1])

    def seen_joints(self):
        """(column, y from, y to) of every stretch of an orthogonal joint that is visible in the painting."""
        both = self.fc["orthogonal_joints"] + self.fc["far_pieces_of_orthogonal_joints"]
        return [(o["col"], o["visible_y"][0], o["visible_y"][1]) for o in both]

    def rows(self):
        """Every row as (label, visible pieces, dashed pieces). A piece is ((x1, y1), (x2, y2))."""
        out = []
        measured = [(f"row {r['row']}", r["pieces"]) for r in self.fc["rows"]]
        measured += [("far", pcs) for pcs in self.fc["far_rows"]["pieces"]]
        for label, pcs in measured:
            pcs = sorted(pcs)
            seen = [((p[0], p[2]), (p[1], p[3])) for p in pcs]
            hidden = [(a[1], b[0]) for a, b in zip(seen, seen[1:])]
            x_end, y_end = seen[-1][1]
            xw = self.joint_x(4, y_end)
            xw = self.joint_x(4, y_end + self.slope * (xw - x_end))
            if xw - x_end > 20:   # on to the foot of the house wall
                hidden.append(((x_end, y_end), (xw, y_end + self.slope * (xw - x_end))))
            out.append((label, seen, hidden))
        for k in (9, 10, 11, 12):   # rows wholly behind the figures: the near grid continued
            y = self.fc["row_model"]["predicted_y_of_rows_9_to_23"][str(k)]
            xa, xb = self.joint_x(-1, y), self.joint_x(4, y)
            out.append((f"row {k}", [], [((xa, y + self.slope * (xa - self.vx)), (xb, y + self.slope * (xb - self.vx)))]))
        return out


def main_diagram(folder, m, rows, fc):
    left, right, top, bottom = 130, 330, 110, 800
    src = Image.open(IMAGE).convert("RGB")
    w, h = src.size
    faded = Image.blend(src, Image.new("RGB", src.size, (255, 255, 255)), 0.42)
    canvas = Image.new("RGB", (w + left + right, h + top + bottom), (255, 255, 255))
    canvas.paste(faded, (left, top))
    d = ImageDraw.Draw(canvas, "RGBA")
    vx, vy = m["vp"]
    P = lambda x, y: (x + left, y + top)
    f_big, f_med, f_small, f_letter = font(52, True), font(40), font(34), font(50, True)

    # --- pavement joints: solid where they are seen in the painting, dashed where figures hide them
    fl = Floor(fc, (vx, vy))
    y0 = fc["grid"]["front_edge_y_at_vp_x"]
    for label, seen, hidden in fl.rows():
        for p, q in hidden:
            dashed(d, P(*p), P(*q), CYAN + (255,), 3, 18, 12)
        for p, q in seen:
            d.line([P(*p), P(*q)], fill=CYAN + (255,), width=5)
        if label in ("row 0", "row 1", "row 2", "row 3", "row 4"):
            y = seen[-1][1][1]
            tag(d, P(fl.joint_x(4, y) + 26, y), label, f_small, CYAN, pad=4)
        elif label in ("row 5", "row 6", "row 7", "row 8"):
            tag(d, P(seen[0][0][0] - 14, seen[0][0][1]), label, f_small, CYAN, anchor="rm", pad=4)
    tag(d, P(-118, 2886), "rows 9-12 hidden", f_small, CYAN, pad=4)
    tag(d, P(-118, 2712), "far rows, all seen", f_small, CYAN, pad=4)
    for c in (-2, -1, 0, 1, 2, 3, 4):
        y_low = fl.corner[(c, 0)][1] if (c, 0) in fl.corner else max(yb for cc, ya, yb in fl.seen_joints() if cc == c)
        dashed(d, P(fl.joint_x(c, y_low), y_low), P(fl.joint_x(c, FAR_EDGE_Y), FAR_EDGE_Y), CYAN + (255,), 3, 18, 12)
    for c, ya, yb in fl.seen_joints():
        d.line([P(fl.joint_x(c, ya), ya), P(fl.joint_x(c, yb), yb)], fill=CYAN + (255,), width=5)
    # --- tile diagonals through measured corners, continued to the horizon
    for fam, sign in (("right_diagonals", 1), ("left_diagonals", -1)):
        for ch in fc[fam]["full_diagonals"]:
            if ch["tiles"] < 2:
                continue
            start, end = np.array(ch["p"]), np.array([ch["x_at_horizon"], vy])
            if sign < 0:  # D1 is far outside the sheet: stop at the left margin
                end = start + (end - start) * (-left + 12 - start[0]) / (end[0] - start[0])
            dashed(d, P(*start), P(*end), MAGENTA + (255,), 3)
    d2 = P(fl.d2, vy)
    d.ellipse([d2[0] - 16, d2[1] - 16, d2[0] + 16, d2[1] + 16], fill=MAGENTA + (255,), outline=(255, 255, 255, 255), width=4)
    tag(d, (d2[0] + 20, d2[1] - 70), "D2", f_letter, MAGENTA, anchor="lm", pad=4)
    tag(d, (left - 118, top + vy + 330), "to D1", f_small, MAGENTA, anchor="lm", pad=4)

    # --- horizon and central vertical
    d.line([(0, top + vy), (canvas.size[0], top + vy)], fill=BLUE + (255,), width=6)
    dashed(d, P(vx, 0), P(vx, h), BLUE + (200,), 3, 22, 22)
    tag(d, P(1640, vy - 52), f"HORIZON  HL   y = {vy:.0f} px  ({100 * vy / h:.1f} % of the height from the top)", f_med, BLUE)
    tag(d, P(vx + 16, 60), f"central vertical  x = {vx:.0f} px ({100 * vx / w:.1f} % from the left)", f_small, BLUE)

    # --- measured receding lines: thick over the measured extent, thin extension to the vanishing point
    keys = {e["key"]: e for e in m["elements"]}
    for r in rows:
        if r["element"] not in keys or r["extent_px"] < 150:
            continue
        col = colour(r["deviation_deg"])
        p1, p2 = np.array([r["x1"], r["y1"]]), np.array([r["x2"], r["y2"]])
        if r["element"] in ("pavement", "street_wall"):   # a fit can run on past the front edge of the pavement
            lo, hi = (p1, p2) if p1[1] < p2[1] else (p2, p1)
            if hi[1] > y0:
                hi = lo + (hi - lo) * (y0 - lo[1]) / (hi[1] - lo[1])
            p1, p2 = lo, hi
        near = p1 if np.hypot(*(p1 - [vx, vy])) < np.hypot(*(p2 - [vx, vy])) else p2
        u = (p2 - p1) / np.hypot(*(p2 - p1))
        foot = near + u * ((np.array([vx, vy]) - near) @ u)   # closest approach of the line to V
        d.line([P(*near), P(*foot)], fill=col + (150,), width=2)
        d.line([P(*p1), P(*p2)], fill=col + (255,), width=6)

    # --- vanishing point
    c = P(vx, vy)
    d.ellipse([c[0] - 26, c[1] - 26, c[0] + 26, c[1] + 26], outline=(255, 255, 255, 255), width=12)
    d.ellipse([c[0] - 24, c[1] - 24, c[0] + 24, c[1] + 24], outline=BLUE + (255,), width=7)
    d.line([(c[0] - 44, c[1]), (c[0] + 44, c[1])], fill=BLUE + (255,), width=4)
    d.line([(c[0], c[1] - 44), (c[0], c[1] + 44)], fill=BLUE + (255,), width=4)
    tag(d, (c[0] - 40, c[1] + 86), f"V  central vanishing point ({vx:.0f}, {vy:.0f})", f_med, BLUE, anchor="lm")

    # --- element letters
    for key, spots in LABELS.items():
        if key not in keys:
            continue
        e = keys[key]
        col = colour(e["mean_abs_dev_deg"])
        for (x, y) in spots:
            q = P(x, y)
            d.ellipse([q[0] - 38, q[1] - 38, q[0] + 38, q[1] + 38], fill=(255, 255, 255, 245), outline=col + (255,), width=6)
            d.text(q, e["letter"], font=f_letter, fill=col, anchor="mm")

    # --- title and legend
    d.text((left, 28), "Linear perspective measured from the image alone", font=f_big, fill=INK)
    y = top + h + 30
    x1, x2 = left, left + 1730
    d.text((x1, y), "How to read it", font=f_med, fill=INK)
    items = [
        (BLUE, f"V = central vanishing point ({vx:.0f}, {vy:.0f}) px, good to about +/-5 px.  HL = horizon through V."),
        (GREEN, f"thick = edge measured on the painting, thin = its extension. Green: passes V within {TIGHT} deg"),
        (ORANGE, f"orange: passes V within {LOOSE} deg"),
        (RED, f"red: misses V by more than {LOOSE} deg"),
        (CYAN, f"pavement joints: solid = seen in the painting, dashed = continued behind the figures. Tile = {fl.tile:.0f} px at the front"),
        (MAGENTA, f"diagonals through measured tile corners: they meet the horizon at D2 (x = {fl.d2:.0f}) and D1 (x = {fl.d1:.0f}, off the sheet)"),
    ]
    for i, (col, text) in enumerate(items):
        yy = y + 70 + i * 52
        d.line([(x1, yy), (x1 + 70, yy)], fill=col + (255,), width=8)
        d.text((x1 + 90, yy), text, font=f_small, fill=INK, anchor="lm")
    d.text((x1, y + 70 + len(items) * 52 + 12), "Letters = building elements; the colour of a letter is the element's mean deviation.",
           font=f_small, fill=INK)
    d.text((x1, y + 70 + len(items) * 52 + 60), "Element   lines   mean / largest angle by which its lines miss V",
           font=f_med, fill=INK)
    for i, e in enumerate(m["elements"]):
        col_x = x1 + (i % 2) * 1640
        yy = y + 70 + len(items) * 52 + 130 + (i // 2) * 50
        d.text((col_x, yy), e["letter"], font=font(36, True), fill=colour(e["mean_abs_dev_deg"]), anchor="lm")
        text = f"{e['label']}:  {e['n_lines']};  {e['mean_abs_dev_deg']:.2f} / {e['max_abs_dev_deg']:.2f} deg"
        d.text((col_x + 44, yy), text, font=font(31), fill=INK, anchor="lm")

    out = canvas.resize((round(canvas.size[0] * 0.75), round(canvas.size[1] * 0.75)), Image.LANCZOS)
    out.save(folder / "perspective_diagram.jpg", quality=88)
    print("perspective_diagram.jpg", out.size)


def detail(folder, m, rows, half=90, zoom=8):
    vx, vy = m["vp"]
    src = Image.open(IMAGE).convert("RGB")
    x0, y0 = round(vx) - half, round(vy) - half
    crop = src.crop((x0, y0, x0 + 2 * half, y0 + 2 * half)).resize((2 * half * zoom,) * 2, Image.BICUBIC)
    img = Image.blend(crop, Image.new("RGB", crop.size, (255, 255, 255)), 0.55)
    d = ImageDraw.Draw(img, "RGBA")
    P = lambda x, y: ((x - x0) * zoom, (y - y0) * zoom)
    size = 2 * half * zoom
    keys = {e["key"]: e for e in m["elements"]}
    d.line([(0, P(0, vy)[1]), (size, P(0, vy)[1])], fill=BLUE + (255,), width=3)
    for r in rows:
        if r["element"] not in keys or r["extent_px"] < 150:
            continue
        p1, p2 = np.array([r["x1"], r["y1"]]), np.array([r["x2"], r["y2"]])
        u = (p2 - p1) / np.hypot(*(p2 - p1))
        foot = p1 + u * ((np.array([vx, vy]) - p1) @ u)
        a, b = foot - u * 3 * half, foot + u * 3 * half
        d.line([P(*a), P(*b)], fill=colour(r["deviation_deg"]) + (150,), width=2)
    c = P(vx, vy)
    r5 = 5 * zoom
    d.ellipse([c[0] - r5, c[1] - r5, c[0] + r5, c[1] + r5], outline=BLUE + (255,), width=5)
    d.line([(c[0] - 14, c[1]), (c[0] + 14, c[1])], fill=BLUE + (255,), width=4)
    d.line([(c[0], c[1] - 14), (c[0], c[1] + 14)], fill=BLUE + (255,), width=4)
    f1, f2 = font(30, True), font(26)
    tag(d, (c[0] + r5 + 12, c[1] - r5 - 6), f"V ({vx:.1f}, {vy:.1f}), circle = 5 px", f1, BLUE)
    for e in m["elements"]:   # where each element converges on its own
        if "own_vp" not in e:
            continue
        ox, oy = e["own_vp"]
        if abs(ox - vx) < half - 6 and abs(oy - vy) < half - 6:
            q = P(ox, oy)
            d.rectangle([q[0] - 9, q[1] - 9, q[0] + 9, q[1] + 9], fill=INK + (255,))
            tag(d, (q[0] + 16, q[1]), e["letter"], f1, INK, pad=4)
    tag(d, (16, 30), f"Every measured receding line, extended past V. Enlarged {zoom}x; frame = {2 * half} px wide.", f2, INK)
    tag(d, (16, 76), "Black squares: point where one element's lines converge on their own (letter = element).", f2, INK)
    tag(d, (16, size - 34), f"green < {TIGHT} deg, orange < {LOOSE} deg, red > {LOOSE} deg from V;  blue line = horizon", f2, INK)
    d.line([(size - 16 - 10 * zoom, size - 80), (size - 16, size - 80)], fill=INK + (255,), width=6)
    tag(d, (size - 16 - 10 * zoom, size - 112), "10 px", f2, INK, pad=3)
    img.save(folder / "vp_detail.jpg", quality=88)
    print("vp_detail.jpg", img.size)


def floor_figure(folder, m, fc):
    """The pavement test on one sheet: an overview and enlargements of V, D1 and D2."""
    vx, vy = m["vp"]
    fl = Floor(fc, (vx, vy))
    src = Image.open(IMAGE).convert("RGB")
    w, h = src.size
    X0, X1, Y0, Y1, sc, top = -1660, 3260, 2170, 3960, 0.5, 150
    W, H = round((X1 - X0) * sc), round((Y1 - Y0) * sc)
    zoom_top, zoom_h = top + H + 130, 440
    canvas = Image.new("RGB", (W, zoom_top + zoom_h + 150), (255, 255, 255))
    part = Image.blend(src, Image.new("RGB", src.size, (255, 255, 255)), 0.5).crop((0, Y0, w, Y1))
    canvas.paste(part.resize((round(w * sc), H), Image.LANCZOS), (round(-X0 * sc), top))
    d = ImageDraw.Draw(canvas, "RGBA")
    P = lambda x, y: ((x - X0) * sc, top + (y - Y0) * sc)
    f_title, f_med, f_small = font(44, True), font(30), font(25)
    families = (("right_diagonals", MAGENTA, "D2"), ("left_diagonals", VIOLET, "D1"))

    # --- overview
    d.line([P(X0, vy), P(X1, vy)], fill=BLUE + (255,), width=3)
    for label, seen, hidden in fl.rows():
        for p, q in seen:
            d.line([P(*p), P(*q)], fill=CYAN + (255,), width=2)
    for o in fc["orthogonal_joints"]:      # each fitted joint, continued to the horizon
        ya, yb = o["visible_y"]
        d.line([P(fl.joint_x(o["col"], ya), ya), P(o["x_at_horizon"], vy)], fill=GREEN + (130,), width=1)
        d.line([P(fl.joint_x(o["col"], ya), ya), P(fl.joint_x(o["col"], yb), yb)], fill=GREEN + (255,), width=4)
    for o in fc["far_pieces_of_orthogonal_joints"]:
        ya, yb = o["visible_y"]
        c, u = np.array(o["c"]), np.array(o["u"])
        xa, xb = c[0] + u[0] / u[1] * (ya - c[1]), c[0] + u[0] / u[1] * (yb - c[1])
        d.line([P(xa, ya), P(xb, yb)], fill=GREEN + (255,), width=4)
    for fam, colr, name in families:
        for ch in fc[fam]["full_diagonals"]:
            d.line([P(*ch["p"]), P(ch["x_at_horizon"], vy)], fill=colr + (230,), width=2)
            q = P(ch["x_at_horizon"], vy)
            d.line([(q[0], q[1] - 12), (q[0], q[1] + 12)], fill=colr + (255,), width=3)
        best, sd = fc[fam]["x_at_horizon_weighted_mean_of_full_diagonals"], fc[fam]["sd"]
        edge, anchor = ((W - 14, "rm") if name == "D2" else (14, "lm"))
        tag(d, (edge, P(0, vy - 70)[1]), f"{name}:  x = {best:.0f} +/- {sd:.0f}", f_med, colr, anchor=anchor, pad=5)
    for (c, r), pt in fl.corner.items():
        q = P(*pt)
        d.ellipse([q[0] - 5, q[1] - 5, q[0] + 5, q[1] + 5], fill=INK + (255,), outline=(255, 255, 255, 255))
    q = P(vx, vy)
    d.ellipse([q[0] - 9, q[1] - 9, q[0] + 9, q[1] + 9], outline=BLUE + (255,), width=4)
    tag(d, P(vx, vy - 70), f"V ({vx:.0f}, {vy:.0f})", f_med, BLUE, anchor="mm", pad=5)
    tag(d, P(-900, vy + 44), "horizon through V", f_small, BLUE, pad=4)
    d.rectangle([P(0, Y0), P(w, Y1)], outline=INK + (120,), width=1)
    d.text((20, 18), "Pavement test: do the joints meet at V, and the tile diagonals at the distance points?", font=f_title, fill=INK)
    d.text((20, 78), "Black dots = tile corners measured on the painting. Green = orthogonal joints (thick where seen), "
           "magenta and violet = diagonals drawn through the measured corners and continued to the horizon.", font=f_small, fill=INK)

    # --- three enlargements on the horizon
    pw = (W - 4 * 30) // 3
    c3 = fc["central_three"]
    panels = [("left_diagonals", (-1600, -1400), 4), (None, (vx - 50, vx + 50), 8), ("right_diagonals", (2940, 3140), 4)]
    for i, (fam, (xa, xb), z) in enumerate(panels):
        px0 = 30 + i * (pw + 30)
        box = [px0, zoom_top, px0 + pw, zoom_top + zoom_h]
        half = zoom_h / 2 / z
        Z = lambda x, y, px0=px0, xa=xa, z=z: (px0 + (x - xa) * pw / (xb - xa), zoom_top + zoom_h / 2 + (y - vy) * z)
        if fam is None:   # the painting itself around V
            x_lo, y_lo = int(xa), int(vy - half)
            piece = src.crop((x_lo, y_lo, int(xb) + 1, int(vy + half) + 1))
            piece = Image.blend(piece, Image.new("RGB", piece.size, (255, 255, 255)), 0.6)
            piece = piece.resize((round(piece.size[0] * pw / (xb - xa)), round(piece.size[1] * z)), Image.BICUBIC)
            canvas.paste(piece.crop((0, 0, pw, zoom_h)), (round(Z(x_lo, y_lo)[0]), round(Z(x_lo, y_lo)[1])))
        layer = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
        ld = ImageDraw.Draw(layer)
        ld.line([Z(xa, vy), Z(xb, vy)], fill=BLUE + (255,), width=3)
        bars = []
        if fam is None:
            names = {-1: "joint -1", 0: "joint 0", 1: "joint 1", 2: "joint 2", 3: "joint 3", 4: "wall foot"}
            for o in fc["orthogonal_joints"]:
                c, u = np.array(o["c"]), np.array(o["u"])
                x_of = lambda y: c[0] + u[0] / u[1] * (y - c[1])
                colr = GREEN if o["col"] in (1, 2, 3) else CYAN
                ld.line([Z(x_of(vy - half), vy - half), Z(x_of(vy + half), vy + half)], fill=colr + (255,), width=3)
                bars.append((names[o["col"]], o["x_at_horizon"], o["x_at_horizon_sd"], colr))
            for o in fc["far_pieces_of_orthogonal_joints"]:
                bars.append((f"joint {o['col']}, far piece", o["x_at_horizon"], o["x_at_horizon_sd"], GREY))
            bars.sort(key=lambda t: t[1])
            q = Z(vx, vy)
            ld.ellipse([q[0] - 5 * z, q[1] - 5 * z, q[0] + 5 * z, q[1] + 5 * z], outline=BLUE + (255,), width=4)
            q = Z(*c3["common_point"])
            ld.line([(q[0] - c3["sd"][0] * z, q[1]), (q[0] + c3["sd"][0] * z, q[1])], fill=INK + (255,), width=4)
            ld.line([(q[0], q[1] - c3["sd"][1] * z), (q[0], q[1] + c3["sd"][1] * z)], fill=INK + (255,), width=4)
            title = (f"Around V, enlarged {z}x. Green: joints 1, 2, 3; cyan: joints -1, 0 and the wall foot.",
                     "Blue circle: 5 px around V. Black cross: where joints 1, 2, 3 meet, +/- 1 sd.")
        else:
            colr = MAGENTA if fam == "right_diagonals" else VIOLET
            for ch in fc[fam]["full_diagonals"]:
                p, u = np.array(ch["p"]), np.array(ch["u"])
                x_of = lambda y: p[0] + u[0] / u[1] * (y - p[1])
                ld.line([Z(x_of(vy - half), vy - half), Z(x_of(vy + half), vy + half)], fill=colr + (255,), width=3)
                bars.append((f"{ch['tiles']} tile" + ("s" if ch["tiles"] > 1 else ""), ch["x_at_horizon"], ch["x_at_horizon_sd"], colr))
            best, sd = fc[fam]["x_at_horizon_weighted_mean_of_full_diagonals"], fc[fam]["sd"]
            q = Z(best, vy)
            ld.rectangle([q[0] - sd * z * pw / ((xb - xa) * z), zoom_top, q[0] + sd * z * pw / ((xb - xa) * z), zoom_top + zoom_h],
                         fill=colr + (45,))
            ld.line([(q[0], zoom_top), (q[0], zoom_top + zoom_h)], fill=colr + (255,), width=2)
            name = "D2" if fam == "right_diagonals" else "D1"
            title = (f"Around {name}, enlarged {z}x. Every diagonal through measured corners.",
                     f"Band: mean crossing, x = {best:.0f} +/- {sd:.0f}, which is {abs(best - vx):.0f} px from V.")
        # crossing of each line with the horizon, +/- one standard deviation, on its own level
        text_x, anchor = (px0 + 12, "lm") if fam == "left_diagonals" else (px0 + pw - 12, "rm")
        for n, (text, x, sd, colr) in enumerate(bars):
            yy = zoom_top + 20 + n * 22 if fam is None else zoom_top + 26 + n * 30
            a_, b_ = Z(x - sd, vy)[0], Z(x + sd, vy)[0]
            ld.line([(a_, yy), (b_, yy)], fill=colr + (255,), width=5)
            ld.ellipse([Z(x, vy)[0] - 6, yy - 6, Z(x, vy)[0] + 6, yy + 6], fill=colr + (255,), outline=(255, 255, 255, 255))
            tag(ld, (text_x, yy), f"{text}: {x:.0f} +/- {max(sd, 1):.0f}", font(19), INK, anchor=anchor, pad=2, back=(255, 255, 255, 215))
        mask = Image.new("L", canvas.size, 0)
        ImageDraw.Draw(mask).rectangle(box, fill=255)
        canvas.paste(Image.alpha_composite(canvas.convert("RGBA"), layer).convert("RGB"), (0, 0), mask)
        d = ImageDraw.Draw(canvas, "RGBA")
        d.rectangle(box, outline=INK + (255,), width=2)
        d.text((px0, zoom_top - 62), title[0], font=font(21), fill=INK)
        d.text((px0, zoom_top - 34), title[1], font=font(21), fill=INK)
        # scale bar
        bar = 10 if fam is None else 20
        x_end = px0 + pw - 16
        d.line([(x_end - bar * pw / (xb - xa), box[3] - 18), (x_end, box[3] - 18)], fill=INK + (255,), width=5)
        d.text((x_end - bar * pw / (xb - xa) - 8, box[3] - 18), f"{bar} px", font=font(19), fill=INK, anchor="rm")
    yb = zoom_top + zoom_h + 22
    d.text((30, yb), "Bars at the top of each panel: where each line crosses the horizon, with one standard deviation "
           "(joints: refitted from resampled stretches; diagonals: corners moved by 1 px). Grey = far pieces of joints.", font=f_small, fill=INK)
    d.text((30, yb + 36), f"The rows of the pavement slope {fc['row_slope_deg']:+.2f} deg (they rise to the right), so the right diagonals "
           "cross the level horizon a little nearer to V and the left ones a little farther.", font=f_small, fill=INK)
    d.text((30, yb + 72), f"On a horizon through V that slopes like the rows, the two distances are "
           f"{fc['right_diagonals']['distance_from_vp_along_horizon_tilted_like_rows']:.0f} px (right) and "
           f"{fc['left_diagonals']['distance_from_vp_along_horizon_tilted_like_rows']:.0f} px (left).", font=f_small, fill=INK)
    canvas.save(folder / "floor_check.jpg", quality=88)
    print("floor_check.jpg", canvas.size)


def arrow_dim(d, p, q, text, fnt, fill=INK, offset=(0, -16), anchor="mm"):
    """A dimension line from p to q with end ticks and a label at its middle."""
    p, q = np.array(p, float), np.array(q, float)
    u = (q - p) / max(np.hypot(*(q - p)), 1e-9)
    n = np.array([-u[1], u[0]])
    d.line([tuple(p), tuple(q)], fill=fill + (255,), width=3)
    for e in (p, q):
        d.line([tuple(e - n * 9), tuple(e + n * 9)], fill=fill + (255,), width=3)
    mid = (p + q) / 2 + np.array(offset)
    tag(d, tuple(mid), text, fnt, fill, anchor=anchor, pad=3)


def viewer_figure(folder, m, fc):
    """Where the eye is, measured in floor tiles: a section along the line of sight and a plan."""
    v = fc["viewer"]
    vx, vy = m["vp"]
    dist, ledge = v["eye_to_first_row_in_tile_depths_from_rows"], v["ledge_depth_in_tiles"]
    eye_h, side = v["eye_height_in_tile_widths"], v["eye_sideways_tiles_right_of_joint_0"]
    wl = v["tile_width_px_at_ledge_front_edge"]          # px width of a tile lying in the picture plane
    src_w, src_h = Image.open(IMAGE).size
    up, down, left, right = vy / wl, (src_h - vy) / wl, vx / wl, (src_w - vx) / wl   # picture around the eye's foot point, tiles
    s, z0, top1 = 92, 300, 190                           # px per tile; page x of the eye; top of the section
    far = 9.4
    Zx = lambda zt: z0 + (zt + dist) * s
    ys = lambda ht: top1 + (eye_h + up - ht) * s
    top2 = ys(eye_h - down) + 290
    yp = lambda xt: top2 + (xt - (side - left)) * s
    W, H = round(Zx(far)) + 250, round(yp(side + right)) + 150
    canvas = Image.new("RGB", (W, H), (255, 255, 255))
    d = ImageDraw.Draw(canvas, "RGBA")
    f_title, f_med, f_small = font(40, True), font(27), font(23)
    d.text((24, 18), "Where the viewer's eye is, in floor tiles", font=f_title, fill=INK)
    d.text((24, 72), f"Eye: {dist - ledge:.2f} tiles from the picture plane (front of the stone ledge), {dist:.2f} tiles from the first joint of the tiles,",
           font=f_med, fill=INK)
    d.text((24, 106), f"{eye_h:.2f} tiles above the floor, straight in front of joint 2 (the middle of the four tiles).", font=f_med, fill=INK)

    # --- section
    d.text((24, top1 - 40), "Section along the line of sight (seen from the viewer's left)", font=font(27, True), fill=INK)
    eye = (Zx(-dist), ys(eye_h))
    dashed(d, (Zx(-dist) - 110, ys(0)), (Zx(-ledge), ys(0)), GREY + (255,), 2, dash=14, gap=10)
    d.text((Zx(-dist) + 16, ys(0) - 34), "floor level continued (not in the picture)", font=f_small, fill=GREY)
    d.line([(Zx(-ledge), ys(0)), (Zx(0), ys(0))], fill=GREY + (255,), width=9)
    d.line([(Zx(0), ys(0)), (Zx(far), ys(0))], fill=CYAN + (255,), width=5)
    for k in range(9):
        d.line([(Zx(k), ys(0) - 12), (Zx(k), ys(0) + 12)], fill=CYAN + (255,), width=4)
        d.text((Zx(k), ys(0) + 16), str(k), font=f_small, fill=CYAN, anchor="ma")
        d.line([eye, (Zx(k), ys(0))], fill=GREY + (150,), width=1)
        t = (dist - ledge) / (dist + k)                  # where this sight line crosses the picture plane
        q = (Zx(-ledge), eye[1] + (ys(0) - eye[1]) * t)
        d.ellipse([q[0] - 5, q[1] - 5, q[0] + 5, q[1] + 5], fill=CYAN + (255,))
    tag(d, (Zx(4.4), ys(0) - 34), "pavement joints (rows 0 to 8 measured)", f_small, CYAN, anchor="mm", pad=3)
    d.line([(Zx(-ledge), ys(eye_h + up)), (Zx(-ledge), ys(eye_h - down))], fill=INK + (255,), width=7)
    tag(d, (Zx(-ledge) + 16, ys(eye_h + up) + 22), "picture plane (top edge of the painting here)", f_small, INK, pad=3)
    tag(d, (Zx(-ledge) + 16, ys(eye_h - down) + 20), "bottom edge of the painting", f_small, INK, pad=3)
    tag(d, (Zx(-ledge) + 16, ys(eye_h * 0.55)), "dots: where the joints appear in the picture", f_small, CYAN, pad=3)
    dashed(d, eye, (Zx(far), eye[1]), BLUE + (255,), 3, dash=20, gap=12)
    tag(d, (Zx(4.4), eye[1] - 24), "eye level = horizon of the picture", f_small, BLUE, anchor="mm", pad=3)
    d.ellipse([eye[0] - 11, eye[1] - 11, eye[0] + 11, eye[1] + 11], fill=RED + (255,), outline=(255, 255, 255, 255))
    tag(d, (eye[0], eye[1] - 34), "eye", f_med, RED, anchor="mm", pad=3)
    arrow_dim(d, (eye[0] - 60, ys(0)), (eye[0] - 60, eye[1]), f"{eye_h:.2f} tiles", f_med, offset=(-12, 0), anchor="rm")
    arrow_dim(d, (eye[0], ys(0) + 120), (Zx(-ledge), ys(0) + 120), f"{dist - ledge:.2f} tiles to the picture plane", f_med, offset=(0, -22))
    arrow_dim(d, (eye[0], ys(0) + 200), (Zx(0), ys(0) + 200), f"{dist:.2f} tiles to the first joint (row 0)", f_med, offset=(0, 26))

    # --- plan
    d.text((24, top2 - 70), "Plan (seen from above; the viewer's left is up)", font=font(27, True), fill=INK)
    pe = (Zx(-dist), yp(side))
    d.rectangle([Zx(-ledge), yp(side - left), Zx(0), yp(side + right)], fill=GREY + (70,))
    for c in range(5):
        d.line([(Zx(0), yp(c)), (Zx(8.6), yp(c))], fill=GREEN + (255,), width=5 if c == 2 else 3)
        d.text((Zx(8.6) + 10, yp(c)), "foot of the house wall" if c == 4 else f"joint {c}", font=f_small, fill=GREEN, anchor="lm")
    for k in range(9):
        d.line([(Zx(k), yp(0)), (Zx(k), yp(4))], fill=CYAN + (255,), width=3)
    d.line([(Zx(-ledge), yp(side - left)), (Zx(-ledge), yp(side + right))], fill=INK + (255,), width=7)
    tag(d, (Zx(-ledge) + 18, yp(side + right) - 60), "picture plane: the painting", f_small, INK, pad=3)
    tag(d, (Zx(-ledge) + 18, yp(side + right) - 26), f"is {left + right:.2f} tiles wide here", f_small, INK, pad=3)
    for edge in (side - left, side + right):
        d.line([pe, (Zx(-ledge), yp(edge))], fill=GREY + (200,), width=2)
    dashed(d, pe, (Zx(8.5), pe[1]), BLUE + (255,), 3, dash=20, gap=12)
    tag(d, (Zx(4.4), pe[1] + 26), "straight ahead of the eye: towards V", f_small, BLUE, anchor="mm", pad=3)
    d.ellipse([pe[0] - 11, pe[1] - 11, pe[0] + 11, pe[1] + 11], fill=RED + (255,), outline=(255, 255, 255, 255))
    tag(d, (pe[0], pe[1] - 34), "eye", f_med, RED, anchor="mm", pad=3)
    arrow_dim(d, (Zx(-ledge) - 50, yp(0)), (Zx(-ledge) - 50, yp(side)), f"{side:.2f} tiles", f_med, offset=(-12, 0), anchor="rm")
    yb = yp(side + right) + 40
    d.text((24, yb), "One tile = one pavement tile, taken as square (the picture cannot show whether a tile is as deep as it is wide). "
           "In front of row 0 lies a plain stone ledge.", font=f_small, fill=INK)
    d.text((24, yb + 32), "The picture plane is put at the front face of that ledge (the face with the inscription). "
           "That is a choice; see the write-up.", font=f_small, fill=INK)
    canvas.save(folder / "viewer_position.jpg", quality=90)
    print("viewer_position.jpg", canvas.size)


def ceiling_figure(folder, m, fc):
    """The ceiling of the Virgin's room: fitted mouldings, crossings and cell diagonals, and where they lead."""
    path = folder / "ceiling_check.json"
    if not path.exists():
        print("no ceiling_check.json: run check_ceiling.py first")
        return
    cc = json.loads(path.read_text())
    vx, vy = m["vp"]
    src = Image.open(IMAGE).convert("RGB")
    w, h = src.size
    cx0, cy0, cx1, cy1, z, top = 1795, 1778, 2235, 1946, 5.5, 200
    zw, zh = round((cx1 - cx0) * z), round((cy1 - cy0) * z)
    X0, X1, Y0, Y1, sc = -1660, 3260, 1640, 2400, 0.5
    W = round((X1 - X0) * sc)
    ov_top = top + zh + 100
    canvas = Image.new("RGB", (W, ov_top + round((Y1 - Y0) * sc) + 150), (255, 255, 255))
    f_title, f_med, f_small = font(44, True), font(30), font(25)
    left0 = (W - zw) // 2
    Z = lambda x, y: (left0 + (x - cx0) * z, top + (y - cy0) * z)
    piece = src.crop((cx0, cy0, cx1, cy1)).resize((zw, zh), Image.BICUBIC)
    canvas.paste(Image.blend(piece, Image.new("RGB", piece.size, (255, 255, 255)), 0.12), (left0, top))
    layer = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    y_on = lambda t, x: t["c"][1] + t["u"][1] / t["u"][0] * (x - t["c"][0])
    for t in cc["level_mouldings"]:
        xa, xb = t["visible_x"]
        ld.line([Z(xa, y_on(t, xa)), Z(xb, y_on(t, xb))], fill=CYAN + (255,), width=2)
        tag(ld, Z(2229, y_on(t, 2229) - 7), f"T{t['number']}", font(24, True), CYAN, anchor="rm", pad=2)
    for r in cc["receding_lines"]:
        bead = r["name"].startswith("bead")
        colr = GREEN if bead else ORANGE
        c, u = np.array(r["c"]), np.array(r["u"])
        ld.line([Z(cx0 - 60, y_on(r, cx0 - 60)), Z(cx1 + 60, y_on(r, cx1 + 60))], fill=colr + (110,), width=1)
        ld.line([Z(*r["ends"][0]), Z(*r["ends"][1])], fill=colr + (255,), width=2)
    names = {"a": (1848, 1836), "b": (1905, 1905), "c": (2105, 1909)}
    for name, (x, y) in names.items():
        tag(ld, Z(x, y), name, font(26, True), GREEN, anchor="mm", pad=2)
    for g in cc["diagonals"]:
        colr = MAGENTA if g["direction"].startswith("right") else VIOLET
        if "hidden" in g["span"]:
            dashed(ld, Z(*g["p"]), Z(*g["q"]), colr + (255,), 3, dash=18, gap=12)
        elif g["span"] != "one cell" or g["direction"].startswith("left"):
            ld.line([Z(*g["p"]), Z(*g["q"])], fill=colr + (255,), width=3)
    for t in cc["crossings"]:
        q = Z(t["x"], t["y"])
        ld.ellipse([q[0] - 8, q[1] - 8, q[0] + 8, q[1] + 8], fill=(255, 255, 255, 255), outline=INK + (255,), width=3)
        tag(ld, (q[0] + 14, q[1] + 24), f"({t['bead']},{t['level']})", font(22, True), INK, pad=2)
    mask = Image.new("L", canvas.size, 0)
    ImageDraw.Draw(mask).rectangle([left0, top, left0 + zw, top + zh], fill=255)
    canvas.paste(Image.alpha_composite(canvas.convert("RGBA"), layer).convert("RGB"), (0, 0), mask)
    d = ImageDraw.Draw(canvas, "RGBA")
    d.rectangle([left0, top, left0 + zw, top + zh], outline=INK + (255,), width=2)
    d.text((20, 18), "Ceiling of the Virgin's room: where its lines and the diagonals of its cells lead", font=f_title, fill=INK)
    d.text((20, 78), f"The visible piece of the ceiling, enlarged {z}x. Thin lines are fitted to the rows of pearls: cyan = level mouldings T1 to T3, "
           "green = receding mouldings a, b, c,", font=f_small, fill=INK)
    d.text((20, 110), "orange = thin gold lines. Circles = crossings of the mouldings. Magenta and violet = diagonals of the cells "
           "(dashed: its far end is hidden behind the capital).", font=f_small, fill=INK)
    d.line([(left0 + zw - 16 - 20 * z, top + zh - 18), (left0 + zw - 16, top + zh - 18)], fill=(255, 255, 255, 255), width=5)
    d.text((left0 + zw - 24 - 20 * z, top + zh - 18), "20 px", font=font(19), fill=(255, 255, 255), anchor="rm")

    # --- overview along the horizon
    P = lambda x, y: ((x - X0) * sc, ov_top + (y - Y0) * sc)
    part = Image.blend(src, Image.new("RGB", src.size, (255, 255, 255)), 0.5).crop((0, Y0, w, Y1))
    canvas.paste(part.resize((round(w * sc), round((Y1 - Y0) * sc)), Image.LANCZOS), (round(-X0 * sc), ov_top))
    d.text((20, ov_top - 60), "The same lines continued to the horizon (the painting is the faded strip; the picture ends at the thin frame).",
           font=f_small, fill=INK)
    d.line([P(X0, vy), P(X1, vy)], fill=BLUE + (255,), width=3)
    for r in cc["receding_lines"]:
        colr = GREEN if r["name"].startswith("bead") else ORANGE
        d.line([P(*r["ends"][1]), P(r["x_at_horizon"], vy)], fill=colr + (200,), width=2)
    for g in cc["diagonals"]:
        colr = MAGENTA if g["direction"].startswith("right") else VIOLET
        far_pt = P(g["x_at_horizon"], vy)
        if "hidden" in g["span"]:
            dashed(d, P(*g["p"]), far_pt, colr + (255,), 2, dash=16, gap=10)
        else:
            d.line([P(*g["p"]), far_pt], fill=colr + (230,), width=3 if g["span"] == "two cells" else 1)
        d.line([(far_pt[0], far_pt[1] - 12), (far_pt[0], far_pt[1] + 12)], fill=colr + (255,), width=3)
    two = cc["diagonals"][0]
    lefts = [g for g in cc["diagonals"] if g["direction"].startswith("left")]
    tag(d, P(two["x_at_horizon"], vy - 56), f"ceiling, right: x = {two['x_at_horizon']:.0f} +/- {two['sd']:.0f}", f_med, MAGENTA, anchor="mm", pad=4)
    tag(d, P(np.mean([g["x_at_horizon"] for g in lefts]), vy - 56),
        "ceiling, left: x = " + " and ".join(f"{g['x_at_horizon']:.0f}" for g in lefts), f_med, VIOLET, anchor="mm", pad=4)
    for fam, name in (("right_diagonals", "D2"), ("left_diagonals", "D1")):
        x = fc[fam]["x_at_horizon_weighted_mean_of_full_diagonals"]
        q = P(x, vy)
        d.line([(q[0], q[1] - 22), (q[0], q[1] + 22)], fill=INK + (255,), width=5)
        tag(d, (q[0] - 10, q[1] + 50), f"floor {name}: x = {x:.0f}", f_med, INK, anchor="lm" if name == "D1" else "rm", pad=4)
    q = P(vx, vy)
    d.ellipse([q[0] - 9, q[1] - 9, q[0] + 9, q[1] + 9], outline=BLUE + (255,), width=4)
    tag(d, P(vx, vy + 50), f"V ({vx:.0f}, {vy:.0f})", f_med, BLUE, anchor="mm", pad=4)
    d.rectangle([P(0, Y0), P(w, Y1)], outline=INK + (120,), width=1)
    yb = ov_top + round((Y1 - Y0) * sc) + 20
    mp = cc["meeting_point_all_receding_lines"]
    s_ = cc["summary"]
    d.text((20, yb), f"Receding lines of the ceiling meet at ({mp['point'][0]:.0f}, {mp['point'][1]:.0f}) +/- ({mp['sd'][0]:.0f}, {mp['sd'][1]:.0f}); "
           f"V is ({vx:.0f}, {vy:.0f}). The diagonals of the cells meet the horizon about {s_['distance_from_two_cell_diagonal']:.0f} px from V;",
           font=f_small, fill=INK)
    d.text((20, yb + 34), f"the diagonals of the floor tiles meet it about {cc['floor_viewing_distance_px']:.0f} px from V. "
           f"Tiles and cells cannot both be square: if the tiles are, the cells are {s_['cell_depth_over_width_if_seen_from_floor_distance']:.2f} "
           "times as deep as wide.", font=f_small, fill=INK)
    canvas.save(folder / "ceiling_check.jpg", quality=90)
    print("ceiling_check.jpg", canvas.size)


def main():
    folder = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent
    m, rows, fc = load(folder)
    main_diagram(folder, m, rows, fc)
    detail(folder, m, rows)
    floor_figure(folder, m, fc)
    viewer_figure(folder, m, fc)
    ceiling_figure(folder, m, fc)


if __name__ == "__main__":
    main()
