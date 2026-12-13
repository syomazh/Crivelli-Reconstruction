"""Draw the perspective diagrams from the output of measure.py.

  perspective_diagram.jpg  the whole painting with the vanishing point, horizon, measured
                           receding lines, rebuilt pavement grid and distance point
  vp_detail.jpg            8x enlargement around the vanishing point: where every measured
                           line actually passes

Usage: python draw.py [folder with measurements.json and lines.csv]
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
    return m, rows


def main_diagram(folder, m, rows):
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

    # --- pavement grid rebuilt from the measured joints (equal tiles)
    pv = m["pavement"]
    a, b, y0, tile = pv["row_model_a"], pv["row_model_b"], pv["front_edge_y"], pv["tile_width_at_front_edge_px"]
    xs = pv["orthogonal_joint_x_at_front_edge"]
    xs = [xs[0] - tile] + xs
    row_y = lambda k: vy + 1.0 / (a + b * k)
    x_at = lambda x_front, y: vx + (x_front - vx) * (y - vy) / (y0 - vy)
    last = max(pv["row_number"])
    for k in range(last + 1):
        y = row_y(k)
        measured = k in pv["row_number"]
        d.line([P(x_at(xs[0], y), y), P(x_at(xs[-1], y), y)], fill=CYAN + ((255,) if measured else (150,)),
               width=5 if measured else 2)
        if measured and k <= 4:
            tag(d, P(x_at(xs[-1], y) + 26, y), f"row {k}", f_small, CYAN, pad=4)
    tag(d, P(x_at(xs[0], row_y(15)) - 250, row_y(15)), f"rows 12-{last}", f_small, CYAN, pad=4)
    for x in xs:
        d.line([P(x, y0), P(x_at(x, row_y(last)), row_y(last))], fill=CYAN + (255,), width=3)
    # --- tile diagonals to the distance points (square tiles assumed)
    dist = pv["viewing_distance_px_if_square_tiles"]
    for sign, x_start in ((1, xs[0]), (1, xs[1]), (-1, xs[-1]), (-1, xs[-2])):
        target = (vx + sign * dist, vy)
        end = target
        if sign < 0:  # D1 is far outside the sheet: stop at the left margin
            t = (-left + 12 - x_start) / (target[0] - x_start)
            end = (-left + 12, y0 + t * (target[1] - y0))
        dashed(d, P(x_start, y0), P(*end), MAGENTA + (255,), 3)
    d2 = P(vx + dist, vy)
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
        (CYAN, f"pavement grid rebuilt from measured joints (thick rows = measured). Tile = {tile:.0f} px at the front edge"),
        (MAGENTA, f"tile diagonals to distance points D1, D2 (only if tiles are square): V-D = {dist:.0f} px"),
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


def main():
    folder = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent
    m, rows = load(folder)
    main_diagram(folder, m, rows)
    detail(folder, m, rows)


if __name__ == "__main__":
    main()
