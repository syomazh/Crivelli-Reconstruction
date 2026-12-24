"""Task VI: heights of the figures in the painting and of the observer, in pavement tiles, stood on one line at one scale.

A point painted at height y px, at the distance Ze in front of the eye, is H = 4.19 + (2291 - y) * Ze / 2269 tiles above the
pavement (camera of Task I). The height of a figure is the H of its top less the H of the floor it is on. The distance comes from
its feet where they are seen, else from the floor plan (Task II). For a figure whose feet are seen, the distance cancels:

    height = (4.19 - floor) * (y_foot - y_top) / (y_foot - 2291)

Reads readings.py and the painting; writes heights.json and height_comparison.jpg. About half a minute.

    python analysis/heights/heights.py
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy.ndimage import binary_dilation, binary_erosion, binary_opening, gaussian_filter, gaussian_gradient_magnitude, watershed_ift

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "sideview"))
sys.path.insert(0, str(HERE))
import elev  # noqa: E402
from elev import D, EYE_H, VY, Z0, font  # noqa: E402
from readings import FIGURES, OUTLINES  # noqa: E402

EYE_ERR = 0.04                       # Task I: eye height 4.19-4.20, plus or minus 0.04
BACK_EDGE = 49.8 + Z0                # the ground behind the gate begins beyond the back edge of the platform (Task II)
KNEEL = (0.74, 0.72, 0.76)           # height on the knees, body upright, as a share of standing height: a general proportion of the body, NOT read in the picture


def height(y, ze, floor):
    return EYE_H + (VY - y) * ze / D - floor


def from_foot(y_foot, floor):
    return D * (EYE_H - floor) / (y_foot - VY)


# ---------------------------------------------------------------- heights
rows = []
for f in FIGURES:
    if f.get("zr"):
        zes = [z + Z0 for z in f["zr"]]
    else:
        zes = [from_foot(y, f["floor"]) for y in (f["foot"], f["foot_range"][1], f["foot_range"][0])]
    h = height(f["top"], zes[0], f["floor"])
    r = dict(no=f["no"], id=f["id"], name=f["name"], group=f["group"], distance=round(zes[0], 2), depth_Zr=round(zes[0] - Z0, 2), floor_H=f["floor"], height=h, note=f["note"],
             eye=None if f["eye"] is None else height(f["eye"], zes[0], f["floor"]),
             face=None if f["eye"] is None else (f["chin"] - f["eye"]) * zes[0] / D)
    ends = [height(f["top"] + e, z, f["floor"]) for z in zes[1:] for e in (-1.0, 1.0)]
    if f["group"] == "behind":       # on level ground (H 1.5) as given; at the least, right behind the platform's back edge on rising ground
        r["least"] = (f["foot"] - f["top"]) * BACK_EDGE / D
        ends.append(r["least"])
    r["range"] = [min(ends + [h]), max(ends + [h])]
    rows.append(r)
R = {r["id"]: r for r in rows}
P = {f["id"]: f for f in FIGURES}

# the proportions of a standing body as this painter draws it: eye height in eye-to-chin lengths, and top of the head over the eye in the same lengths
standing = ["man_far_pavement", "woman_blue", "man_green", "woman_vessel"]              # feet, eye and chin seen, face not tilted
ratio = {i: R[i]["eye"] / R[i]["face"] for i in standing}
over = {i: (P[i]["eye"] - P[i]["top"]) / (P[i]["chin"] - P[i]["eye"]) for i in ("angel", "woman_blue", "woman_vessel")}      # hair or thin veil only
m, k = float(np.mean(list(ratio.values()))), float(np.mean(list(over.values())))
obs = dict(eye=EYE_H, eye_range=[EYE_H - EYE_ERR, EYE_H + EYE_ERR], height=EYE_H * (1 + k / m),
           height_range=[(EYE_H - EYE_ERR) * (1 + min(over.values()) / max(ratio.values())), (EYE_H + EYE_ERR) * (1 + max(over.values()) / min(ratio.values()))])
for i in ("angel", "bishop", "virgin"):          # how tall the kneeling figures would stand
    r, f = R[i], P[i]
    crown = r["height"] if f["crown"] else r["eye"] + k * r["face"]
    ways = {"on their knees at 0.74 of their height (0.72-0.76)": [crown / q for q in KNEEL]}
    if i != "virgin":                            # her face is bowed too far for the length eye to chin to count
        ways["from the length of the face"] = [r["face"] * (q + k) for q in (m, min(ratio.values()), max(ratio.values()))]
    allv = [v for w in ways.values() for v in w]
    r["crown"] = crown
    r["standing"] = dict(estimate=float(np.mean([w[0] for w in ways.values()])), range=[min(allv), max(allv)], ways={a: [round(v, 2) for v in b] for a, b in ways.items()})
for r in rows:
    r["times_observer"] = r["height"] / obs["height"]


def tidy(o):
    if isinstance(o, float):
        return round(o, 5)
    if isinstance(o, dict):
        return {a: tidy(b) for a, b in o.items()}
    return [tidy(v) for v in o] if isinstance(o, list) else o


out = dict(unit="one pavement tile", camera=dict(V_y=VY, focal_px=D, eye_height=EYE_H, eye_to_row0=Z0), observer=obs,
           proportions=dict(eye_height_in_face_lengths=ratio, mean=m, head_over_eye_in_face_lengths=over, mean_over=k, face_length="eye to chin"),
           figures=rows, readings_px=[{a: b for a, b in f.items() if a in ("no", "id", "top", "eye", "chin", "foot", "foot_range", "zr")} for f in FIGURES])
(HERE / "heights.json").write_text(json.dumps(tidy(out), indent=1, ensure_ascii=False), encoding="utf-8", newline="\n")


# ---------------------------------------------------------------- cut-outs
def cutout(fid, ze, s):
    """The figure lifted from the painting along its traced outline, at s px to a tile. Returns the picture and its place (px of the painting)."""
    polys = OUTLINES[fid]
    xs, ys = [p[0] for q in polys for p in q], [p[1] for q in polys for p in q]
    x0, y0, x1, y1 = max(31, int(min(xs)) - 8), max(17, int(min(ys)) - 8), int(max(xs)) + 9, int(max(ys)) + 9
    rgb = elev.painting()[y0:y1, x0:x1]
    big = (y1 - y0) > 700
    mask = Image.new("L", (x1 - x0, y1 - y0), 0)
    for q in polys:
        ImageDraw.Draw(mask).polygon([(a - x0, b - y0) for a, b in q], fill=255)
    m0 = np.asarray(mask) > 0
    wi, wo = (5, 5) if big else (2, 2)            # within this many px the outline may move to the nearest painted edge
    sure_in, sure_out = binary_erosion(m0, iterations=wi, border_value=1), ~binary_dilation(m0, iterations=wo)
    g = np.sqrt(sum(gaussian_gradient_magnitude(rgb[:, :, c], 1.0 if big else 0.7) ** 2 for c in range(3)))
    mark = np.zeros(m0.shape, np.int16)
    mark[sure_in], mark[sure_out] = 1, 2
    if sure_in.any():
        lab = watershed_ift((np.clip(g / max(g.max(), 1), 0, 1) * 65000).astype(np.uint16), mark, structure=np.ones((3, 3)))
        thin = m0 & ~binary_opening(m0, iterations=wi + 1)            # feathers, fingers, plume: kept as traced
        m1 = gaussian_filter(((lab == 1) | thin).astype(float), 1.2 if big else 0.8) > 0.5
    else:
        m1 = m0
    q = ze / D * s                                 # sheet px to one painting px
    size = (max(1, int(round((x1 - x0) * q))), max(1, int(round((y1 - y0) * q))))
    im = Image.fromarray(rgb.astype(np.uint8)).resize(size, Image.LANCZOS if q < 1 else Image.BICUBIC)
    a = Image.fromarray((m1 * 255).astype(np.uint8)).resize(size, Image.LANCZOS if q < 1 else Image.BICUBIC).filter(ImageFilter.GaussianBlur(max(0.6, 0.35 * q)))
    im.putalpha(a)
    return im, x0, y0, q


def body(h):
    """A plain standing figure of height h (front view, half breadths), used where nothing is painted: proportions only."""
    half = [(0.0, 1.0), (0.032, 0.995), (0.052, 0.965), (0.054, 0.925), (0.042, 0.885), (0.03, 0.865), (0.034, 0.84), (0.085, 0.825), (0.122, 0.80), (0.135, 0.74), (0.138, 0.55), (0.125, 0.45), (0.13, 0.2), (0.138, 0.012), (0.12, 0.0)]
    pts = [(a * h, b * h) for a, b in half]
    return pts + [(-a, b) for a, b in reversed(pts)]


# ---------------------------------------------------------------- the line-up
S = 118
INK, GREY, BLUE, RED = (30, 30, 30), (120, 120, 120), (20, 60, 210), (190, 30, 30)
GROUPS = [("observer", "THE OBSERVER"), ("kneeling", "FOREGROUND, KNEELING"), ("landing", "ON THE STAIR LANDING"), ("pavement", "FAR PAVEMENT"), ("platform", "PLATFORM"),
          ("terrace", "TERRACE OVER THE GATE"), ("behind", "BEHIND THE GATE")]
items = [dict(id="observer", group="observer")] + rows
gap, ggap = 0.34, 0.75
pieces, x = [], 0.9
last = None
for r in items:
    if last and r["group"] != last:
        x += ggap - gap
    if r["id"] == "observer":
        L, Rr, cut = 0.72, 0.72, None
    else:
        f = P[r["id"]]
        cut = cutout(r["id"], r["distance"], S)
        im, x0, y0, q = cut
        L, Rr = (f["body"] - x0) * q / S, (x0 - f["body"]) * q / S + im.size[0] / S
        ghost = r.get("standing", {}).get("estimate", r["height"] if f["foot"] is None or f.get("ghost") else 0) * 0.14
        L, Rr = max(L, ghost, 0.62), max(Rr, ghost, 0.62)
    pieces.append((r, x + L, x, x + L + Rr, cut))
    x += L + Rr + gap
    last = r["group"]
W_t = x - gap + 0.9
TOP, BELOW = 8.35, 3.05
ML, MT = 74, 250
W, H = int(W_t * S) + 2 * ML, int((TOP + BELOW) * S) + MT
page = Image.new("RGB", (W, H), (255, 255, 255))
d = ImageDraw.Draw(page, "RGBA")
X = lambda t: ML + t * S            # noqa: E731
Y = lambda h: MT + (TOP - h) * S    # noqa: E731
f_num, f_name, f_small, f_big, f_head = font(30, True), font(25, True), font(21), font(38, True), font(24, True)


def dash(p, q, fill, width=2, on=12, off=8):
    p, q = np.array(p, float), np.array(q, float)
    n = float(np.hypot(*(q - p)))
    u, t = (q - p) / max(n, 1e-9), 0.0
    while t < n:
        d.line([tuple(p + u * t), tuple(p + u * min(t + on, n))], fill=fill, width=width)
        t += on + off


def outline(cx, h, fill, line, base=0.0):
    pts = [(X(cx + a), Y(base + b)) for a, b in body(h)]
    d.polygon(pts, fill=fill)
    for a, b in zip(pts, pts[1:] + pts[:1]):
        dash(a, b, line, 2, 9, 6)


for n in range(0, 17):                                      # the scale: a line at every tile, a fainter one at every half
    hh = n / 2
    whole = n % 2 == 0
    d.line([(X(0), Y(hh)), (X(W_t), Y(hh))], fill=(165, 165, 165, 255) if whole else (228, 228, 228, 255), width=2 if whole else 1)
    if whole:
        for xx, an in ((X(0) - 12, "rm"), (X(W_t) + 12, "lm")):
            d.text((xx, Y(hh)), str(n // 2), font=f_num, fill=INK, anchor=an)
d.line([(X(0), Y(0)), (X(W_t), Y(0))], fill=INK + (255,), width=5)

for r, cx, a, b, cut in pieces:
    if r["id"] == "observer":
        pts = [(X(cx + p), Y(q)) for p, q in body(obs["height"])]
        d.polygon(pts, fill=(70, 95, 150, 255), outline=(30, 50, 110, 255))
        continue
    f = P[r["id"]]
    if "standing" in r:
        outline(cx, r["standing"]["estimate"], (150, 150, 150, 40), (130, 130, 130, 255))
    elif f["foot"] is None or f.get("ghost"):
        outline(cx, r["height"] * 0.985, (150, 150, 150, 55), (130, 130, 130, 255))
    im, x0, y0, q = cut
    page.paste(im, (int(round(X(cx) + (x0 - f["body"]) * q)), int(round(Y(height(y0, r["distance"], r["floor_H"]))))), im)
    d = ImageDraw.Draw(page, "RGBA")
d.line([(X(0), Y(0)), (X(W_t), Y(0))], fill=INK + (255,), width=3)
dash((X(0), Y(EYE_H)), (X(W_t), Y(EYE_H)), BLUE + (210,), 3, 18, 10)      # the observer's eye level carried along the line


def tag(x, y, t, fnt, fill, anchor="mm", pad=3):
    bb = d.textbbox((x, y), t, font=fnt, anchor=anchor)
    d.rectangle([bb[0] - pad, bb[1] - pad, bb[2] + pad, bb[3] + pad], fill=(255, 255, 255, 215))
    d.text((x, y), t, font=fnt, fill=fill, anchor=anchor)


HEAD = dict(angel=650, bishop=1050, virgin=2130, child=143, monk_front=75, man_red=215, monk_back=125, man_far_pavement=435, man_platform=895, man_terrace_black=634, man_terrace_brown=748,
            woman_blue=675, figure_red_hood=632, man_green=747, man_cloak=777, woman_vessel=358)       # px: middle of the top of the head
two = lambda v: f"{v + 1e-9:.2f}"   # noqa: E731
one = lambda v: f"{v + 1e-9:.1f}"   # noqa: E731
for r, cx, a, b, cut in pieces:
    is_obs = r["id"] == "observer"
    h = obs["height"] if is_obs else r["height"]
    eye = EYE_H if is_obs else r["eye"]
    hx = X(cx) if is_obs else X(cx) + (HEAD.get(r["id"], P[r["id"]]["body"]) - P[r["id"]]["body"]) * cut[3]
    weak = not is_obs and (r["group"] in ("behind", "terrace") or (r["group"] == "landing" and r["id"] != "child"))
    d.line([(hx - 0.42 * S, Y(h)), (hx + 0.42 * S, Y(h))], fill=RED + (255,), width=4)
    aside = not is_obs and r["id"] in ("angel", "virgin")       # beside the mark, so that the halo stays visible
    tag(hx + (0.42 * S + 44 if aside else 0), Y(h) - (6 if aside else 24), ("~" if weak or is_obs else "") + two(h), f_num, RED)
    if eye is not None:
        px = X(cx) if is_obs else X(cx) + (dict(angel=700, bishop=905, virgin=2100, child=161, monk_front=92, man_red=185, monk_back=127, man_far_pavement=453, man_platform=903, man_terrace_black=637,
                                                man_terrace_brown=740, woman_blue=683, figure_red_hood=646, man_green=744, woman_vessel=362)[r["id"]] - P[r["id"]]["body"]) * cut[3]
        d.ellipse([px - 6, Y(eye) - 6, px + 6, Y(eye) + 6], fill=BLUE + (255,), outline=(255, 255, 255, 255))
    if "least" in r:                                         # how low the same painted figure could be
        xx = X(b) + 8
        d.line([(xx, Y(r["least"])), (xx, Y(h))], fill=RED + (160,), width=2)
        d.line([(xx - 8, Y(r["least"])), (xx + 8, Y(r["least"]))], fill=RED + (255,), width=3)
        tag(xx, Y(r["least"]) + 17, two(r["least"]), f_small, RED)
    if "standing" in r:
        tag(X(cx), Y(r["standing"]["estimate"]) - 18, "standing: about " + one(r["standing"]["estimate"]), f_small, (90, 90, 90))
    y = Y(-0.62)
    tag(X(cx), y, "Observer" if is_obs else f"{r['no']}", f_big if not is_obs else f_name, INK)
    lines = ["you, the viewer", "eye 4.19", f"top of head ~{two(h)}"] if is_obs else (r["name"].split(" ", 2 if r["name"].startswith("Man in") else 1) if len(r["name"]) > 11 else [r["name"]])
    if not is_obs and r["name"].startswith("Man in"):
        lines = ["Man in", r["name"][7:]]
    for i, t in enumerate(lines):
        d.text((X(cx), y + 40 + 28 * i), t, font=f_name if not is_obs else f_small, fill=INK, anchor="mm")
    if not is_obs:
        yy = y + 40 + 28 * len(lines)
        d.text((X(cx), yy + 4), f"{two(r['times_observer'])} x observer", font=f_small, fill=RED, anchor="mm")
        for i, t in enumerate(sum(([p.strip()] if len(p) < 21 else [p.strip()[:p.strip().rfind(' ', 0, 19)], p.strip()[p.strip().rfind(' ', 0, 19) + 1:]] for p in r["note"].replace(";", ",").split(",") if p.strip()), [])):
            d.text((X(cx), yy + 34 + 24 * i), t, font=font(19), fill=GREY, anchor="mm")
for g, title in GROUPS:                                      # the groups, near to far
    xs = [(a, b) for r, cx, a, b, c in pieces if r["group"] == g]
    a, b = min(q[0] for q in xs), max(q[1] for q in xs)
    yy = MT - 34
    d.line([(X(a), yy + 22), (X(b), yy + 22)], fill=INK + (255,), width=3)
    dist = {"observer": "6 tiles before the first joint", "kneeling": "7 to 8 tiles away", "landing": "11 to 13 tiles", "pavement": "26 tiles", "platform": "37 tiles", "terrace": "39 tiles, 18 up", "behind": "72 to 115 tiles on level ground"}[g]
    words = title if d.textlength(title, font=f_head) < (b - a) * S + 60 else title.replace(" ", "\n", 1)
    for i, t in enumerate(reversed([*words.split("\n"), dist])):
        d.text((X((a + b) / 2), yy - 26 * i), t, font=f_small if i == 0 else f_head, fill=GREY if i == 0 else INK, anchor="mm")
tag(X(pieces[0][3]) + 10, Y(EYE_H) + 20, "eye level 4.19", f_small, BLUE, anchor="lm")
d.text((ML, 18), "Heights of the figures, side by side on one line. Unit: one square tile of the pavement", font=font(46, True), fill=INK)
d.text((ML, 76), "Every figure is cut from the painting and set to the same scale, nearest to farthest. Red: top of the head with its cap, hood or mitre. Blue dot: eye. Grey, dashed: not painted (hidden, or how tall a kneeling figure would stand).",
       font=font(24), fill=GREY)
d.text((ML, 108), "~ : the feet are not seen or the ground is assumed. Behind the gate the figure is drawn as tall as level ground makes it; the lower red mark is the least it can be.", font=font(24), fill=GREY)
page.save(HERE / "height_comparison.jpg", quality=90)
print("sheet", page.size, f"| observer eye {EYE_H}, head {obs['height']:.2f} ({obs['height_range'][0]:.2f}-{obs['height_range'][1]:.2f}); face lengths to the eye {m:.1f}, over the eye {k:.2f}")
for r in rows:
    st = r.get("standing")
    print(f"{r['no']:>2} {r['name']:20s} {r['height']:5.2f} ({r['range'][0]:.2f}-{r['range'][1]:.2f}) eye {r['eye'] or 0:5.2f} face {r['face'] or 0:.3f} x{r['times_observer']:.2f}"
          + (f"  standing {st['estimate']:.2f} ({st['range'][0]:.2f}-{st['range'][1]:.2f})" if st else ""))
