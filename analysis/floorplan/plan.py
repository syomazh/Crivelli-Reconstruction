"""Task II: floor plan (top view) of the scene, in units of one pavement tile.

Reads survey.json: surfaces (floors, receding walls, frontal planes) and features, each feature a
list of points read on the painting together with the surface the point lies on. Every point is
placed in space with the camera found in Task I (analysis/perspective), and the plan is drawn
from those positions.

Writes
  plan_data.json      every surveyed point with its position in space, and a table of distances
  floor_plan.jpg      the plan: whole scene at the left, the near part enlarged at the right
  survey_overlay.jpg  the surveyed points drawn on the painting, with the plan's main outlines
                      projected back onto it (a check that plan and picture agree)

Camera (from the pavement, see ../perspective/README.md): vanishing point V = (791.1, 2291.0),
focal length 2269 px, eye 4.19 tiles above the pavement and 5.953 tiles in front of the first
transverse joint (row 0). World axes: X to the right of the eye's axis, Zr into depth from
row 0, H up from the pavement. All in tiles.

Usage: python plan.py [folder]
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
IMAGE = ROOT / "The_Annunciation,_with_Saint_Emidius_-_Carlo_Crivelli_-_National_Gallery.jpg"
VX, VY, D, EYE_H, Z0 = 791.1, 2291.0, 2269.0, 4.19, 5.953

INK, GREY, LIGHT = (25, 25, 25), (120, 120, 120), (205, 205, 205)
WALL, MASS, FLOOR = (60, 45, 40), (214, 196, 180), (246, 238, 222)
TILE, BLUE, RED, GREEN = (0, 150, 190), (20, 60, 210), (200, 30, 30), (20, 130, 60)
GOLD, ORANGE, VIOLET, UPPER = (200, 150, 0), (225, 120, 0), (105, 60, 205), (150, 110, 170)


# ---------- camera

def on_floor(x, y, H=0.0):
    ze = D * (EYE_H - H) / (y - VY)
    return (x - VX) * ze / D, ze - Z0, H


def on_wall(x, y, X0):
    ze = D * X0 / (x - VX)
    return X0, ze - Z0, EYE_H - (y - VY) * ze / D


def on_frontal(x, y, Zr):
    ze = Zr + Z0
    return (x - VX) * ze / D, Zr, EYE_H - (y - VY) * ze / D


def project(X, Zr, H):
    ze = Zr + Z0
    return VX + D * X / ze, VY - D * (H - EYE_H) / ze


def place(x, y, surface):
    kind, value = surface["kind"], surface["value"]
    if kind == "floor":
        return on_floor(x, y, value)
    if kind == "receding_wall":
        return on_wall(x, y, value)
    if kind == "frontal_plane":
        return on_frontal(x, y, value)
    raise ValueError(kind)


def font(size, bold=False):
    try:
        return ImageFont.truetype("arialbd.ttf" if bold else "arial.ttf", size)
    except OSError:
        return ImageFont.load_default()


def tag(draw, xy, text, fnt, fill=INK, anchor="lm", pad=3, back=(255, 255, 255, 225)):
    """Text with a pale backing. Several lines are allowed; anchor is horizontal (l, m, r) + vertical (a, m, d)."""
    lines = str(text).split("\n")
    step = int(fnt.size * 1.18)
    total = step * len(lines)
    h, v = anchor[0], anchor[1]
    top = xy[1] - (0 if v in "at" else total if v in "dbs" else total / 2)
    boxes = [draw.textbbox((xy[0], top + i * step), t, font=fnt, anchor=h + "a") for i, t in enumerate(lines)]
    if back:
        draw.rectangle([min(b[0] for b in boxes) - pad, min(b[1] for b in boxes) - pad,
                        max(b[2] for b in boxes) + pad, max(b[3] for b in boxes) + pad], fill=back)
    for i, t in enumerate(lines):
        draw.text((xy[0], top + i * step), t, font=fnt, fill=fill, anchor=h + "a")


def dashed(draw, p, q, fill, width, dash=12, gap=8):
    p, q = np.array(p, float), np.array(q, float)
    n = float(np.hypot(*(q - p)))
    if n < 1e-6:
        return
    u = (q - p) / n
    t = 0.0
    while t < n:
        a, b = p + u * t, p + u * min(t + dash, n)
        draw.line([tuple(a), tuple(b)], fill=fill, width=width)
        t += dash + gap


def arrow(draw, p, q, fill, width=3, head=12):
    p, q = np.array(p, float), np.array(q, float)
    draw.line([tuple(p), tuple(q)], fill=fill, width=width)
    u = (q - p) / max(float(np.hypot(*(q - p))), 1e-9)
    n = np.array([-u[1], u[0]])
    draw.polygon([tuple(q), tuple(q - u * head + n * head * 0.45), tuple(q - u * head - n * head * 0.45)], fill=fill)


# ---------- data

def load(folder):
    s = json.loads((folder / "survey.json").read_text(encoding="utf-8"))
    surfaces = s["surfaces"]
    for f in s["features"]:
        f["world"] = []
        for label, x, y, surf, seen in f.get("pts", []):
            X, Zr, H = place(x, y, surfaces[surf])
            f["world"].append({"label": label, "x": x, "y": y, "on": surf, "seen": bool(seen),
                               "X": round(X, 3), "Zr": round(Zr, 3), "H": round(H, 3)})
        for label, X, Zr, H in f.get("given", []):      # positions that follow from reasoning, not from one pixel
            x, y = project(X, Zr, H)
            f["world"].append({"label": label, "x": round(x, 1), "y": round(y, 1), "on": "derived", "seen": False,
                               "X": X, "Zr": Zr, "H": H})
    return s


def pt(feature, label):
    for w in feature["world"]:
        if w["label"] == label:
            return w
    raise KeyError(f"{feature['id']}: {label}")


def centre(feature):
    w = [p for p in feature["world"] if not p["label"].startswith("_")]
    return float(np.mean([p["X"] for p in w])), float(np.mean([p["Zr"] for p in w]))


# ---------- drawing

class Panel:
    """A piece of the plan on its own image, so that everything drawn in it is clipped to it.
    World (X, Zr) in tiles; depth runs up the page."""

    def __init__(self, x_range, z_range, scale, margin=(70, 30, 30, 50)):
        self.x0, self.x1 = x_range
        self.z0, self.z1 = z_range
        self.s = scale
        self.ml, self.mt, self.mr, self.mb = margin
        self.w = int(round((self.x1 - self.x0) * scale)) + self.ml + self.mr
        self.h = int(round((self.z1 - self.z0) * scale)) + self.mt + self.mb
        self.im = Image.new("RGB", (self.w, self.h), (255, 255, 255))
        self.d = ImageDraw.Draw(self.im, "RGBA")

    def P(self, X, Zr):
        return (self.ml + (X - self.x0) * self.s, self.h - self.mb - (Zr - self.z0) * self.s)

    def clip_to_frame(self):
        """White out whatever was drawn outside the frame, then draw the frame."""
        a, b = self.P(self.x0, self.z1), self.P(self.x1, self.z0)
        for box in ([0, 0, self.w, a[1]], [0, b[1] + 1, self.w, self.h], [0, 0, a[0], self.h], [b[0] + 1, 0, self.w, self.h]):
            self.d.rectangle(box, fill=(255, 255, 255, 255))
        self.d.rectangle([a[0], a[1], b[0], b[1]], outline=INK + (255,), width=2)

    def grid(self, fnt, every=5, fill=LIGHT + (140,)):
        for X in range(math.ceil(self.x0), math.floor(self.x1) + 1):
            strong = X % every == 0
            self.d.line([self.P(X, self.z0), self.P(X, self.z1)], fill=(GREY + (130,)) if strong else fill, width=1)
        for Z in range(math.ceil(self.z0), math.floor(self.z1) + 1):
            strong = Z % every == 0
            self.d.line([self.P(self.x0, Z), self.P(self.x1, Z)], fill=(GREY + (130,)) if strong else fill, width=1)

    def axis_numbers(self, fnt, every=5):
        for X in range(math.ceil(self.x0), math.floor(self.x1) + 1):
            if X % every == 0:
                q = self.P(X, self.z0)
                self.d.text((q[0], q[1] + 8), f"{X:+d}" if X else "0", font=fnt, fill=GREY, anchor="ma")
        for Z in range(math.ceil(self.z0), math.floor(self.z1) + 1):
            if Z % every == 0:
                q = self.P(self.x0, Z)
                self.d.text((q[0] - 8, q[1]), str(Z), font=fnt, fill=GREY, anchor="rm")

    def poly(self, pts, fill=None, outline=None, width=2):
        q = [self.P(*p) for p in pts]
        if fill:
            self.d.polygon(q, fill=fill)
        if outline:
            self.d.line(q + [q[0]], fill=outline, width=width, joint="curve")

    def line(self, pts, fill=INK + (255,), width=2, dash=None):
        q = [self.P(*p) for p in pts]
        for a, b in zip(q[:-1], q[1:]):
            if dash:
                dashed(self.d, a, b, fill, width, *dash)
            else:
                self.d.line([a, b], fill=fill, width=width)
        if not dash and width >= 4:                      # round the joints of thick walls
            r = width / 2
            for a in q:
                self.d.ellipse([a[0] - r, a[1] - r, a[0] + r, a[1] + r], fill=fill)

    def dot(self, X, Zr, r=5, fill=INK + (255,), outline=(255, 255, 255, 255)):
        q = self.P(X, Zr)
        self.d.ellipse([q[0] - r, q[1] - r, q[0] + r, q[1] + r], fill=fill, outline=outline)

    def disc(self, X, Zr, radius, fill=None, outline=None, width=2):
        q, r = self.P(X, Zr), radius * self.s
        self.d.ellipse([q[0] - r, q[1] - r, q[0] + r, q[1] + r], fill=fill, outline=outline, width=width)

    def text(self, X, Zr, text, fnt, fill=INK, anchor="mm", dx=0, dy=0, back=(255, 255, 255, 215), pad=2):
        q = self.P(X, Zr)
        tag(self.d, (q[0] + dx, q[1] + dy), text, fnt, fill, anchor=anchor, pad=pad, back=back)

    def leader(self, X, Zr, text, fnt, dx, dy, fill=INK, anchor=None):
        """Label set off from its point by (dx, dy) pixels, joined to it by a thin line."""
        q = self.P(X, Zr)
        e = (q[0] + dx, q[1] + dy)
        self.d.line([q, e], fill=fill + (200,), width=1)
        if anchor is None:
            anchor = ("l" if dx > 0 else "r" if dx < 0 else "m") + ("m" if dx else ("d" if dy < 0 else "a"))
        tag(self.d, (e[0] + (4 if dx > 0 else -4 if dx < 0 else 0), e[1]), text, fnt, fill, anchor=anchor, pad=2)

    def dim(self, a, b, text, fnt, fill=INK, off=(0, 0), anchor="mm", tick=6):
        """Dimension line between two world points, with the length written at its middle."""
        p, q = np.array(self.P(*a)), np.array(self.P(*b))
        u = (q - p) / max(float(np.hypot(*(q - p))), 1e-9)
        n = np.array([-u[1], u[0]])
        self.d.line([tuple(p), tuple(q)], fill=fill + (255,), width=2)
        for e in (p, q):
            self.d.line([tuple(e - n * tick), tuple(e + n * tick)], fill=fill + (255,), width=2)
        tag(self.d, tuple((p + q) / 2 + np.array(off)), text, fnt, fill, anchor=anchor, pad=2)

    def arrow(self, a, b, fill, width=3, head=14):
        arrow(self.d, self.P(*a), self.P(*b), fill + (255,), width, head)

    def figure(self, X, Zr, number, fnt, colour=RED, facing=None, r=0.4, ring=False):
        """A person: numbered disc, with a tick showing which way the figure faces (dX, dZr)."""
        q, rr = self.P(X, Zr), max(r * self.s, 11)
        if facing:
            f = np.array(facing, float)
            f = f / max(float(np.hypot(*f)), 1e-9)
            self.d.line([q, (q[0] + f[0] * rr * 1.8, q[1] - f[1] * rr * 1.8)], fill=colour + (255,), width=3)
        if ring:
            self.d.ellipse([q[0] - rr, q[1] - rr, q[0] + rr, q[1] + rr], fill=(255, 255, 255, 255), outline=colour + (255,), width=3)
            self.d.text(q, str(number), font=fnt, fill=colour, anchor="mm")
        else:
            self.d.ellipse([q[0] - rr, q[1] - rr, q[0] + rr, q[1] + rr], fill=colour + (255,), outline=(255, 255, 255, 255))
            self.d.text(q, str(number), font=fnt, fill=(255, 255, 255), anchor="mm")


# ---------- the survey drawn back on the painting

def overlay(folder, s, scale=0.75):
    """Painting with (1) the tile grid carried over the whole pavement, (2) the outline of every
    wall and block of the plan projected back at the level of its floor, (3) the surveyed points.
    If plan and picture agree, the projected outlines lie on the painted feet of the walls."""
    im = Image.open(IMAGE).convert("RGB")
    W, H = im.size
    im = im.resize((int(W * scale), int(H * scale)), Image.LANCZOS)
    im = Image.blend(im, Image.new("RGB", im.size, (255, 255, 255)), 0.22)
    d = ImageDraw.Draw(im, "RGBA")
    f_small, f_mid = font(15), font(20, True)

    def Q(X, Zr, Hh):
        x, y = project(X, Zr, Hh)
        return x * scale, y * scale

    def seg3(a, b, fill, width=2, dash=None, steps=1):
        if a[1] + Z0 < 0.6 or b[1] + Z0 < 0.6:           # behind or at the eye
            return
        p, q = Q(*a), Q(*b)
        if dash:
            dashed(d, p, q, fill, width, *dash)
        else:
            d.line([p, q], fill=fill, width=width)

    g = s.get("overlay", {})
    x0, x1 = g.get("grid_x", [-3, 2])
    z0, z1 = g.get("grid_z", [0, 22])
    for X in range(x0, x1 + 1):
        seg3((X, z0, 0), (X, z1, 0), (0, 190, 230, 150), 1)
    for Z in range(z0, z1 + 1):
        seg3((x0, Z, 0), (x1, Z, 0), (0, 190, 230, 150), 1)

    for f in s["features"]:
        dr = f.get("draw", {})
        kind = dr.get("type")
        if kind not in ("mass", "wall", "edge", "floor", "upper", "raised") or dr.get("no_overlay"):
            continue
        w = [pt(f, l) for l in dr["order"]] if dr.get("order") else [p for p in f["world"] if not p["label"].startswith("_")]
        level = dr.get("level", None)
        pts = [(p["X"], p["Zr"], p["H"] if level is None else level) for p in w]
        if (kind in ("mass", "floor", "raised") or dr.get("closed")) and len(pts) > 2:
            pts = pts + [pts[0]]
        colour = (255, 235, 0, 235) if kind != "upper" else (200, 120, 255, 235)
        for a, b in zip(pts[:-1], pts[1:]):
            seg3(a, b, colour, 2, dash=(8, 5) if kind == "upper" else None)
        for top in dr.get("verticals", []):               # [label, height]: a vertical edge to check
            p = pt(f, top[0])
            seg3((p["X"], p["Zr"], p["H"]), (p["X"], p["Zr"], top[1]), (255, 235, 0, 235), 2, dash=(4, 4))

    colours = {"floor": (20, 90, 255), "receding_wall": (255, 120, 0), "frontal_plane": (0, 170, 70), "derived": (190, 60, 255)}
    for f in s["features"]:
        for p in f["world"]:
            kind = "derived" if p["on"] == "derived" else s["surfaces"][p["on"]]["kind"]
            c = colours[kind]
            x, y = p["x"] * scale, p["y"] * scale
            if not (0 <= x < im.size[0] and 0 <= y < im.size[1]):
                continue
            if p["seen"]:
                d.ellipse([x - 4, y - 4, x + 4, y + 4], fill=c + (255,), outline=(255, 255, 255, 255))
            else:
                d.ellipse([x - 5, y - 5, x + 5, y + 5], outline=c + (255,), width=2)

    for f in s["features"]:
        n = f.get("draw", {}).get("number")
        if n is None:
            continue
        w = [p for p in f["world"] if p["label"].startswith("_")] or f["world"]      # heads, where they were read
        x = float(np.mean([p["x"] for p in w])) * scale
        y = float(np.min([p["y"] for p in w])) * scale
        tag(d, (x + 9, y - 9), str(n), f_mid, RED, anchor="ld", pad=2)

    pad = 16
    lines = ["Check of the plan against the painting",
             "cyan: pavement tile grid from the camera (1 tile squares), carried over the whole street",
             "yellow: walls and blocks of the plan, projected back at floor level; violet dashes: things above head height",
             "dots: surveyed points. blue = on a floor, orange = on a receding wall, green = on a frontal plane;",
             "hollow = hidden or derived position. red numbers: people and things as in floor_plan.jpg"]
    box_h = 30 + 22 * (len(lines) - 1) + 2 * pad
    out = Image.new("RGB", (im.size[0], im.size[1] + box_h), (255, 255, 255))
    out.paste(im, (0, 0))
    d2 = ImageDraw.Draw(out)
    d2.text((pad, im.size[1] + pad), lines[0], font=font(24, True), fill=INK)
    for i, t in enumerate(lines[1:]):
        d2.text((pad, im.size[1] + pad + 32 + 22 * i), t, font=font(17), fill=INK)
    out.save(folder / "survey_overlay.jpg", quality=88)
    return out.size


# ---------- the plan

STYLE = {                       # draw type -> (fill, outline, line width)
    "floor": (FLOOR + (255,), None, 1),
    "raised": ((238, 222, 205, 255), GREY + (255,), 1),
    "mass": (MASS + (255,), None, 1),
    "wall": (None, WALL + (255,), 7),
    "edge": (None, WALL + (255,), 2),
    "assumed": (None, GREY + (255,), 2),
    "upper": (None, UPPER + (255,), 2),
}
ORDER = ["floor", "raised", "mass", "rungs", "assumed", "edge", "wall", "upper", "stroke", "shadow", "ray", "trees", "object", "person"]
LEFT_EDGE, RIGHT_EDGE = (0 - VX) / D, (2996 - VX) / D        # X / eye-distance at the picture's two edges
PICTURE_PLANE = -0.28                                        # front face of the ledge (Task I)


def xy(feature):
    dr = feature.get("draw", {})
    if dr.get("at_given"):
        return [tuple(p) for p in dr["at_given"]]
    if dr.get("order"):
        return [(pt(feature, l)["X"], pt(feature, l)["Zr"]) for l in dr["order"]]
    return [(p["X"], p["Zr"]) for p in feature["world"] if not p["label"].startswith("_")]


def where(feature):
    """Plan position of a person or thing: the stated one, or the mean of its floor points."""
    at = feature.get("draw", {}).get("at")
    if at:
        return float(at[0]), float(at[1])
    pts = xy(feature)
    return float(np.mean([p[0] for p in pts])), float(np.mean([p[1] for p in pts]))


def along_sight(X, Zr, new_zr):
    """The point at depth new_zr on the same line of sight (same place in the picture)."""
    return X * (new_zr + Z0) / (Zr + Z0), new_zr


def ring_of_cloud(s, head_depth=None):
    """Where the ring of cloud is IF the golden ray is a straight line in space: the line from the
    Virgin's brow through the hole in the wall, produced upward until it meets the ring's line of sight."""
    f = next(f for f in s["features"] if f["id"] == "golden_ray")
    hole = pt(f, "hole in the wall")
    head = pt(f, "end at the Virgin's brow")
    hx, hz, hh = hole["X"], hole["Zr"], hole["H"]
    if head_depth is None:
        ex, ez, eh = head["X"], head["Zr"], head["H"]
    else:
        ex, ez, eh = on_frontal(head["x"], head["y"], head_depth)
    a = (f["draw"]["ring_px"][0] - VX) / D
    b = (VY - f["draw"]["ring_px"][1]) / D
    dx, dz, dh = hx - ex, hz - ez, hh - eh
    t = (a * (hz + Z0) - hx) / (dx - a * dz)
    X, Zr, H = hx + t * dx, hz + t * dz, hh + t * dh
    ze = Zr + Z0
    return {"X": round(X, 2), "Zr": round(Zr, 2), "H": round(H, 2), "H_on_sight_line": round(EYE_H + b * ze, 2),
            "width": round(f["draw"]["ring_size_px"][0] * ze / D, 2), "height": round(f["draw"]["ring_size_px"][1] * ze / D, 2),
            "ray_direction": [round(-dx, 2), round(-dz, 2), round(-dh, 2)],
            "ray_plan_azimuth_deg": round(math.degrees(math.atan2(-dz, -dx)), 1),
            "ray_descent_deg": round(math.degrees(math.atan2(dh, math.hypot(dx, dz))), 1)}


def shadows(s):
    """Plan direction of each surveyed shadow edge, in degrees from +X toward depth."""
    out = {}
    for f in s["features"]:
        if f.get("draw", {}).get("type") == "shadow":
            a, b = f["world"][0], f["world"][-1]
            out[f["id"]] = round(math.degrees(math.atan2(b["Zr"] - a["Zr"], b["X"] - a["X"])), 1)
    return out


def draw_plan(panel, s, fonts, which):
    """Draw every feature whose draw spec lists this panel (`which`: all, near, far or upper)."""
    f_lab, f_num, f_small = fonts
    feats = [f for f in s["features"] if which in f.get("draw", {}).get("panels", [])]
    thin = which != "near" and which != "upper"
    for f in feats:
        dr = f["draw"]
        if dr["type"] in ("floor", "raised", "mass"):
            fill, outline, width = STYLE[dr["type"]]
            if dr.get("fill"):
                fill = tuple(dr["fill"]) + (255,)
            panel.poly(xy(f), fill=fill, outline=outline, width=width)
    for kind in ORDER[3:]:
        for f in feats:
            dr = f["draw"]
            if dr["type"] != kind:
                continue
            pts = xy(f)
            colour = tuple(dr["colour"]) if dr.get("colour") else None
            if kind == "rungs":                              # level lines across a stair or a floor
                for p in pts:
                    panel.line([(dr["x_from"], p[1]), (dr["x_to"], p[1])], fill=(colour or GREY) + (255,),
                               width=dr.get("width", 1), dash=(5, 4) if dr.get("dash") else None)
            elif kind in ("wall", "edge"):
                _, outline, width = STYLE[kind]
                panel.line(pts, fill=outline, width=max(2, width - 3) if thin else width)
                if dr.get("alt_zr"):                           # the same wall at its other possible depth
                    alt = [along_sight(p[0], p[1], dr["alt_zr"]) for p in pts]
                    panel.line(alt, fill=outline, width=2, dash=(7, 5))
            elif kind == "assumed":
                panel.line(pts, fill=STYLE[kind][1], width=2, dash=(8, 6))
            elif kind == "upper":
                closed = pts + [pts[0]] if dr.get("closed") else pts
                panel.line(closed, fill=STYLE[kind][1], width=2, dash=(10, 6))
            elif kind == "stroke":
                panel.line(pts, fill=(colour or INK) + (255,), width=dr.get("width", 2))
            elif kind == "shadow":
                panel.line([pts[0], pts[-1]], fill=(70, 70, 70, 255), width=2, dash=(6, 4))
                panel.arrow(pts[0], pts[-1], (70, 70, 70), width=1, head=10)
            elif kind == "ray":
                ring = s["ring"]
                hole, head = pts[0], pts[-1]
                if which == "near":
                    panel.line([(ring["X"], ring["Zr"]), hole], fill=GOLD + (255,), width=4)
                    panel.arrow(hole, head, GOLD, width=4, head=16)
                    q, rx, ry = panel.P(ring["X"], ring["Zr"]), ring["width"] / 2 * panel.s, ring["width"] / 2 * panel.s * 0.6
                    panel.d.ellipse([q[0] - rx, q[1] - ry, q[0] + rx, q[1] + ry], outline=GOLD + (255,), width=5)
                    panel.d.ellipse([q[0] - rx * 0.45, q[1] - ry * 0.45, q[0] + rx * 0.45, q[1] + ry * 0.45], fill=(255, 215, 60, 255))
                    panel.dot(hole[0], hole[1], r=6, fill=GOLD + (255,))
                else:
                    lo, hi = max(ring["Zr"], panel.z0), panel.z1
                    panel.line([(LEFT_EDGE * 0 + (s["ring_sight"]) * (lo + Z0), lo), (s["ring_sight"] * (hi + Z0), hi)],
                               fill=GOLD + (255,), width=2, dash=(4, 6))
                    panel.disc(ring["X"], ring["Zr"], 0.55, fill=(255, 215, 60, 255), outline=GOLD + (255,), width=2)
            elif kind == "trees":
                for p in pts:
                    panel.disc(p[0], p[1], 2.6, fill=(120, 170, 110, 255), outline=GREEN + (255,), width=1)
            elif kind == "object":
                X, Z = where(f)
                if dr.get("radius"):
                    panel.disc(X, Z, dr["radius"], fill=(colour or GREEN) + (255,), outline=(255, 255, 255, 255))
                else:
                    panel.dot(X, Z, r=6, fill=(colour or GREEN) + (255,))
            elif kind == "person":
                X, Z = where(f)
                if dr.get("alt_zr"):                           # second possible depth, on the same line of sight
                    Xa, Za = along_sight(X, Z, dr["alt_zr"])
                    panel.line([(X, Z), (Xa, Za)], fill=RED + (150,), width=1)
                    panel.figure(Xa, Za, dr["number"], f_num, ring=True, r=0.0)
                panel.figure(X, Z, dr["number"], f_num, colour=tuple(dr.get("colour", RED)),
                             facing=dr.get("facing"), ring=dr.get("ring", False),
                             r=dr.get("r", 0.36) if which == "near" else 0.0)
    for f in feats:                                       # labels last, on top of everything
        dr = f["draw"]
        lab = dr.get("label_" + which, dr.get("label") if len(dr["panels"]) == 1 else None)
        if not lab:
            continue
        pts = xy(f)
        at = lab.get("at") or [float(np.mean([p[0] for p in pts])), float(np.mean([p[1] for p in pts]))]
        colour = tuple(lab.get("colour", INK))
        fnt = f_small if lab.get("small") else f_lab
        if lab.get("leader"):
            panel.leader(at[0], at[1], lab["text"], fnt, lab["leader"][0], lab["leader"][1], fill=colour)
        else:
            panel.text(at[0], at[1], lab["text"], fnt, fill=colour, anchor=lab.get("anchor", "mm"),
                       dx=lab.get("dx", 0), dy=lab.get("dy", 0), back=None if lab.get("bare") else (255, 255, 255, 215))
    for dm in s.get("dimensions", []):
        if which not in dm.get("panels", []):
            continue
        a, b = dm["from"], dm["to"]
        length = math.hypot(b[0] - a[0], b[1] - a[1])
        panel.dim(a, b, dm.get("text", "{:.1f}").format(length), f_small, fill=tuple(dm.get("colour", BLUE)),
                  off=tuple(dm.get("off", (0, 0))), anchor=dm.get("anchor", "mm"))


def tiles(panel, x_range, z_range, fill=TILE + (110,)):
    """Joints of the pavement, one tile apart."""
    for X in range(x_range[0], x_range[1] + 1):
        panel.line([(X, z_range[0]), (X, z_range[1])], fill=fill, width=1)
    for Z in range(z_range[0], z_range[1] + 1):
        panel.line([(x_range[0], Z), (x_range[1], Z)], fill=fill, width=1)


def viewer(panel, fnt, s, full):
    """Eye, its axis, the picture plane and the two edges of the picture."""
    eye = (0.0, -Z0)
    far = panel.z1 + 1
    for k in (LEFT_EDGE, RIGHT_EDGE):
        panel.line([eye, (k * (far + Z0), far)], fill=GREY + (255,), width=1, dash=(3, 5))
    panel.line([eye, (0.0, far)], fill=BLUE + (150,), width=1, dash=(14, 5))
    panel.line([(LEFT_EDGE * (PICTURE_PLANE + Z0), PICTURE_PLANE), (RIGHT_EDGE * (PICTURE_PLANE + Z0), PICTURE_PLANE)],
               fill=BLUE + (255,), width=3)
    q = panel.P(*eye)
    panel.d.polygon([(q[0] - 13, q[1]), (q[0], q[1] - 8), (q[0] + 13, q[1]), (q[0], q[1] + 8)], fill=(255, 255, 255, 255), outline=BLUE + (255,))
    panel.d.ellipse([q[0] - 5, q[1] - 5, q[0] + 5, q[1] + 5], fill=BLUE + (255,))
    if full:
        panel.text(0.25, -Z0 - 0.12, "EYE of the viewer: 4.19 above the pavement,\n5.95 in front of the first joint (row 0),\n5.67 from the picture plane", fnt, fill=BLUE, anchor="la", back=None)
        panel.text(RIGHT_EDGE * (PICTURE_PLANE + Z0) + 0.1, PICTURE_PLANE - 0.3, "picture plane = front of the ledge,\n5.67 from the eye", fnt, fill=BLUE, anchor="la", back=None)
        panel.text(LEFT_EDGE * 3.2 - 0.08, -Z0 + 3.2, "left edge\nof the picture", fnt, fill=GREY, anchor="rm", back=None)
        panel.text(RIGHT_EDGE * 2.6 + 0.12, -Z0 + 2.6, "right edge of the picture", fnt, fill=GREY, anchor="lm", back=None)
        panel.text(0.1, 11.35, "eye's axis\n(joint 2)", fnt, fill=BLUE, anchor="lm", back=None)
    else:
        panel.text(0.4, -Z0, "eye", fnt, fill=BLUE, anchor="lm", back=None)
        panel.text(RIGHT_EDGE * (PICTURE_PLANE + Z0) + 0.2, PICTURE_PLANE - 1.2, "picture plane", fnt, fill=BLUE, anchor="la", back=None)


def sun(panel, fnt, s, at, length, full):
    """Direction of the daylight in plan, from the cast shadows; the spread of the readings as a fan."""
    L = s["light"]
    q = panel.P(*at)
    r = 17
    for k in range(12):
        a = math.radians(30 * k)
        panel.d.line([(q[0] + math.cos(a) * (r + 3), q[1] + math.sin(a) * (r + 3)), (q[0] + math.cos(a) * (r + 12), q[1] + math.sin(a) * (r + 12))], fill=ORANGE + (255,), width=3)
    panel.d.ellipse([q[0] - r, q[1] - r, q[0] + r, q[1] + r], fill=(255, 200, 40, 255), outline=ORANGE + (255,), width=2)
    for az in L["azimuth_range"]:
        a = math.radians(az)
        panel.line([at, (at[0] + math.cos(a) * length, at[1] + math.sin(a) * length)], fill=ORANGE + (255,), width=1, dash=(5, 4))
    a = math.radians(L["azimuth_deg"])
    panel.arrow((at[0] + math.cos(a) * 0.35, at[1] + math.sin(a) * 0.35), (at[0] + math.cos(a) * length, at[1] + math.sin(a) * length), ORANGE, width=5, head=20)
    if full:
        panel.text(at[0] - 0.3, at[1] - 0.45,
                   "DAYLIGHT (sun, far away): from the front left.\nIn plan it travels {}-{} deg off the picture plane,\nfalling at about {}-{} deg to the ground\n(from the cast shadows, dashed grey arrows)".format(
                       L["azimuth_range"][0], L["azimuth_range"][1], L["elevation_range"][0], L["elevation_range"][1]),
                   fnt, fill=(170, 80, 0), anchor="la", back=None)


def people(s):
    rows = []
    for f in s["features"]:
        dr = f.get("draw", {})
        if dr.get("type") == "person" and "number" in dr:
            X, Z = where(f)
            H = min(p["H"] for p in f["world"] if not p["label"].startswith("_"))
            rows.append({"number": dr["number"], "id": f["id"], "name": f["name"], "X": round(X, 2), "Zr": round(Z, 2),
                         "floor_H": round(H, 2), "confidence": f["confidence"], "alt_Zr": dr.get("alt_zr"), "note": f.get("note", "")})
    return sorted(rows, key=lambda r: r["number"])


def distances(s, ppl):
    P = {r["id"]: (r["X"], r["Zr"]) for r in ppl}
    f = {x["id"]: x for x in s["features"]}

    def between(a, b):
        return round(math.hypot(P[a][0] - P[b][0], P[a][1] - P[b][1]), 2)

    gate, back = s["surfaces"]["gate_front"]["value"], s["surfaces"]["gate_back"]["value"]
    step = pt(f["step1"], "riser foot, left end seen")["Zr"]
    corner = pt(f["house_street_wall"], "far corner")["Zr"]
    lw, hw = s["surfaces"]["left_wall"]["value"], s["surfaces"]["house_wall"]["value"]
    pl, pr = s["surfaces"]["passage_L"]["value"], s["surfaces"]["passage_R"]["value"]
    apple, gourd = where(f["apple"]), (0.83, -0.19)
    return [
        ["Eye to the picture plane (front of the ledge)", round(Z0 + PICTURE_PLANE, 2)],
        ["Eye to the first joint of the tiles (row 0)", Z0],
        ["Street width, brick face to house wall", round(hw - lw, 2)],
        ["House wall along the street (row 0 to its far corner)", round(corner, 1)],
        ["Doorway of the room: width / wall thickness", "2.24 / 0.45"],
        ["Room: inner face of the front wall to the back wall", round(s["surfaces"]["back_wall"]["value"] - 0.45, 2)],
        ["Angel to bishop", between("angel", "bishop")],
        ["Angel to the Virgin", between("angel", "virgin")],
        ["Bishop to the Virgin", between("bishop", "virgin")],
        ["Apple to gourd (centres)", round(math.hypot(apple[0] - gourd[0], apple[1] - gourd[1]), 2)],
        ["Angel to the man on the far pavement (8)", between("angel", "man_far_pavement")],
        ["Row 0 to the foot of the far steps", round(step, 1)],
        ["Foot of the far steps to the front of the gate", round(gate - step, 1)],
        ["Gate: clear width of the arch", round(pr - pl, 2)],
        ["Gate: length of the passage", round(back - gate, 1)],
        ["Eye to the front of the gate", round(gate + Z0, 1)],
    ]


def column(d, x, y, title, rows, f_head, f_row, step=27):
    d.text((x, y), title, font=f_head, fill=INK)
    for i, r in enumerate(rows):
        d.text((x, y + 38 + i * step), r, font=f_row, fill=INK)


def legend(d, x, y, f_head, f_row):
    d.text((x, y), "Key", font=f_head, fill=INK)
    items = [
        ("wall", "wall or face read on the painting"),
        ("assumed", "assumed, hidden or outside the picture"),
        ("mass", "building (extent away from the street not seen)"),
        ("floor", "floor that is seen or implied; cyan: tile joints"),
        ("upper", "above head height (upper storeys, terrace, poles)"),
        ("person", "person on the street or room floor; tick = facing"),
        ("ring", "person on a higher floor, or (far panel) second possible depth"),
        ("ray", "golden ray and the ring of cloud it comes from"),
        ("shadow", "cast shadow edge (direction of the daylight)"),
        ("dim", "distance in tiles"),
    ]
    for i, (k, text) in enumerate(items):
        yy = y + 52 + i * 30
        if k == "wall":
            d.line([(x, yy), (x + 46, yy)], fill=WALL, width=7)
        elif k == "assumed":
            dashed(d, (x, yy), (x + 46, yy), GREY, 2, 8, 6)
        elif k == "mass":
            d.rectangle([x, yy - 9, x + 46, yy + 9], fill=MASS)
        elif k == "floor":
            d.rectangle([x, yy - 9, x + 46, yy + 9], fill=FLOOR, outline=TILE)
        elif k == "upper":
            dashed(d, (x, yy), (x + 46, yy), UPPER, 2, 10, 6)
        elif k == "person":
            d.line([(x + 23, yy), (x + 44, yy)], fill=RED, width=3)
            d.ellipse([x + 12, yy - 11, x + 34, yy + 11], fill=RED)
        elif k == "ring":
            d.ellipse([x + 12, yy - 11, x + 34, yy + 11], fill=(255, 255, 255), outline=RED, width=3)
        elif k == "ray":
            arrow(d, (x, yy), (x + 46, yy), GOLD, 4, 14)
        elif k == "shadow":
            dashed(d, (x, yy), (x + 36, yy), (70, 70, 70), 2, 6, 4)
            arrow(d, (x + 30, yy), (x + 46, yy), (70, 70, 70), 1, 10)
        elif k == "dim":
            d.line([(x, yy), (x + 46, yy)], fill=BLUE, width=2)
            d.line([(x, yy - 6), (x, yy + 6)], fill=BLUE, width=2)
            d.line([(x + 46, yy - 6), (x + 46, yy + 6)], fill=BLUE, width=2)
        d.text((x + 60, yy), text, font=f_row, fill=INK, anchor="lm")


def main():
    folder = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent
    s = load(folder)
    ray = next(f for f in s["features"] if f["id"] == "golden_ray")
    s["ring"] = ring_of_cloud(s)
    s["ring_sight"] = (ray["draw"]["ring_px"][0] - VX) / D
    ring_range = [ring_of_cloud(s, z) for z in (0.7, 1.5)]
    ppl = people(s)
    dist = distances(s, ppl)
    out = {"camera": {"V": [VX, VY], "focal_px": D, "eye_height_tiles": EYE_H, "eye_to_row0_tiles": Z0,
                      "picture_plane_Zr": PICTURE_PLANE},
           "people": ppl, "distances": dist,
           "light": {"daylight": s["light"], "shadow_directions_deg": shadows(s),
                     "ring_of_cloud_if_the_ray_is_straight": s["ring"],
                     "ring_for_head_depth_0.7_and_1.5": ring_range,
                     "ring_line_of_sight": "X = {:.4f} * (Zr + {}), H = {} + {:.4f} * (Zr + {})".format(
                         s["ring_sight"], Z0, EYE_H, (VY - ray["draw"]["ring_px"][1]) / D, Z0)},
           "points": {f["id"]: {"name": f["name"], "confidence": f["confidence"], "points": f["world"]} for f in s["features"]}}
    (folder / "plan_data.json").write_text(json.dumps(out, indent=1), encoding="utf-8")

    # near part, enlarged
    fn = (font(22), font(19, True), font(17))
    near = Panel((-5.5, 11.2), (-7.0, 13.0), 104)
    near.grid(fn[2])
    draw_plan(near, {**s, "features": [f for f in s["features"] if f["draw"]["type"] in ("floor", "raised", "mass")]}, fn, "near")
    tiles(near, (-3, 2), (0, 13))
    near.line([(-2.84, 0), (-3, 0)], fill=TILE + (110,), width=1)
    draw_plan(near, {**s, "features": [f for f in s["features"] if f["draw"]["type"] not in ("floor", "raised", "mass")], "dimensions": s["dimensions"]}, fn, "near")
    viewer(near, fn[2], s, True)
    sun(near, fn[2], s, (-4.7, -3.3), 2.6, True)
    r = s["ring"]
    near.leader(r["X"], r["Zr"] + r["width"] * 0.3,
                "RING OF CLOUD with the golden light:\nhere, {:.1f} above the pavement, IF the ray\nis a straight line in space; otherwise\nanywhere farther up the eye's axis".format(r["H"]),
                fn[2], -150, -560, fill=(150, 110, 0), anchor="md")
    hole = pt(ray, "hole in the wall")
    near.leader(hole["X"], hole["Zr"], "hole in the wall,\nH {:.1f}".format(hole["H"]), fn[2], 70, -170, fill=(150, 110, 0), anchor="ld")
    near.clip_to_frame()
    near.axis_numbers(fn[2])

    # whole scene up to the back of the gate
    fa = (font(19), font(14, True), font(15))
    whole = Panel((-11.5, 9.5), (-7.0, 52.0), 35)
    whole.grid(fa[2])
    draw_plan(whole, {**s, "features": [f for f in s["features"] if f["draw"]["type"] in ("floor", "raised", "mass")]}, fa, "all")
    tiles(whole, (-3, 2), (0, 13))
    draw_plan(whole, {**s, "features": [f for f in s["features"] if f["draw"]["type"] not in ("floor", "raised", "mass")], "dimensions": s["dimensions"]}, fa, "all")
    viewer(whole, fa[2], s, False)
    sun(whole, fa[2], s, (-9.0, -4.5), 4.0, False)
    for text, at in (("street", (-0.4, 16.5)), ("cross space\n(pavement goes on\nto both sides)", (5.9, 17.5)),
                     ("3 steps up:\nH 0.59, 1.07, 1.50", (6.9, 25.7)), ("GATE over the street\narch 8.1 wide, crown H 15.6\npassage 14.8 long", (0.0, 44.2)),
                     ("platform H 1.5", (0.0, 30.4)), ("left\npier", (-5.3, 36.5)), ("right pier\n(assumed\nmirror)", (5.9, 43.3)),
                     ("terrace over the gate (H 18 ... 21):\nparapet with carpet, cage, bush;\nmen 10 and 11; tower above the left pier", (0.0, 36.3)),
                     ("ground beyond the gate:\nsee panel D", (0.0, 50.6)), ("ring of cloud: on this line\nof sight, whatever its depth", (4.4, 21.0)), ("people 4 to 7 on the\nlanding of the stair block", (-7.6, 5.6))):
        whole.text(at[0], at[1], text, fa[2], fill=INK if "terrace" not in text else UPPER, anchor="mm")
    whole.clip_to_frame()
    whole.axis_numbers(fa[2])

    # beyond the gate, small scale
    ff = (font(15), font(12, True), font(14))
    far = Panel((-23.0, 15.0), (44.0, 158.0), 7.6, margin=(52, 24, 16, 40))
    far.grid(ff[2], every=10)
    far.poly([(-4.03, 44), (4.07, 44), (4.07, 49.8), (-4.03, 49.8)], fill=(232, 214, 200, 255))
    far.poly([(-6.52, 44), (-4.03, 44), (-4.03, 46.6), (-6.52, 46.6)], fill=(150, 135, 125, 255))
    far.poly([(4.07, 44), (6.52, 44), (6.52, 46.6), (4.07, 46.6)], fill=(190, 180, 172, 255))
    draw_plan(far, s, ff, "far")
    eye = (0.0, -Z0)
    for k in (LEFT_EDGE, RIGHT_EDGE):
        far.line([(k * (44 + Z0), 44), (k * (160 + Z0), 160)], fill=GREY + (255,), width=1, dash=(3, 5))
    for text, at, anchor in (("back of\nthe gate", (-7.2, 46.5), "rm"), ("far wall with merlons and\nbarred window; trees behind:\nZr 149 on level ground", (0.0, 153.5), "mm"),
                             ("the same wall if the figures\nare of normal size: 85 ... 110", (0.0, 101.5), "mm")):
        far.text(at[0], at[1], text, ff[2], anchor=anchor)
    far.clip_to_frame()
    far.axis_numbers(ff[2], every=20)

    # upper storey of the house
    fu = (font(18), font(15, True), font(15))
    up = Panel((0.3, 8.7), (-1.9, 6.6), 84, margin=(50, 24, 16, 40))
    up.grid(fu[2])
    up.poly([(2.0, 0.0), (8.7, 0.0), (8.7, 6.6), (2.0, 6.6)], fill=(246, 240, 232, 255))
    draw_plan(up, s, fu, "upper")
    hole = pt(next(f for f in s["features"] if f["id"] == "up_hole"), "hole")
    up.dot(hole["X"], hole["Zr"], r=7, fill=GOLD + (255,))
    up.leader(hole["X"], hole["Zr"], "hole for the golden ray\n(in the frieze, H {:.1f})".format(hole["H"]), fu[2], -40, -70, fill=(150, 110, 0), anchor="md")
    up.text(1.15, 5.9, "street", fu[2], fill=GREY, back=None)
    up.text(7.5, -1.0, "in front of the house", fu[2], fill=GREY, back=None)
    up.text(5.3, 2.2, "LOGGIA (floor about H 7.25,\nceiling 11.4, three piers,\narches between them)", fu[2])
    up.clip_to_frame()
    up.axis_numbers(fu[2], every=1)

    # page
    pad, top = 44, 170
    col3 = max(up.w, far.w + 380)
    band = 600
    W = whole.w + near.w + col3 + 4 * pad
    Hh = top + max(whole.h, near.h, up.h + far.h + 110) + band
    page = Image.new("RGB", (W, Hh), (255, 255, 255))
    d = ImageDraw.Draw(page)
    d.text((pad, 26), "Floor plan of the scene, top view. Unit: one square tile of the pavement", font=font(46, True), fill=INK)
    d.text((pad, 88), "Positions are computed from the painting alone, with the viewpoint found in Task I. X: to the right of the eye's axis.  Zr: into depth from the first cross joint of the tiles.  H: height above the pavement.",
           font=font(22), fill=INK)
    f_title = font(26, True)
    x1, x2, x3 = pad, whole.w + 2 * pad, whole.w + near.w + 3 * pad
    d.text((x1, top - 36), "A. Whole scene up to the gate", font=f_title, fill=INK)
    d.text((x2, top - 36), "B. Near part, enlarged (people 1 to 7)", font=f_title, fill=INK)
    d.text((x3, top - 36), "C. Upper storey of the house (above the room)", font=f_title, fill=INK)
    page.paste(whole.im, (x1, top))
    page.paste(near.im, (x2, top))
    page.paste(up.im, (x3, top))
    yf = top + up.h + 74
    d.text((x3, yf - 36), "D. Beyond the gate (small scale)", font=f_title, fill=INK)
    page.paste(far.im, (x3, yf))
    note = ["Depths here are weak: one pixel is", "1 to 4 tiles, and the ground is not", "seen, so it is ASSUMED level with",
            "the platform (H 1.5).", "", "Red disc: position on level ground.", "Red ring: position if the figure is of",
            "normal height (about 4.4 tiles),", "on the same line of sight.", "The two disagree by 20 to 40 %:", "figures and floor do not match."]
    for i, t in enumerate(note):
        d.text((x3 + far.w + 16, yf + 14 + i * 27), t, font=font(20), fill=INK)
    sh, r, hole = shadows(s), s["ring"], pt(ray, "hole in the wall")
    light = ["LIGHT", "",
             "Daylight. Shadow edges on the sill,", "under the apple and beside the kneeling",
             "figures run {:.0f}, {:.0f} and {:.0f} degrees off".format(sh["shadow_sill"], sh["shadow_apple"], sh["shadow_figures"]),
             "the picture plane, to the right and into", "depth; the light falls at about {}-{}".format(*s["light"]["elevation_range"]),
             "degrees. The sun is behind the viewer's", "left shoulder.", "",
             "Golden ray. One straight line in the", "picture: ring of cloud, hole in the wall",
             "(X {:.1f}, Zr {:.1f}, H {:.1f}), dove, the".format(hole["X"], hole["Zr"], hole["H"]), "Virgin's brow. If it is straight in space",
             "it comes down at {:.0f} degrees and the ring".format(r["ray_descent_deg"]),
             "is at X {:.1f}, Zr {:.1f}, H {:.1f}: a ring only".format(r["X"], r["Zr"], r["H"]),
             "{:.1f} tiles wide, over the kneeling".format(r["width"]), "figures. Whatever its depth, in plan",
             "the ring is on the eye's axis (X 0).", "A ring far off in the sky would need", "a ray that bends at the wall."]
    for i, t in enumerate(light):
        d.text((x3 + far.w + 16, yf + 350 + i * 27), t, font=font(20, i == 0), fill=INK)

    yb = top + max(whole.h, near.h, up.h + far.h + 110) + 26
    f_head, f_row = font(26, True), font(20)
    rows = ["{:>2}  {}  (X {:+.1f}, Zr {:.1f}{})".format(r["number"], r["name"], r["X"], r["Zr"],
                                                         ", floor H {:.1f}".format(r["floor_H"]) if r["floor_H"] > 0.2 else "") for r in ppl]
    column(d, pad, yb, "People", rows[:8], f_head, f_row)
    column(d, pad + 900, yb, " ", rows[8:], f_head, f_row)
    column(d, pad + 1800, yb, "Distances in tiles", ["{}: {}".format(a, b) for a, b in dist], f_head, f_row)
    legend(d, pad + 2680, yb, f_head, f_row)
    d.text((pad, yb + 300), "Things marked on the plans", font=f_head, fill=INK)
    things = ["Near: gourd and apple on the ledge, ribbon, town model, reading desk, carpet, bed, shelf, dove on the ray, street window with grille and plant, door or recess in the house wall.",
              "Above: loggia with pole, cage, dove, carpet, bowl with plant, peacock, jug with tree; three poles with doves high on the left building; terrace over the gate with carpet, cage, bush.",
              "Light: the sun's direction from the cast shadows; the golden ray from the ring of cloud through a hole in the wall to the Virgin."]
    for i, t in enumerate(things):
        d.text((pad, yb + 340 + i * 28), t, font=f_row, fill=INK)
    page.save(folder / "floor_plan.jpg", quality=90)
    print("floor_plan.jpg", page.size, "survey_overlay.jpg", overlay(folder, s))
    print("ring of cloud if the ray is straight:", s["ring"])
    print("shadow directions:", shadows(s))


if __name__ == "__main__":
    main()
