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

Usage: python draw.py
"""
import json
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import elev
from elev import D, EYE_H, LEAN, PAINTED, VX, VY, WALL_X, Z0, font, project

HERE = Path(__file__).resolve().parent
INK, GREY, LIGHT = (25, 25, 25), (120, 120, 120), (200, 200, 200)
BLUE, RED, GOLD, IRON, STONE, VOID = (20, 60, 210), (190, 30, 30), (170, 120, 0), (60, 60, 65), (236, 232, 222), (150, 150, 155)
WOOD, GREEN, VIOLET = (150, 110, 60), (40, 120, 60), (120, 80, 170)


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
    """A length in tiles: two decimals, without a trailing zero pair."""
    s = f"{v:.{nd}f}"
    return s


def profile_fn(profile):
    """profile: [[H, p], ...] going up, p = how far the street face stands out from the wall plane.
    Returns H -> X of the face (piecewise linear, constant beyond the ends)."""
    hs = np.array([q[0] for q in profile], float)
    ps = np.array([q[1] for q in profile], float)
    return lambda H: WALL_X - np.interp(H, hs, ps)


def texture(z, h, ppt, profile=None, X0=WALL_X):
    """The painting straightened into the side view: every height in the plane of the street face there."""
    if profile is None:
        return elev.rectify(z, h, ppt, X0)
    return elev.rectify(z, h, ppt, profile_fn(profile))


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


class Panel:
    """A drawing area in side-view coordinates: Zr to the right, H up, s pixels per tile."""

    def __init__(self, z, h, s, margin=(60, 20, 20, 40)):
        self.z0, self.z1 = z
        self.h0, self.h1 = h
        self.s = s
        self.ml, self.mt, self.mr, self.mb = margin
        self.w = int(round((self.z1 - self.z0) * s)) + self.ml + self.mr
        self.h = int(round((self.h1 - self.h0) * s)) + self.mt + self.mb
        self.im = Image.new("RGB", (self.w, self.h), (255, 255, 255))
        self.d = ImageDraw.Draw(self.im, "RGBA")

    def P(self, z, h):
        return (self.ml + (z - self.z0) * self.s, self.mt + (self.h1 - h) * self.s)

    def paste(self, img):
        """An image that covers exactly the panel's range."""
        self.im.paste(img.resize((int(round((self.z1 - self.z0) * self.s)), int(round((self.h1 - self.h0) * self.s))), Image.LANCZOS),
                      (self.ml, self.mt))
        self.d = ImageDraw.Draw(self.im, "RGBA")

    def frame(self):
        a, b = self.P(self.z0, self.h1), self.P(self.z1, self.h0)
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
            q = self.P(self.z0, v)
            lab = abs(v / label_every - round(v / label_every)) < 1e-9
            self.d.line([q, (q[0] - (7 if lab else 4), q[1])], fill=colour, width=1)
            if lab:
                self.d.text((q[0] - 9, q[1]), f"{v:g}", font=fnt, fill=colour, anchor="rm")
            n += 1
        self.d.rectangle([a[0], b[1], b[0], a[1]], outline=colour, width=1)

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
            self.d.rectangle([p[0], p[1], q[0], q[1]], fill=fill if len(fill) == 4 else fill + (255,))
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
        tag(self.d, (q[0] + dx, q[1] + dy), text, fnt, fill, anchor=anchor, back=back)

    def leader(self, z, h, text, fnt, dx, dy, fill=INK, anchor=None):
        q = self.P(z, h)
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
        """Vertical dimension between heights h0 and h1, drawn at depth z (shifted off pixels right)."""
        p, q = self.P(z, h0), self.P(z, h1)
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
    "bar": (IRON, 3, None), "bracket": (IRON, 2, None), "pole": (WOOD, 2, (214, 190, 140)),
    "relief": (GOLD, 2, (236, 214, 150)), "ornament": (GOLD, 1, None), "pier": (INK, 2, STONE), "arch": (INK, 2, None),
    "object": (GREEN, 1, None), "shadow": (GREY, 1, None), "other": (INK, 1, None), "outline": (INK, 3, None),
}


def load():
    return json.loads((HERE / "elevation.json").read_text(encoding="utf-8"))


def el(data, ident):
    return next(e for e in data["elements"] if e["id"] == ident)


def box(e):
    """Smallest rectangle round a part: z0, h0, z1, h1."""
    zs, hs = [p[0] for p in e["zh"]], [p[1] for p in e["zh"]]
    return min(zs), min(hs), max(zs), max(hs)


def draw_part(panel, e, weight=1.0, fill=True):
    colour, width, tint = STYLE.get(e["kind"], STYLE["other"])
    if e.get("colour"):
        colour = tuple(e["colour"])
    width = max(1, int(round(e.get("width", width) * weight)))
    dash = (6, 5) if e.get("seen") == "none" else None
    tint = tuple(e["fill"]) if e.get("fill") else tint
    if not fill or e.get("nofill"):
        tint = None
    pts = [tuple(p) for p in e["zh"]]
    if e["shape"] == "rect":
        panel.rect(pts[0], pts[1], fill=tint, outline=colour, width=width, dash=dash)
    elif e["shape"] == "polygon":
        panel.poly(pts, fill=tint, outline=colour, width=width, dash=dash)
    elif e["shape"] == "line":
        panel.line(pts, colour, width, dash)
    else:
        for p in pts:
            q = panel.P(*p)
            panel.d.ellipse([q[0] - 3, q[1] - 3, q[0] + 3, q[1] + 3], fill=colour + (255,))


def draw_parts(panel, data, layer, weight=1.0, fill=True):
    """All parts of one layer, in the order of the file (back to front)."""
    for e in data["elements"]:
        if layer in e.get("layers", ["main"]):
            draw_part(panel, e, weight, fill)


def masonry(panel, data, region, colour=(150, 150, 150), which="ground"):
    """Joints continued by rule inside a rectangle (z0, h0, z1, h1) where the painting does not show the wall:
    the measured course heights, and upright joints in running bond at the measured mean block length."""
    m = data["masonry"][which]
    z0, h0, z1, h1 = region
    joints = [h for h in m["joints_H"] if h0 - 1e-6 <= h <= h1 + 1e-6]
    for h in joints:
        panel.line([(z0, h), (z1, h)], colour, 1)
    levels = sorted(set([h0, h1] + joints))
    L = m["block_length"]
    for i, (a, b) in enumerate(zip(levels[:-1], levels[1:])):
        k = [h for h in m["joints_H"] if h <= a + 1e-6]
        shift = (len(k) % 2) * L / 2
        n = math.ceil((z0 - shift) / L)
        while n * L + shift < z1:
            z = n * L + shift
            if z > z0:
                panel.line([(z, a), (z, b)], colour, 1)
            n += 1


def seen_limit(panel, data, fnt, label=True):
    """Hatch what the picture does not show of the street side: above the picture's top edge, and behind the cornice."""
    for r in data["not_seen"]:
        panel.hatch([tuple(p) for p in r["zh"]], colour=tuple(r.get("colour", (110, 110, 110, 120))), step=r.get("step", 9))
        if label and r.get("label"):
            panel.text(r["label_at"][0], r["label_at"][1], r["label"], fnt, fill=GREY, anchor=r.get("anchor", "mm"))
