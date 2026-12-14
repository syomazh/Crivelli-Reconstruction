"""Task III: camera for the house and rectified views of its street wall.

The house is seen in the painting with the camera of Task I (analysis/perspective):
vanishing point V = (791.1, 2291.0), focal length 2269 px, eye 4.19 tiles above the pavement
and 5.953 tiles in front of the first cross joint (row 0). World axes as in Task II: X to the
right of the eye's axis, Zr into depth from row 0, H up from the pavement, all in tiles.

One thing is added for the house. Its verticals are painted leaning to the left going up, by
LEAN = 0.006 px per px (0.34 degrees), while the edges of the panel are upright. A wall that is
upright in space cannot do that in a picture with one vanishing point. The lean is therefore
taken as part of how the house was drawn: a point of the house at (X, Zr, H) is painted at

    x = VX + D * (X - LEAN * H) / Ze        y = VY - D * (H - EYE_H) / Ze        Ze = Zr + Z0

which is the picture of a house that leans LEAN tiles to the left per tile of height. A side
view looks along X, so the lean drops out of it: jambs and corners come out upright, depths are
those of the wall's foot, and heights are measured with the depth of the foot.

Use as a module, or from the command line:

    python elev.py px 1394 2260 [--x 2.0] [--lean 0.006]     painting pixel -> (Zr, H) on the plane X
    python elev.py tile 1.57 4.3 [--x 2.0]                   (Zr, H) on the plane X -> painting pixel
    python elev.py view out.jpg --z 0 4 --h 0 6 [--x 2.0] [--ppt 200] [--grid 0.5]
                                                             the plane X redrawn as a true side view
"""
import argparse
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
IMAGE = ROOT / "The_Annunciation,_with_Saint_Emidius_-_Carlo_Crivelli_-_National_Gallery.jpg"
VX, VY, D, EYE_H, Z0 = 791.1, 2291.0, 2269.0, 4.19, 5.953
LEAN = 0.006                        # lean of the house's verticals, px per px (see lean_check.json)
WALL_X = 2.0                        # the street wall of the house (Task II)
PAINTED = (31, 17, 2970, 4190)      # painted surface inside the image file: x0, y0, x1, y1


def project(X, Zr, H, lean=LEAN):
    """World point of the house -> pixel of the painting."""
    ze = Zr + Z0
    return VX + D * (X - lean * H) / ze, VY - D * (H - EYE_H) / ze


def on_wall(x, y, X0=WALL_X, lean=LEAN):
    """Pixel -> (Zr, H) of the point of the plane X = X0 that is painted there."""
    ze = D * (X0 - lean * EYE_H) / ((x - VX) - lean * (y - VY))
    return ze - Z0, EYE_H - (y - VY) * ze / D


def on_frontal(x, y, Zr, lean=LEAN):
    """Pixel -> (X, H) of the point of the frontal plane at depth Zr that is painted there."""
    ze = Zr + Z0
    H = EYE_H - (y - VY) * ze / D
    return (x - VX) * ze / D + lean * H, H


def on_level(x, y, H, lean=LEAN):
    """Pixel -> (X, Zr) of the point of the level plane at height H that is painted there."""
    ze = D * (EYE_H - H) / (y - VY)
    return (x - VX) * ze / D + lean * H, ze - Z0


_cache = {}


def painting():
    if "im" not in _cache:
        _cache["im"] = np.asarray(Image.open(IMAGE).convert("RGB"), dtype=np.float32)
    return _cache["im"]


