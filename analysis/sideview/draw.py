"""Task III: side view (street elevation) of the house with the Virgin's room, in units of one pavement tile.

Reads elevation.json: the measured parts of the street side of the house, each with its place in
the side view (Zr across, H up, in tiles) and the plane X it lies in. Writes

  side_view.jpg           the measured drawing: elevation with dimensions, details, section, proportions
  side_view_painting.jpg  the painting redrawn as a side view (every band in its own plane), with the
                          measured outlines on it, and the projecting parts each in its own plane
  side_view_overlay.jpg   the measured outlines projected back onto the painting (a check)
  side_view_data.json     the dimensions and proportions computed from elevation.json

The line work of masonry and ornament in the drawing is traced from the painting by a filter, after
the painting has been straightened into the side view; nothing of it is drawn by hand. Walls, frames,
bars, mouldings and dimensions are drawn from the measured numbers.

The same script draws the side view of the left building (Task V) from analysis/leftbuilding/elevation.json:
the camera settings (lean, wall plane, which way the street lies, viewing direction) come from the data file.

Usage: python draw.py [folder with elevation.json; default: this folder]
"""
import json
import math
from concurrent.futures import ProcessPoolExecutor
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import elev
from elev import D, EYE_H, LEAN, PAINTED, VX, VY, WALL_X, Z0, font, project

HERE = Path(__file__).resolve().parent
INK, GREY, LIGHT = (25, 25, 25), (120, 120, 120), (200, 200, 200)
BLUE, RED, GOLD, IRON, STONE, VOID = (20, 60, 210), (190, 30, 30), (170, 120, 0), (60, 60, 65), (236, 232, 222), (150, 150, 155)
WOOD, GREEN, VIOLET = (150, 110, 60), (40, 120, 60), (120, 80, 170)


# Settings of the building being drawn; load() fills them from the "camera" entry of its elevation.json.
#   lean    how far its painted verticals lean (0.006 for the house, 0 for the left building)
#   wall_X  the plane of its street wall
#   out     which way "out toward the street" is in X: -1 for the house (street at its left), +1 for the left building
#   mirror  True draws depth from right to left (the house as seen from the street); False from left to right
CAM = {"lean": LEAN, "wall_X": WALL_X, "out": -1.0, "mirror": True}

# ---------- helpers

def tag(d, xy, text, fnt, fill=INK, anchor="lm", pad=2, back=(255, 255, 255, 225)):
    """Text with a pale backing; several lines allowed; anchor = horizontal (l, m, r) + vertical (a, m, d)."""
    lines = str(text).split("\n")
    step = int(fnt.size * 1.18)
    total = step * len(lines)
    h, v = anchor[0], anchor[1]
    top = xy[1] - (0 if v == "a" else total if v == "d" else total / 2)
    boxes = [d.textbbox((xy[0], top + i * step), t, font=fnt, anchor=h + "a") for i, t in enumerate(lines)]
    if back:
        d.rectangle([min(b[0] for b in boxes) - pad, min(b[1] for b in boxes) - pad,
                     max(b[2] for b in boxes) + pad, max(b[3] for b in boxes) + pad], fill=back)
    for i, t in enumerate(lines):
        d.text((xy[0], top + i * step), t, font=fnt, fill=fill, anchor=h + "a")


def dashed(d, p, q, fill, width=1, dash=8, gap=6):
    p, q = np.array(p, float), np.array(q, float)
    n = float(np.hypot(*(q - p)))
    if n < 1e-6:
        return
    u = (q - p) / n
    t = 0.0
    while t < n:
        d.line([tuple(p + u * t), tuple(p + u * min(t + dash, n))], fill=fill, width=width)
        t += dash + gap


def fmt(v, nd=2):
    """A length in tiles, two decimals, rounded half up (0.635 -> 0.64, 0.295 -> 0.30), so that one value prints the same in
    labels, chains and tables (float formatting gave 0.63 for 0.635 but 0.30 for 0.295)."""
    q = Decimal(repr(round(float(v), 6))).quantize(Decimal(1).scaleb(-nd), rounding=ROUND_HALF_UP)
    return f"{q:.{nd}f}"


def profile_fn(profile):
    """profile: [[H, p], ...] going up, p = how far the street face stands out from the wall plane.
    Returns H -> X of the face (piecewise linear, constant beyond the ends)."""
    hs = np.array([q[0] for q in profile], float)
    ps = np.array([q[1] for q in profile], float)
    return lambda H: CAM["wall_X"] + CAM["out"] * np.interp(H, hs, ps)


def texture(z, h, ppt, profile=None, X0=None):
    """The painting straightened into the side view: one plane X0, or every height in the plane of the
    street face there (profile)."""
    if profile is None:
        return elev.rectify(z, h, ppt, CAM["wall_X"] if X0 is None else X0, lean=CAM["lean"])
    return elev.rectify(z, h, ppt, profile_fn(profile), lean=CAM["lean"])


def face_texture(data, z, h, ppt):
    """The straightened painting for the whole side. A building whose street side is one moulded face gives
    its section (profile_street). One made of several faces at different planes gives "surfaces": each a
    polygon in (Zr, H) with its plane X; the first is the background, later ones are laid over it."""
    if "surfaces" not in data:
        return texture(z, h, ppt, data["profile_street"])
    out = None
    for sf in data["surfaces"]:
        img = texture(z, h, ppt, X0=sf["plane_X"])
        if out is None:
            out = img
            continue
        mask = Image.new("L", img.size, 0)
        ImageDraw.Draw(mask).polygon([((a - z[0]) * ppt, (h[1] - b) * ppt) for a, b in sf["poly"]], fill=255)
        out.paste(img, (0, 0), mask)
    return out


def inside(poly, z, h):
    """Is the point (z, h) inside the polygon?"""
    n, odd = len(poly), False
    for i in range(n):
        (a, b), (c, d) = poly[i], poly[(i + 1) % n]
        if (b > h) != (d > h) and z < a + (h - b) * (c - a) / (d - b):
            odd = not odd
    return odd


def face_X(data, z, h):
    """The plane of the street face at a point of the side view."""
    if "surfaces" not in data:
        return float(profile_fn(data["profile_street"])(h))
    X = data["surfaces"][0]["plane_X"]
    for sf in data["surfaces"][1:]:
        if inside(sf["poly"], z, h):
            X = sf["plane_X"]
    return X


def trace(img, radius=4.0, floor=150):
    """Pencil tracing of an image: edges and joints stay as dark lines on white."""
    g = np.asarray(img.convert("L"), float)
    inv = Image.fromarray((255 - g).astype(np.uint8)).filter(ImageFilter.GaussianBlur(radius))
    out = np.clip(g * 255.0 / np.maximum(255.0 - np.asarray(inv, float), 1.0), 0, 255)
    out = np.clip((out - floor) * 255.0 / (255.0 - floor), 0, 255)
    return Image.fromarray(out.astype(np.uint8)).convert("RGB")


def cut_height(zr, X=WALL_X):
    """Height at which the top edge of the picture cuts the plane X at depth zr (above it nothing is painted)."""
    return EYE_H + (VY - PAINTED[1]) * (zr + Z0) / D


def flip(anchor):
    """Mirror the horizontal part of a text anchor."""
    return {"l": "r", "r": "l"}.get(anchor[0], anchor[0]) + anchor[1:]


class Panel:
    """A drawing area in side-view coordinates, s pixels per tile, H up. With mirror set, depth Zr runs from
    right to left: the wall as a person in the street sees it, with the house front at the right, as in the
    painting. Without it Zr runs to the right. Offsets and anchors given in pixels are mirrored too."""

    def __init__(self, z, h, s, margin=(60, 20, 20, 40), mirror=False):
        self.mirror = mirror
        self.z0, self.z1 = z
        self.h0, self.h1 = h
        self.s = s
        self.ml, self.mt, self.mr, self.mb = margin
        self.w = int(round((self.z1 - self.z0) * s)) + self.ml + self.mr
        self.h = int(round((self.h1 - self.h0) * s)) + self.mt + self.mb
        self.im = Image.new("RGB", (self.w, self.h), (255, 255, 255))
        self.d = ImageDraw.Draw(self.im, "RGBA")

    def P(self, z, h):
        return (self.ml + ((self.z1 - z) if self.mirror else (z - self.z0)) * self.s, self.mt + (self.h1 - h) * self.s)

    def paste(self, img):
        """An image that covers exactly the panel's range (given with Zr to the right)."""
        if self.mirror:
            img = img.transpose(Image.FLIP_LEFT_RIGHT)
        self.im.paste(img.resize((int(round((self.z1 - self.z0) * self.s)), int(round((self.h1 - self.h0) * self.s))), Image.LANCZOS),
                      (self.ml, self.mt))
        self.d = ImageDraw.Draw(self.im, "RGBA")

    def frame(self):
        a, b = (self.ml, self.mt), (self.w - self.mr, self.h - self.mb)
        for box in ([0, 0, self.w, a[1] - 1], [0, b[1] + 1, self.w, self.h], [0, 0, a[0] - 1, self.h], [b[0] + 1, 0, self.w, self.h]):
            self.d.rectangle(box, fill=(255, 255, 255, 255))

    def ticks(self, fnt, every=1.0, label_every=1.0, colour=GREY):
        """Scale along the bottom (Zr) and the left (H), in tiles."""
        a, b = self.P(self.z0, self.h0), self.P(self.z1, self.h1)
        n = int(math.ceil(self.z0 / every - 1e-9))
        while n * every <= self.z1 + 1e-9:
            v = n * every
            q = self.P(v, self.h0)
            lab = abs(v / label_every - round(v / label_every)) < 1e-9
            self.d.line([q, (q[0], q[1] + (7 if lab else 4))], fill=colour, width=1)
            if lab:
                self.d.text((q[0], q[1] + 9), f"{v:g}", font=fnt, fill=colour, anchor="ma")
            n += 1
        n = int(math.ceil(self.h0 / every - 1e-9))
        while n * every <= self.h1 + 1e-9:
            v = n * every
            q = (self.ml, self.P(self.z0, v)[1])
            lab = abs(v / label_every - round(v / label_every)) < 1e-9
            self.d.line([q, (q[0] - (7 if lab else 4), q[1])], fill=colour, width=1)
            if lab:
                self.d.text((q[0] - 9, q[1]), f"{v:g}", font=fnt, fill=colour, anchor="rm")
            n += 1
        self.d.rectangle([self.ml, b[1], self.w - self.mr, a[1]], outline=colour, width=1)

    def line(self, pts, fill=INK, width=2, dash=None):
        q = [self.P(*p) for p in pts]
        for a, b in zip(q[:-1], q[1:]):
            if dash:
                dashed(self.d, a, b, fill + (255,), width, *dash)
            else:
                self.d.line([a, b], fill=fill + (255,), width=width)

    def rect(self, a, b, fill=None, outline=INK, width=2, dash=None):
        z0, z1 = sorted((a[0], b[0]))
        h0, h1 = sorted((a[1], b[1]))
        p, q = self.P(z0, h1), self.P(z1, h0)
        if fill:
            self.d.rectangle([min(p[0], q[0]), p[1], max(p[0], q[0]), q[1]], fill=fill if len(fill) == 4 else fill + (255,))
        if outline:
            self.line([(z0, h0), (z1, h0), (z1, h1), (z0, h1), (z0, h0)], outline, width, dash)

    def poly(self, pts, fill=None, outline=INK, width=2, dash=None):
        if fill:
            self.d.polygon([self.P(*p) for p in pts], fill=fill if len(fill) == 4 else fill + (255,))
        if outline:
            self.line(list(pts) + [pts[0]], outline, width, dash)

    def hatch(self, pts, colour=(120, 120, 120, 110), step=9):
        """Diagonal hatching inside a polygon (for what the picture does not show)."""
        mask = Image.new("L", self.im.size, 0)
        ImageDraw.Draw(mask).polygon([self.P(*p) for p in pts], fill=255)
        layer = Image.new("RGBA", self.im.size, (0, 0, 0, 0))
        ld = ImageDraw.Draw(layer)
        for k in range(-self.h, self.w, step):
            ld.line([(k, self.h), (k + self.h, 0)], fill=colour, width=1)
        self.im.paste(layer, (0, 0), Image.composite(layer.split()[3], Image.new("L", self.im.size, 0), mask))
        self.d = ImageDraw.Draw(self.im, "RGBA")

    def text(self, z, h, text, fnt, fill=INK, anchor="mm", dx=0, dy=0, back=(255, 255, 255, 225)):
        q = self.P(z, h)
        if self.mirror:
            dx, anchor = -dx, flip(anchor)
        tag(self.d, (q[0] + dx, q[1] + dy), text, fnt, fill, anchor=anchor, back=back)

    def leader(self, z, h, text, fnt, dx, dy, fill=INK, anchor=None):
        q = self.P(z, h)
        if self.mirror:
            dx, anchor = -dx, (flip(anchor) if anchor else None)
        e = (q[0] + dx, q[1] + dy)
        self.d.line([q, e], fill=fill + (220,), width=1)
        self.d.ellipse([q[0] - 2, q[1] - 2, q[0] + 2, q[1] + 2], fill=fill + (255,))
        if anchor is None:
            anchor = ("l" if dx > 0 else "r" if dx < 0 else "m") + ("m" if dx else ("d" if dy < 0 else "a"))
        tag(self.d, (e[0] + (4 if dx > 0 else -4 if dx < 0 else 0), e[1]), text, fnt, fill, anchor=anchor)

    def dim_h(self, z0, z1, h, text, fnt, colour=BLUE, off=0, tick=5, above=True):
        """Horizontal dimension between depths z0 and z1, drawn at height h (shifted off pixels down)."""
        p, q = self.P(z0, h), self.P(z1, h)
        y = p[1] + off
        self.d.line([(p[0], y), (q[0], y)], fill=colour + (255,), width=1)
        for x in (p[0], q[0]):
            self.d.line([(x, y - tick), (x, y + tick)], fill=colour + (255,), width=1)
        tag(self.d, ((p[0] + q[0]) / 2, y - 2 if above else y + 2), text, fnt, colour, anchor="md" if above else "ma", pad=1)

    def dim_v(self, z, h0, h1, text, fnt, colour=BLUE, off=0, tick=5, left=False):
        """Vertical dimension between heights h0 and h1, drawn at depth z (shifted off pixels toward greater depth)."""
        p, q = self.P(z, h0), self.P(z, h1)
        if self.mirror:
            off, left = -off, not left
        x = p[0] + off
        self.d.line([(x, p[1]), (x, q[1])], fill=colour + (255,), width=1)
        for y in (p[1], q[1]):
            self.d.line([(x - tick, y), (x + tick, y)], fill=colour + (255,), width=1)
        tag(self.d, (x - 4 if left else x + 4, (p[1] + q[1]) / 2), text, fnt, colour, anchor="rm" if left else "lm", pad=1)

    def witness(self, a, b, colour=BLUE):
        """Thin line from a part to its dimension line."""
        dashed(self.d, self.P(*a), self.P(*b), colour + (130,), 1, 3, 4)