def rectify(z, h, ppt=200, X0=WALL_X, lean=LEAN, supersample=2, void=(150, 150, 150)):
    """The plane X = X0 between depths z = (z0, z1) and heights h = (h0, h1) as a true side view:
    Zr runs to the right, H up, ppt pixels per tile. Places outside the painted surface are grey.
    X0 may be a function H -> X: then every height is taken in its own plane (a moulded face)."""
    from scipy.ndimage import map_coordinates
    im = painting()
    k = ppt * supersample
    w, hh = int(round((z[1] - z[0]) * k)), int(round((h[1] - h[0]) * k))
    Zr = z[0] + (np.arange(w) + 0.5) / k
    H = h[1] - (np.arange(hh) + 0.5) / k
    Zr, H = np.meshgrid(Zr, H)
    x, y = project(X0(H) if callable(X0) else X0, Zr, H, lean)      # X0 may be a function of the height
    inside = (x >= PAINTED[0]) & (x <= PAINTED[2]) & (y >= PAINTED[1]) & (y <= PAINTED[3]) & (Zr + Z0 > 0.5)
    out = np.empty((hh, w, 3), dtype=np.uint8)
    for c in range(3):
        ch = map_coordinates(im[:, :, c], [y, x], order=1, mode="nearest")
        out[:, :, c] = np.where(inside, np.clip(ch, 0, 255), void[c]).astype(np.uint8)
    res = Image.fromarray(out)
    if supersample > 1:
        res = res.resize((w // supersample, hh // supersample), Image.LANCZOS)
    return res


def font(size, bold=False):
    try:
        return ImageFont.truetype("arialbd.ttf" if bold else "arial.ttf", size)
    except OSError:
        return ImageFont.load_default()


def view(path, z, h, ppt=200, X0=WALL_X, lean=LEAN, grid=0.5):
    """Rectified view with a grid in tiles and numbers on the left and bottom margins."""
    im = rectify(z, h, ppt, X0, lean)
    ml, mb = 56, 30
    page = Image.new("RGB", (im.size[0] + ml + 8, im.size[1] + mb + 8), (255, 255, 255))
    page.paste(im, (ml, 8))
    d = ImageDraw.Draw(page, "RGBA")
    f = font(13)
    if grid:
        n0, n1 = int(np.ceil(z[0] / grid - 1e-9)), int(np.floor(z[1] / grid + 1e-9))
        for n in range(n0, n1 + 1):
            v = n * grid
            px = ml + (v - z[0]) * ppt
            whole = abs(v - round(v)) < 1e-9
            d.line([(px, 8), (px, 8 + im.size[1])], fill=(255, 255, 0, 150 if whole else 70), width=1)
            d.text((px, 8 + im.size[1] + 4), f"{v:g}", font=f, fill=(0, 0, 0), anchor="ma")
        n0, n1 = int(np.ceil(h[0] / grid - 1e-9)), int(np.floor(h[1] / grid + 1e-9))
        for n in range(n0, n1 + 1):
            v = n * grid
            py = 8 + (h[1] - v) * ppt
            whole = abs(v - round(v)) < 1e-9
            d.line([(ml, py), (ml + im.size[0], py)], fill=(255, 255, 0, 150 if whole else 70), width=1)
            d.text((ml - 5, py), f"{v:g}", font=f, fill=(0, 0, 0), anchor="rm")
    d.text((4, 8 + im.size[1] + 4), f"X={X0:g}", font=f, fill=(120, 0, 0))
    page.save(path, quality=92)
    return page.size


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("what", choices=["px", "tile", "view"])
    ap.add_argument("args", nargs="*")
    ap.add_argument("--x", type=float, default=WALL_X, help="the plane X = this value (default: the street wall, 2.0)")
    ap.add_argument("--lean", type=float, default=LEAN)
    ap.add_argument("--z", type=float, nargs=2, default=(-1.0, 12.5))
    ap.add_argument("--h", type=float, nargs=2, default=(-0.5, 18.0))
    ap.add_argument("--ppt", type=float, default=200, help="pixels per tile of the view")
    ap.add_argument("--grid", type=float, default=0.5, help="grid step in tiles, 0 for none")
    a = ap.parse_args()
    if a.what == "px":
        x, y = float(a.args[0]), float(a.args[1])
        zr, hh = on_wall(x, y, a.x, a.lean)
        print(f"pixel ({x:g}, {y:g}) on the plane X = {a.x:g}:  Zr {zr:.3f}  H {hh:.3f}")
    elif a.what == "tile":
        zr, hh = float(a.args[0]), float(a.args[1])
        x, y = project(a.x, zr, hh, a.lean)
        print(f"(Zr {zr:g}, H {hh:g}) on the plane X = {a.x:g}:  pixel ({x:.1f}, {y:.1f})")
    else:
        size = view(a.args[0], tuple(a.z), tuple(a.h), a.ppt, a.x, a.lean, a.grid)
        print(a.args[0], size)


if __name__ == "__main__":
    sys.exit(main())