# ---------- the measured parts

STYLE = {            # kind -> (outline colour, line width, fill)
    "wall": (INK, 3, None), "band": (INK, 1, None), "moulding": (INK, 1, None),
    "frame": (INK, 2, STONE), "opening": (INK, 2, VOID), "sill": (INK, 2, STONE),
    "bar": (IRON, 3, None), "bracket": (IRON, 3, None), "pole": (WOOD, 2, (214, 190, 140)),
    "relief": (GOLD, 2, (236, 214, 150)), "pier": (INK, 2, STONE),
    "object": (GREEN, 1, None), "hidden": (GREY, 1, None), "ground": (INK, 3, None), "outline": (INK, 3, None),
    "step": (INK, 2, (250, 248, 242)), "person": ((150, 70, 60), 1, None), "roof": (WOOD, 2, (205, 170, 120)),
}


def load(folder=HERE):
    data = json.loads((Path(folder) / "elevation.json").read_text(encoding="utf-8"))
    cam = data.get("camera", {})
    CAM.update(lean=cam.get("lean", LEAN), wall_X=cam.get("wall_X", WALL_X), out=cam.get("out", -1.0), mirror=data.get("mirror", True))
    return data


def draw_part(panel, e, weight=1.0):
    colour, width, tint = STYLE[e["kind"]]
    width = max(1, int(round(e.get("width", width) * weight)))
    dash = (6, 5) if e.get("seen") == "none" or e.get("dash") else None      # "dash": seen, but drawn dashed (e.g. painted, not symmetric)
    tint = tuple(e["fill"]) if e.get("fill") else tint
    if e.get("nofill"):
        tint = None
    pts = [tuple(p) for p in e["zh"]]
    if e["shape"] == "rect":
        panel.rect(pts[0], pts[1], fill=tint, outline=colour, width=width, dash=dash)
    elif e["shape"] == "polygon":
        if e.get("open"):                      # a shape whose last side is not seen: filled, outline left open there
            panel.poly(pts, fill=tint, outline=None)
            panel.line(pts, colour, width, dash)
        else:
            panel.poly(pts, fill=tint, outline=colour, width=width, dash=dash)
    elif e["shape"] == "line":
        panel.line(pts, colour, width, dash)
    else:
        r = max(2, int(0.027 * panel.s))
        for p in pts:
            q = panel.P(*p)
            panel.d.ellipse([q[0] - r, q[1] - r, q[0] + r, q[1] + r], outline=colour + (255,), width=max(1, r // 2))


def draw_parts(panel, data, layer, weight=1.0):
    """All parts of one layer, in the order of the file (back to front)."""
    for e in data["elements"]:
        if layer in e["layers"]:
            draw_part(panel, e, weight)


def masonry(panel, data, poly, which, colour=(165, 165, 165), quoins=None):
    """Joints continued by rule inside a polygon where the painting does not show the wall: the measured bed
    joints, and upright joints after one measured course, the alternate courses half a block on. quoins: a part
    (polygon) of quoins inside which only the quoins' own joints are drawn (the heights of its corners)."""
    m = data["masonry"][which]
    zs, hs = [p[0] for p in poly], [p[1] for p in poly]
    z0, z1, h0, h1 = min(zs), max(zs), min(hs), max(hs)
    layer = Image.new("RGB", panel.im.size, (255, 255, 255))
    ld = ImageDraw.Draw(layer)
    beds = [h for h in m["joints_H"] if h <= m["top"] + 1e-6]
    per = m["perpends"]
    mids = [(a + b) / 2 for a, b in zip(per[:-1], per[1:])]
    for i, h in enumerate(beds):
        if h0 - 0.4 <= h <= h1 + 0.4:
            ld.line([panel.P(z0, h), panel.P(z1, h)], fill=colour, width=1)
        top = beds[i + 1] if i + 1 < len(beds) else m["top"]
        for z in (per if i % 2 == 0 else mids):
            if z0 <= z <= z1:
                ld.line([panel.P(z, h), panel.P(z, top)], fill=colour, width=1)
    mask = Image.new("L", panel.im.size, 0)
    ImageDraw.Draw(mask).polygon([panel.P(*p) for p in poly], fill=255)
    panel.im.paste(layer, (0, 0), mask)
    if quoins:
        qp = [tuple(p) for p in quoins["zh"]]
        ql = Image.new("RGB", panel.im.size, (255, 255, 255))
        qd = ImageDraw.Draw(ql)
        for h in sorted({p[1] for p in qp}):
            if h0 <= h <= h1:
                qd.line([panel.P(z0, h), panel.P(z1, h)], fill=colour, width=1)
        qm = Image.new("L", panel.im.size, 0)
        ImageDraw.Draw(qm).polygon([panel.P(*p) for p in qp], fill=255)
        panel.im.paste(ql, (0, 0), Image.composite(qm, Image.new("L", panel.im.size, 0), mask))
    panel.d = ImageDraw.Draw(panel.im, "RGBA")


def seen_limit(panel, data, fnt, label=True):
    """Hatch what the picture does not show of the street side."""
    for r in data["not_seen"]:
        panel.hatch([tuple(p) for p in r["zh"]], step=r.get("step", 9))
    if label:
        for r in data["not_seen"]:
            if r.get("label"):
                panel.text(r["label_at"][0], r["label_at"][1], r["label"], fnt, fill=(90, 90, 90), anchor="mm")


def dimensions(panel, dims, fnt):
    """Dimension lines: single ones and chains, across (depths) or up (heights). The lengths are computed here."""
    for dm in dims:
        colour = tuple(dm.get("colour", BLUE))
        off = dm.get("off", 0)
        if dm["t"] in ("h", "hchain"):
            zs = dm["z"]
            for z, h in dm.get("witness", []):
                q = panel.P(z, dm["at_h"])
                dashed(panel.d, panel.P(z, h), (q[0], q[1] + off), colour + (120,), 1, 3, 4)
            for a, b in zip(zs[:-1], zs[1:]):
                panel.dim_h(a, b, dm["at_h"], dm.get("text", fmt(abs(b - a))), fnt, colour, off, above=dm.get("above", True))
        else:
            hs = dm["h"]
            for a, b in zip(hs[:-1], hs[1:]):
                panel.dim_v(dm["at_z"], a, b, dm.get("text", fmt(abs(b - a))), fnt, colour, off, left=dm.get("left", False))


def blank_outside(panel, outline):
    """White out everything outside a closed outline (the house in the side view)."""
    mask = Image.new("L", panel.im.size, 0)
    ImageDraw.Draw(mask).polygon([panel.P(*p) for p in outline], fill=255)
    white = Image.new("RGB", panel.im.size, (255, 255, 255))
    panel.im.paste(white, (0, 0), Image.eval(mask, lambda v: 255 - v))
    panel.d = ImageDraw.Draw(panel.im, "RGBA")


def elevation(data, z, h, s, fonts, layer="main", margin=(70, 30, 30, 50), weight=1.0, traced=True, labels=True):
    """One drawing of the side view: line work traced from the painting in the true planes, the false places
    of it replaced, what is not seen hatched, the measured parts on top, then dimensions and labels."""
    f_dim, f_lab = fonts
    panel = Panel(z, h, s, margin, mirror=CAM["mirror"])
    if traced and data.get("traced", True):     # "traced": false in the data gives a plain structural drawing
        panel.paste(trace(face_texture(data, z, h, min(s, 220)), radius=max(2.0, min(s, 220) / 45)))
        parts = {e["id"]: e for e in data["elements"]}
        for r in data["false_regions"]:                      # where the straightened painting shows a displaced part
            panel.poly([tuple(p) for p in r["poly"]], fill=(255, 255, 255), outline=None)
            if r.get("fill"):
                masonry(panel, data, r["poly"], r["fill"], quoins=parts.get(r.get("quoins")))
        blank_outside(panel, data["silhouette"])             # after the false regions, so that their rule stops at the outline
    if data.get("hatch_over_parts"):            # the hatch drawn over the parts, so that a filled part shows where it is not seen
        draw_parts(panel, data, layer, weight)
        seen_limit(panel, data, f_lab, label=labels and layer == "main")
    else:
        seen_limit(panel, data, f_lab, label=labels and layer == "main")
        draw_parts(panel, data, layer, weight)
    panel.frame()
    dimensions(panel, data["dimensions"].get(layer, []), f_dim)
    if labels:
        for lb in data["labels"].get(layer, []):
            colour = tuple(lb.get("colour", INK))
            if lb.get("leader"):
                panel.leader(lb["at"][0], lb["at"][1], lb["text"], f_lab, lb["leader"][0], lb["leader"][1], fill=colour, anchor=lb.get("anchor"))
            else:
                panel.text(lb["at"][0], lb["at"][1], lb["text"], f_lab, fill=colour, anchor=lb.get("anchor", "mm"), back=None if lb.get("bare") else (255, 255, 255, 225))
    return panel


def section(data, sc, fonts):
    """A street face in section, looking into depth as the painting does (the street is at the left of the
    house and at the right of the left building): how far each member stands out."""
    f_dim, f_lab = fonts
    h, s = sc["h"], sc["s"]
    sec = [q for q in sc.get("profile", data.get("section", []))]
    o = CAM["out"]
    pmax = max(p for p, H in sec if h[0] <= H <= h[1]) + 0.25
    panel = Panel((-pmax, 0.6) if o < 0 else (-0.6, pmax), tuple(h), s, margin=(46, 12, 16 if o < 0 else 50, 34))
    pts = [(o * p, H) for p, H in sec]
    back = sc.get("back", 0.45)                 # a part whose back face is known (a parapet) is closed there
    panel.poly(pts + [(-o * back, sec[-1][1]), (-o * back, sec[0][1])], fill=(226, 221, 211), outline=None)
    for r in sc.get("unknown", []):             # drawn, but not seen by the picture
        panel.poly([(o * p, H) for p, H in r], fill=(255, 255, 255), outline=None)
        panel.hatch([(o * p, H) for p, H in r], step=6)
    panel.line(pts, INK, 2)
    if "back" in sc:
        panel.line([pts[-1], (-o * back, sec[-1][1]), (-o * back, sec[0][1])], INK, 2)
    panel.line([(0, h[0]), (0, h[1])], GREY, 1, dash=(4, 4))
    panel.frame()
    panel.ticks(font(12), every=sc.get("tick", 0.5), label_every=sc.get("tick", 0.5))
    panel.d.text((panel.P(0, h[0])[0] + (4 if o < 0 else -4), panel.P(0, h[0])[1] - 16), sc.get("zero", "wall plane"), font=font(12), fill=GREY, anchor="la" if o < 0 else "ra")
    for H, p in sc.get("marks", []):
        q = panel.P(o * p, H)
        panel.d.ellipse([q[0] - 3, q[1] - 3, q[0] + 3, q[1] + 3], fill=BLUE + (255,))
        tag(panel.d, (q[0] - 6 if o < 0 else q[0] + 6, q[1]), fmt(p), f_dim, BLUE, anchor="rm" if o < 0 else "lm", pad=1)
    return panel


def key_drawing(data, fonts, s=34):
    """Small drawing of the whole side with what lies behind the wall, from the floor plan of Task II."""
    f_dim, f_lab = fonts
    panel = Panel((-2.0, 13.0), (-1.0, 17.6), s, margin=(40, 10, 10, 30), mirror=CAM["mirror"])
    panel.poly([tuple(p) for p in data["silhouette"]], fill=(244, 242, 236), outline=None)
    draw_parts(panel, data, "small", weight=0.6)
    it = data["interior"]
    red = (190, 30, 30)
    back, alt = it["room_back_wall"]
    panel.line([(it["front_wall_thickness"], it["room_floor"]), (back, it["room_floor"]), (back, it["room_ceiling"][0]), (0, it["room_ceiling"][0])], red, 2, dash=(6, 4))
    panel.line([(alt, it["room_floor"]), (alt, it["room_ceiling"][0])], red, 1, dash=(3, 4))
    panel.line([(0, it["loggia_floor"] + 0.1), (it["loggia_back_wall"], it["loggia_floor"] + 0.1), (it["loggia_back_wall"], it["loggia_ceiling"]), (0, it["loggia_ceiling"])], red, 2, dash=(6, 4))
    panel.frame()
    panel.ticks(font(11), every=1.0, label_every=5.0)
    panel.text(3.6, 3.3, "the Virgin's room", f_lab, fill=red, anchor="mm", back=(255, 255, 255, 200))
    panel.text(1.8, 9.0, "loggia", f_lab, fill=red, anchor="mm", back=(255, 255, 255, 200))
    return panel


# ---------- the painting as a side view, and the check on the painting

def painting_view(data, z, h, s, fonts, outlines=True, X=None, grid=1.0, margin=(60, 20, 20, 40), only=None, tol=0.03):
    """The painting straightened into the side view, in colour. X = None takes every height in the plane of
    the street face (the section); a number takes the single plane X = that number (parts within tol of it are outlined)."""
    f_dim, f_lab = fonts
    panel = Panel(z, h, s, margin, mirror=CAM["mirror"])
    panel.paste(face_texture(data, z, h, min(s, 220)) if X is None else texture(z, h, min(s, 220), X0=X))
    for r in data.get("painting_masks", []) if X is None else []:      # where the painting shows something else than this face
        panel.poly([tuple(p) for p in r["poly"]], fill=(235, 235, 235, 215), outline=None)
        if r.get("label"):
            panel.text(r["label_at"][0], r["label_at"][1], r["label"], f_lab, fill=(90, 90, 90), anchor="mm")
    if grid:
        n = math.ceil(z[0] / grid)
        while n * grid <= z[1]:
            panel.line([(n * grid, h[0]), (n * grid, h[1])], (255, 255, 0), 1)
            n += 1
        n = math.ceil(h[0] / grid)
        while n * grid <= h[1]:
            panel.line([(z[0], n * grid), (z[1], n * grid)], (255, 255, 0), 1)
            n += 1
    if outlines:
        for e in data["elements"]:
            if e.get("no_overlay") or e["kind"] in ("hidden", "ground", "outline", "object", "person"):
                continue
            if X is not None and abs(e["plane_X"] - X) > tol + 1e-6:
                continue
            zm, hm = float(np.mean([p[0] for p in e["zh"]])), float(np.mean([p[1] for p in e["zh"]]))
            # the face just below and above too: a level line on an arris lies where the section steps (verification, code-data F06)
            if X is None and min(abs(e["plane_X"] - face_X(data, zm, hm + dh)) for dh in (-0.005, 0.0, 0.005)) > 0.06 + 1e-6:
                continue                       # a part that stands off the face is shown in its own plane, not here
            colour = RED if e["kind"] not in ("bar", "bracket", "pole") else (0, 200, 255)
            pts = [tuple(p) for p in e["zh"]]
            if e["shape"] == "rect":
                panel.rect(pts[0], pts[1], fill=None, outline=colour, width=1)
            elif e["shape"] == "polygon" and e.get("open"):
                panel.line(pts, colour, 1)
            elif e["shape"] == "polygon":
                panel.poly(pts, fill=None, outline=colour, width=1)
            elif e["shape"] == "line":
                panel.line(pts, colour, 1)
    panel.frame()
    panel.ticks(f_dim, every=grid or 1.0, label_every=grid or 1.0)
    return panel


def overlay(data, crop, scale, fnt, title=None):
    """The measured parts projected back onto the painting with the camera of elev.py. crop = x0, y0, x1, y1."""
    x0, y0, x1, y1 = crop
    im = Image.fromarray(elev.painting()[y0:y1, x0:x1].astype(np.uint8)).resize(
        (int((x1 - x0) * scale), int((y1 - y0) * scale)), Image.LANCZOS)
    d = ImageDraw.Draw(im, "RGBA")

    def px(z, h, X):
        x, y = project(X, z, h, CAM["lean"])
        return ((x - x0) * scale, (y - y0) * scale)

    for e in data["elements"]:
        if e.get("no_overlay") or e["kind"] in ("hidden", "ground", "outline"):
            continue
        X = e["plane_X"]
        colour = {"bar": (0, 220, 255), "bracket": (0, 220, 255), "pole": (0, 220, 255), "relief": (255, 60, 255), "object": (255, 150, 0),
                  "person": (255, 150, 0), "roof": (200, 130, 40), "opening": (255, 255, 0), "moulding": (0, 255, 120), "band": (0, 255, 120), "step": (0, 255, 120)}.get(e["kind"], (255, 40, 40))
        pts = [tuple(p) for p in e["zh"]]
        if e["shape"] == "rect":
            (a, b), (c, dd) = pts
            pts = [(a, b), (c, b), (c, dd), (a, dd), (a, b)]
        elif e["shape"] == "polygon" and not e.get("open"):
            pts = pts + [pts[0]]
        if e["shape"] == "points":
            for p in pts:
                q = px(p[0], p[1], X)
                d.ellipse([q[0] - 3, q[1] - 3, q[0] + 3, q[1] + 3], outline=colour + (255,))
            continue
        q = [px(p[0], p[1], X) for p in pts]
        if e.get("seen") == "none":
            for a, b in zip(q[:-1], q[1:]):
                dashed(d, a, b, colour + (230,), 2, 6, 5)
        else:
            d.line(q, fill=colour + (235,), width=2)
    for p in data.get("overlay_people", []):    # a frontal box at the depth given to a figure: feet, head and breadth
        (xa, ya), (xb, yb) = (project(p["X"][k], p["Zr"], p["H"][k], CAM["lean"]) for k in (0, 1))
        q = [((x - x0) * scale, (y - y0) * scale) for x, y in ((xa, ya), (xb, ya), (xb, yb), (xa, yb), (xa, ya))]
        for a, b in zip(q[:-1], q[1:]):
            dashed(d, a, b, (255, 150, 0, 255), 2, 6, 5)
    if title:
        tag(d, (8, 8), title, fnt, anchor="la")
    return im


def side_by_side(images, gap=16, background=(255, 255, 255), align="top"):
    w = sum(i.size[0] for i in images) + gap * (len(images) - 1)
    h = max(i.size[1] for i in images)
    out = Image.new("RGB", (w, h), background)
    x = 0
    for i in images:
        out.paste(i, (x, 0 if align == "top" else h - i.size[1]))
        x += i.size[0] + gap
    return out


def stacked(images, gap=16, background=(255, 255, 255)):
    w = max(i.size[0] for i in images)
    h = sum(i.size[1] for i in images) + gap * (len(images) - 1)
    out = Image.new("RGB", (w, h), background)
    y = 0
    for i in images:
        out.paste(i, (0, y))
        y += i.size[1] + gap
    return out


def titled(img, title, fnt, sub=None, sub_font=None, pad=10):
    """A picture with a heading above it."""
    lines = [(title, fnt)] + ([(t, sub_font or fnt) for t in sub.split("\n")] if sub else [])
    width = max([img.size[0]] + [int(f.getlength(t)) + 12 for t, f in lines])
    hh = sum(int(f.size * 1.3) for _, f in lines) + pad
    out = Image.new("RGB", (width, img.size[1] + hh), (255, 255, 255))
    d = ImageDraw.Draw(out)
    y = 4
    for t, f in lines:
        d.text((6, y), t, font=f, fill=INK if f is fnt else GREY)
        y += int(f.size * 1.3)
    out.paste(img, (0, hh))
    return out


def table(rows, fnt, bold, widths, title=None, pad=5):
    """A plain table as an image. rows: lists of strings; the first row is the heading."""
    step = int(fnt.size * 1.45)
    w = sum(widths) + 2
    h = step * len(rows) + (int(bold.size * 1.8) if title else 0) + 4
    out = Image.new("RGB", (w, h), (255, 255, 255))
    d = ImageDraw.Draw(out)
    y = 2
    if title:
        d.text((4, y), title, font=bold, fill=INK)
        y += int(bold.size * 1.8)
    for i, r in enumerate(rows):
        x = 0
        if i == 0:
            d.rectangle([0, y, w, y + step], fill=(232, 232, 232))
        for c, wd in zip(r, widths):
            d.text((x + pad, y + step / 2), str(c), font=bold if i == 0 else fnt, fill=INK, anchor="lm")
            x += wd
        d.line([(0, y + step), (w, y + step)], fill=LIGHT, width=1)
        y += step
    return out


# ---------- the sheets

def numbers(data):
    """Dimensions and proportions (all in tiles), as given in elevation.json."""
    out = {"unit": "one pavement tile", "camera_as_is": "the same painted points read without taking the lean of the house out",
           "dimensions": [], "proportions": []}
    if not any("camera_as_is" in m for m in data["measures"]):
        del out["camera_as_is"]
    val = {}
    for m in data["measures"]:
        row = {"what": m["what"], "tiles": float(fmt(m["value"])), "range": m["sure"], "group": m["group"]}
        if "camera_as_is" in m:
            row["camera_as_is"] = m["camera_as_is"]
        if "nd" in m:                           # a count: printed without decimals
            row["decimals"] = m["nd"]
        out["dimensions"].append(row)
        val[m["key"]] = m["value"]
    for p in data["proportions"]:
        a, b = val[p["a"]], val[p["b"]]
        out["proportions"].append({"what": p["what"], "a": float(fmt(a)), "b": float(fmt(b)), "ratio": round(a / b, 6), "close_to": p["near"]})
    return out


def sheet_drawing(data, nums):
    f_dim, f_lab, f_small, f_head, f_title = font(15), font(15), font(13), font(19, True), font(30, True)
    fonts = (f_dim, f_lab)
    mv = data.get("main", {"z": [-2.4, 13.4], "h": [-1.5, 17.7], "s": 92, "margin": [60, 16, 130, 44]})
    main = elevation(data, tuple(mv["z"]), tuple(mv["h"]), mv["s"], fonts, margin=tuple(mv.get("margin", (60, 16, 60, 44))))
    main.ticks(f_small)
    left = [titled(main.im, data.get("main_title", "Street side of the house, seen square-on from the street: the house front (Zr 0) is at the right, "
                                                   "depth Zr runs to the left, height H up; blue: lengths in tiles"), f_head)]
    item = {}
    for dt in data["details"]:
        p = elevation(data, tuple(dt["z"]), tuple(dt["h"]), dt["s"], (font(14), font(14)), layer=dt["layer"], margin=(50, 10, 16, 36), weight=1.5)
        p.ticks(f_small, every=dt.get("tick", 0.5), label_every=dt.get("tick_label", 0.5))
        item[dt["layer"]] = titled(p.im, dt["title"], f_head, dt.get("sub"), f_small)
    for i, sc in enumerate(data.get("sections", [])):
        item[f"sec:{i}"] = titled(section(data, sc, (font(14), font(14))).im, sc["title"], f_head, sc.get("sub", "blue: how far out\nfrom the wall"), f_small)
    if "interior" in data:
        item["key"] = titled(key_drawing(data, (font(13), font(13))).im, "G. Behind the wall", f_head,
                             "red, dashed: room and loggia from the\nfloor plan (Task II), not measured here", f_small)
    if "front_crop" in data:
        fc = data["front_crop"]
        x0, y0, x1, y1 = fc["crop"]
        front = Image.fromarray(elev.painting()[y0:y1, x0:x1].astype(np.uint8))
        if fc.get("scale"):
            front = front.resize((int(front.size[0] * fc["scale"]), int(front.size[1] * fc["scale"])), Image.LANCZOS)
        item["front"] = titled(front, fc.get("sheet_title", "H. The ornament where the painting shows it square-on"), f_head,
                               fc.get("sheet_sub", "the same entablature on the front of the house, as painted\n(about 381 px to a tile); on the street side it is seen 7 degrees from edge-on"), f_small)
    bold = font(13, True)
    as_is = any("camera_as_is" in r for r in nums["dimensions"])
    rows = [["Dimension", "tiles", "range"] + (["camera as is"] if as_is else [])]
    for r in nums["dimensions"]:
        rows.append([r["what"], fmt(r["tiles"], r.get("decimals", 2)), r["range"].replace("+-", "\u00b1")] + ([fmt(r["camera_as_is"]) if "camera_as_is" in r else ""] if as_is else []))
    t1 = table(rows, f_small, bold, [400, 54, 160] + ([96] if as_is else []),
               "Dimensions in tiles" + (" (last column: the same points without taking the lean out)" if as_is else ""))
    rows = [["Proportion", "a : b", "ratio", "close to"]] + [[r["what"], f"{fmt(r['a'])} : {fmt(r['b'])}", fmt(r["ratio"]), r["close_to"]] for r in nums["proportions"]]
    t2 = table(rows, f_small, bold, [330, 120, 56, 110], "Proportions")
    item["dims"], item["props"] = t1, t2
    rows_left = data.get("sheet_left", [["dims", "props"]])
    rows_right = data.get("sheet_rows", [["window", "door", "key"], ["entablature", "sec:0", "sec:1"], ["loggia", "front"]])
    left += [side_by_side([item[k] for k in row if k in item], 30) for row in rows_left]
    right = stacked([side_by_side([item[k] for k in row if k in item], 26) for row in rows_right], 26)
    body = side_by_side([stacked(left, 24), right], 34)
    head = Image.new("RGB", (body.size[0], 96), (255, 255, 255))
    d = ImageDraw.Draw(head)
    d.text((8, 4), data["title"], font=f_title, fill=INK)
    d.text((8, 48), data["subtitle"], font=font(16), fill=GREY)
    d.text((8, 70), data["subtitle2"], font=font(16), fill=GREY)
    out = stacked([head, body], 8)
    canvas = Image.new("RGB", (out.size[0] + 40, out.size[1] + 40), (255, 255, 255))
    canvas.paste(out, (20, 20))
    return canvas


def sheet_painting(data):
    f, fh, fs = font(14), font(19, True), font(13)
    fonts = (f, f)
    pm = data.get("painting_main", {"z": [-1.6, 12.6], "h": [-0.6, 17.6], "s": 84})
    a = painting_view(data, tuple(pm["z"]), tuple(pm["h"]), pm["s"], fonts)
    main = titled(a.im, pm.get("title", "The painting redrawn as a side view of the street face, seen from the street (house front at the right)"), fh,
                  pm.get("sub", "Every height is taken in the plane of the face there (section E, F). Yellow: grid of one tile. Red: measured outlines that lie in the face.\n"
                                "Grey: outside the painted surface. Parts that stand off the face come out displaced here; they are at the right, each in its own plane."), fs)
    col = []
    for pv in data.get("plane_views", []):
        p = painting_view(data, tuple(pv["z"]), tuple(pv["h"]), pv["s"], fonts, X=pv["X"], grid=pv.get("grid", 0.5), tol=pv.get("tol", 0.03))
        col.append(titled(p.im, pv["title"], fh))
    if "front_crop" in data:
        x0, y0, x1, y1 = data["front_crop"]["crop"]
        crop = Image.fromarray(elev.painting()[y0:y1, x0:x1].astype(np.uint8))
        col.append(titled(crop, data["front_crop"]["title"], fh, data["front_crop"]["sub"], fs))
    parts = [main]
    if data.get("plane_rows"):                  # columns of plane views, given by their numbers
        parts += [stacked([col[i] for i in c], 22) for c in data["plane_rows"]]
        if "front_crop" in data:
            parts[1] = stacked([parts[1], col[-1]], 22)
    elif col:
        parts.append(side_by_side([col[0], stacked(col[1:], 22)], 26) if len(col) > 1 else col[0])
    out = side_by_side(parts, 30)
    canvas = Image.new("RGB", (out.size[0] + 40, out.size[1] + 40), (255, 255, 255))
    canvas.paste(out, (20, 20))
    return canvas


def sheet_overlay(data):
    f = font(18)
    parts = [overlay(data, tuple(c["crop"]), c["scale"], f, c["title"]) for c in data["overlay_crops"]]
    rows = data.get("overlay_rows")
    body = stacked([side_by_side([parts[i] for i in r], 14) for r in rows], 14) if rows else side_by_side(parts, 14)
    return titled(body, "Check: the measured side view projected back onto the painting", font(22, True),
                  data.get("overlay_legend", "red: walls, frames, sills, piers \u00b7 yellow: openings \u00b7 green: mouldings and courses \u00b7 cyan: iron bars, pole, brackets \u00b7 magenta: gilded parts \u00b7 orange: jar and plant"), font(15))


def draw_sheet(folder, name):
    """One sheet, drawn and saved (each runs in its own process)."""
    data = load(folder)
    if name == "side_view":
        sheet_drawing(data, numbers(data)).save(Path(folder) / "side_view.jpg", quality=90)
    elif name == "side_view_painting":
        sheet_painting(data).save(Path(folder) / "side_view_painting.jpg", quality=88)
    else:
        sheet_overlay(data).save(Path(folder) / "side_view_overlay.jpg", quality=88)


def main(folder=HERE):
    folder = Path(folder)
    data = load(folder)
    nums = numbers(data)
    (folder / "side_view_data.json").write_text(json.dumps(nums, indent=1), encoding="utf-8")
    with ProcessPoolExecutor(max_workers=3) as pool:        # the three sheets at the same time
        for job in [pool.submit(draw_sheet, folder, n) for n in ("side_view", "side_view_painting", "side_view_overlay")]:
            job.result()
    for r in nums["dimensions"]:
        print(f"  {r['what']:58s} {r['tiles']:6.2f}  {r.get('camera_as_is', '')}")
    for r in nums["proportions"]:
        print(f"  {r['what']:58s} {r['a']:.2f} : {r['b']:.2f} = {r['ratio']:.3f}  {r['close_to']}")


if __name__ == "__main__":
    import sys
    main(sys.argv[1] if len(sys.argv) > 1 else HERE)
