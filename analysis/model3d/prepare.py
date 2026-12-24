"""Task VII, step 1: pictures for the 3D model. Runs in the ordinary Python (numpy, scipy, Pillow), about half a minute.

  textures/m_*.jpg   clean materials, drawn here in the painting's colours: brick, ashlar, marble, wood, tiles. The joints of the measured walls stand where
                     the side views (Tasks III and V) have them.
  textures/o_*.jpg   ornament: friezes, pilasters, jamb, arch, carpets' ground, inscription. Taken from the painting where it shows them square-on (or straightened),
                     evened out in brightness and set up to repeat.
  textures/c_*.png   cut-outs with a clear ground: the people and the things in cutouts.py
  scene.json         where each of these goes, for build_blender.py

    python analysis/model3d/prepare.py
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy.ndimage import binary_dilation, binary_erosion, binary_opening, distance_transform_edt, gaussian_filter, gaussian_gradient_magnitude, label, map_coordinates, median_filter, watershed_ift

HERE = Path(__file__).resolve().parent
for p in ("sideview", "heights"):
    sys.path.insert(0, str(HERE.parent / p))
import elev  # noqa: E402
from cutouts import CARDS, EXTRA, PEOPLE  # noqa: E402
from elev import D, EYE_H, LEAN, VX, VY, Z0  # noqa: E402
from readings import FIGURES, OUTLINES  # noqa: E402

T = HERE / "textures"
T.mkdir(exist_ok=True)
IMG = elev.painting()
HOUSE = json.loads((HERE.parent / "sideview" / "elevation.json").read_text(encoding="utf-8"))
LEFT = json.loads((HERE.parent / "leftbuilding" / "elevation.json").read_text(encoding="utf-8"))
scene = dict(materials={}, cards=[])


def save(name, arr, size, **kw):
    """Store a picture and the length in tiles that it covers (width, height)."""
    a = np.clip(arr, 0, 255).astype(np.uint8)
    Image.fromarray(a).save(T / f"{name}.jpg", quality=90)
    scene["materials"][name] = dict(file=f"{name}.jpg", size=[float(size[0]), float(size[1])], **kw)


def noise(h, w, sy, sx=None, seed=0):
    """Smooth noise that repeats at its edges, mean 0, spread 1."""
    sx = sy if sx is None else sx
    r = np.random.default_rng(seed).standard_normal((h, w))
    fy, fx = np.fft.fftfreq(h)[:, None], np.fft.fftfreq(w)[None]
    n = np.fft.ifft2(np.fft.fft2(r) * np.exp(-2 * np.pi ** 2 * ((fy * sy) ** 2 + (fx * sx) ** 2))).real
    return (n - n.mean()) / n.std()


def ramp(v, stops):
    """Colours along a scale: stops = [(value, (r, g, b)), ...]"""
    xs = [s[0] for s in stops]
    return np.stack([np.interp(v, xs, [s[1][c] for s in stops]) for c in range(3)], -1)


# ------------------------------------------------------------------ clean materials
def blocks(w_t, h_t, ppt, beds, perps, colours, joint, jw, seed=0, spread=7.0, grain=(3.0, 1.2), bevel=0.0):
    """A wall of blocks, w_t by h_t tiles: beds = heights of the level joints, perps(i) = places of the upright joints of course i."""
    W, H = int(round(w_t * ppt)), int(round(h_t * ppt))
    k = 2
    im = Image.new("RGB", (W * k, H * k), joint)
    d = ImageDraw.Draw(im)
    rng = np.random.default_rng(seed)
    g = jw * ppt * k / 2
    lev = sorted({0.0, *[b for b in beds if 0 < b < h_t], h_t})
    for i, (a, b) in enumerate(zip(lev[:-1], lev[1:])):
        ps = sorted(p for p in perps(i) if 0 < p < w_t)
        ps = [0.0 - (0.02 if ps and ps[0] > 0.02 else 0)] + ps + [w_t + 0.02]
        for p, q in zip(ps[:-1], ps[1:]):
            if (q - p) * ppt * k <= 2 * g + 1 or (b - a) * ppt * k <= 2 * g + 1:
                continue
            c = np.array(colours[rng.integers(len(colours))], float) + rng.normal(0, spread)
            d.rectangle([p * ppt * k + g, (h_t - b) * ppt * k + g, q * ppt * k - g, (h_t - a) * ppt * k - g], fill=tuple(int(v) for v in np.clip(c, 0, 255)))
    a = np.asarray(im.resize((W, H), Image.LANCZOS), float)
    return a + (noise(H, W, 1.0, seed=seed + 1) * grain[0] + noise(H, W, 9.0, seed=seed + 2) * grain[1] * 2)[..., None]


def bond(step, start=0.0, end=40.0, jitter=0.0, seed=0):
    """Upright joints of a wall in half bond."""
    rng = np.random.default_rng(seed)
    base = np.arange(start - step, end, step)
    off = {}

    def f(i):
        if i not in off:
            off[i] = base + (step / 2 if i % 2 else 0) + rng.normal(0, jitter * step, len(base))
        return off[i]
    return f


def listed(per, start, end):
    """Upright joints at measured places, every second course half a block on; carried on at the mean step beyond them."""
    per = list(per)
    st = float(np.mean(np.diff(per)))
    while per[0] - st > start:
        per.insert(0, per[0] - st)
    while per[-1] + st < end:
        per.append(per[-1] + st)
    mids = [(a + b) / 2 for a, b in zip(per[:-1], per[1:])]
    return lambda i: [p - start for p in (per if i % 2 == 0 else mids)]


# pavement: 4 x 4 tiles, joints on whole numbers
n = 4 * 200
base = np.zeros((n, n, 3))
rng = np.random.default_rng(3)
for r in range(4):
    for c in range(4):
        base[r * 200:(r + 1) * 200, c * 200:(c + 1) * 200] = np.array([208, 174, 130]) + rng.normal(0, 5) * np.array([1, 1.0, 0.9])
crack = np.minimum(np.abs(noise(n, n, 13, seed=5)), np.abs(noise(n, n, 17, seed=6)))      # thin veins where the noise passes through nought
vein = np.clip(1.25 - crack / 0.09, 0, 1) * np.clip(noise(n, n, 60, seed=7) * 0.5 + 0.55, 0, 1)
base += (noise(n, n, 2, seed=8) * 2 + noise(n, n, 40, seed=9) * 5)[..., None]
base = base * (1 - 0.55 * vein[..., None]) + np.array([192, 104, 66]) * 0.55 * vein[..., None]
yy, xx = np.mgrid[:n, :n]
dist = np.minimum(np.minimum(xx % 200, 200 - xx % 200), np.minimum(yy % 200, 200 - yy % 200))
j = np.clip(1.9 - dist, 0, 1)[..., None]
save("m_pavement", base * (1 - j) + np.array([62, 44, 32]) * j, (4, 4))

BRICKS = [(188, 108, 72), (178, 96, 62), (196, 118, 80), (206, 146, 96), (170, 90, 60), (200, 128, 84), (212, 160, 108)]
mb = LEFT["masonry"]["brick"]
save("m_brick_left", blocks(8.4, 5.0, 130, mb["joints_H"], bond(0.42, 0, 9, 0.02), BRICKS, (232, 222, 196), 0.018, seed=11), (8.4, 5.0))
ml = LEFT["masonry"]["lower"]
OLIVE = [(156, 144, 102), (146, 132, 94), (134, 122, 86), (150, 134, 100), (164, 146, 112), (140, 130, 96), (158, 132, 100)]
save("m_ashlar_left", blocks(16.4, 11.44, 74, ml["joints_H"], listed(ml["perpends"], -0.9, 15.5), OLIVE, (58, 50, 34), 0.03, seed=12, grain=(4, 3)), (16.4, 11.44), origin=[-0.9, 0.0])
save("m_ashlar_left_up", blocks(5.6, 4.16, 100, [h - 11.77 for h in (12.35, 12.93, 13.42, 13.90, 14.62, 15.18)], bond(1.02, 0.3, 7, 0.08, 4), OLIVE, (58, 50, 34), 0.03, seed=13, grain=(4, 3)), (5.6, 4.16), origin=[0.0, 11.77])
CREAM = [(214, 204, 168), (206, 196, 156), (198, 186, 148), (220, 210, 178), (208, 192, 150), (216, 204, 160), (200, 192, 158)]
mg, mu = HOUSE["masonry"]["ground"], HOUSE["masonry"]["upper"]
a = blocks(11.2, 5.7, 128, mg["joints_H"], listed(mg["perpends"], 0, 11.2), CREAM, (248, 242, 218), 0.022, seed=14)
q = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))                                   # the quoins at both corners, as measured
dq = ImageDraw.Draw(q)
for e in HOUSE["elements"]:
    if e["id"] in ("quoins_near", "quoins_far"):
        pts = [(p[0] * 128, (5.7 - p[1]) * 128) for p in e["zh"]]
        dq.polygon(pts, fill=(208, 182, 150))
        dq.line(pts + [pts[0]], fill=(240, 230, 206), width=3)
        zs = sorted({p[0] for p in e["zh"]})
        for hh in sorted({p[1] for p in e["zh"]}):
            x0, x1 = (0, zs[1] if e["id"] == "quoins_near" else 0) if e["id"] == "quoins_near" else (zs[1], 11.2)
            dq.line([(x0 * 128, (5.7 - hh) * 128), (x1 * 128, (5.7 - hh) * 128)], fill=(240, 230, 206), width=3)
save("m_ashlar_house", np.asarray(q, float) + noise(a.shape[0], a.shape[1], 1.2, seed=15)[..., None] * 1.5, (11.2, 5.7), origin=[0.0, 0.0])
save("m_ashlar_house_up", blocks(11.2, 6.6, 110, [h - 8.15 for h in [8.35, 8.55, 8.75, 8.95] + mu["joints_H"]], listed(mu["perpends"], 0, 11.2), CREAM, (248, 242, 218), 0.022, seed=16), (11.2, 6.6), origin=[0.0, 8.15])
save("m_brick_far", blocks(7.6, 4.48, 90, np.arange(0.56, 4.4, 0.56), bond(1.9, 0, 9, 0.03), [(168, 104, 72), (156, 92, 64), (178, 116, 82), (160, 98, 70), (186, 128, 90)], (214, 190, 160), 0.07, seed=17), (7.6, 4.48))
save("m_brick_far_top", blocks(7.6, 4.48, 90, np.arange(0.56, 4.4, 0.56), bond(1.9, 0, 9, 0.03), [(214, 190, 138), (206, 178, 126), (222, 200, 150), (208, 172, 120)], (240, 228, 190), 0.07, seed=18), (7.6, 4.48))
save("m_brick_tower", blocks(3.0, 2.16, 150, np.arange(0.18, 2.1, 0.18), bond(0.5, 0, 4, 0.03), [(214, 194, 146), (222, 204, 158), (206, 184, 134), (212, 170, 120), (224, 208, 170)], (246, 238, 214), 0.028, seed=19), (3.0, 2.16))

SPECK = lambda h, w, s, amp, seed: (noise(h, w, 1.0, seed=seed) * amp * 0.5 + noise(h, w, s, seed=seed + 1) * amp)[..., None]      # noqa: E731


def plain(name, colour, amp=3.0, s=14, seed=0, size=(2, 2), px=256):
    save(name, np.ones((px, px, 3)) * np.array(colour, float) + SPECK(px, px, s, amp, seed), size)


plain("m_stone_grey", (170, 168, 160), 4, seed=31)
plain("m_stone_dark", (134, 131, 123), 4, seed=32)
plain("m_stone_white", (238, 232, 210), 3, seed=33)
plain("m_stone_beige", (204, 188, 164), 5, seed=34)
plain("m_ledge", (206, 200, 182), 5, seed=35)
plain("m_terracotta", (200, 116, 76), 4, seed=36)
plain("m_red_field", (184, 98, 64), 6, seed=37)
plain("m_red_reveal", (206, 138, 100), 5, seed=38)
plain("m_cream", (226, 204, 160), 4, seed=39)
plain("m_orange", (190, 120, 80), 4, seed=40)
plain("m_brown_slab", (166, 118, 80), 5, seed=41)
plain("m_plaster_grey", (172, 166, 154), 5, seed=42)
plain("m_plaster_white", (232, 228, 208), 4, seed=43)
plain("m_gold", (190, 142, 56), 8, seed=44)
plain("m_iron", (66, 63, 57), 4, seed=45, px=64)
plain("m_bamboo", (200, 174, 118), 7, seed=46, px=128)
plain("m_jug", (168, 96, 60), 6, seed=47)
plain("m_bowl", (214, 206, 178), 5, seed=48)
plain("m_earth", (178, 156, 112), 6, s=22, seed=49, size=(30, 30), px=640)
plain("m_brown_floor", (158, 116, 82), 8, seed=50, size=(4, 4))
plain("m_dark", (52, 46, 40), 2, seed=51, px=64)
plain("m_wall_blue_grey", (124, 122, 118), 3, seed=52)
plain("m_pink_plinth", (214, 164, 128), 6, seed=53)
plain("m_green_cloth", (38, 72, 30), 5, seed=54)
plain("o_linen", (222, 218, 202), 4, seed=55)
plain("m_assumed", (186, 188, 192), 1, s=5, seed=56, px=64, size=(8, 8))
plain("m_observer", (72, 98, 152), 2, seed=57, px=64)
plain("m_house_light", (166, 163, 154), 3, seed=112)
plain("m_house_grey", (140, 137, 130), 4, seed=113)
plain("m_house_dark", (100, 97, 93), 3, seed=114)
plain("m_cane", (172, 134, 84), 7, seed=115, px=128)
plain("m_shaft_grey", (117, 113, 105), 4, seed=101)
plain("m_stone_light", (190, 186, 175), 3, seed=102)
plain("m_stone_shade", (176, 160, 132), 4, seed=103)
plain("m_soffit_grey", (112, 110, 110), 3, seed=104)
plain("m_fillet_grey", (208, 200, 190), 3, seed=105)
plain("m_reveal", (157, 153, 138), 4, seed=106)
plain("m_reveal_brown", (152, 124, 100), 4, seed=107)
plain("m_reveal_dark", (112, 104, 97), 4, seed=108)
plain("m_lintel", (110, 72, 48), 5, seed=109)
plain("m_red_dark", (128, 62, 42), 5, seed=110)
plain("m_greenery", (92, 104, 62), 16, s=9, seed=111)
plain("m_gourd", (204, 178, 104), 9, s=10, seed=58)
plain("m_apple", (206, 168, 104), 8, s=20, seed=59)
v = noise(512, 512, 15, seed=61) + 0.55 * noise(512, 512, 5, seed=62) + 0.2 * noise(512, 512, 1.5, seed=63)
save("m_marble_brown", ramp(v, [(-2.4, (112, 72, 28)), (-1.0, (142, 98, 42)), (0.0, (166, 122, 58)), (0.9, (182, 144, 82)), (1.7, (208, 184, 130)), (2.6, (228, 214, 172))]), (4.5, 4.5))
v = noise(512, 512, 18, seed=64) + 0.6 * noise(512, 512, 5, seed=65)
save("m_marble_green", ramp(v, [(-2.0, (44, 28, 6)), (-0.7, (86, 58, 16)), (0.1, (118, 88, 28)), (0.8, (92, 96, 32)), (1.6, (146, 128, 60)), (2.2, (70, 92, 30))]), (1.6, 1.6))
for nm, c0, c1, seed, planks in (("m_wood", (166, 120, 62), (112, 74, 34), 71, 0), ("m_wood_panel", (150, 110, 64), (96, 66, 34), 75, 0.9)):
    g = noise(512, 512, 60, 2.4, seed=seed) + 0.8 * noise(512, 512, 90, 6, seed=seed + 1)
    a = ramp(np.sin(g * 4.0), [(-1, c1), (0.2, tuple((np.array(c0) + np.array(c1)) / 2)), (1, c0)])
    if planks:
        px = np.arange(512) % 256
        a *= np.where((px < 3)[None, :, None], 0.55, 1.0)
    save(nm, a, (1.8, 2.4))
g = noise(512, 512, 2.4, 60, seed=121) + 0.8 * noise(512, 512, 6, 90, seed=122)                   # boards laid level, for the lower part of the bed
a = ramp(np.sin(g * 4.0), [(-1, (100, 64, 30)), (0.2, (134, 90, 44)), (1, (166, 116, 58))])
a *= np.where((np.arange(512) % 171 < 4)[:, None, None], 0.45, 1.0)
save("m_wood_h", a, (2.4, 1.35))
crack = np.minimum(np.abs(noise(512, 512, 11, seed=123)), np.abs(noise(512, 512, 15, seed=124)))
v = (np.clip(1.2 - crack / 0.10, 0, 1) * np.clip(noise(512, 512, 40, seed=125) * 0.5 + 0.5, 0, 1))[..., None] * 0.6
save("m_marble_veined", (np.array([204, 184, 144]) + SPECK(512, 512, 20, 4, 126)) * (1 - v) + np.array([186, 98, 64]) * v, (2.2, 2.2))
im = Image.new("RGB", (1024, 512), (34, 58, 20))                                                      # top of the bed's cover: rows of gilt sprays on green, drawn after the painted ones
d = ImageDraw.Draw(im)
GOLD = (206, 156, 56)
for r, y in enumerate((64, 192, 320, 448)):
    d.line([(0, y), (1024, y)], fill=GOLD, width=7)
    for i in range(16):
        x, up_ = i * 64 + 32 * (r % 2), (-1) ** i
        t = np.linspace(0, 1, 12)
        d.line([(x + 44 * u, y - up_ * 46 * u ** 1.6) for u in t], fill=GOLD, width=7)
        d.line([(x + 40 * u, y + up_ * 26 * np.sin(u * 2.6)) for u in t], fill=GOLD, width=5)
        for dx, dy in ((44, -46), (30, -40), (54, -34)):
            d.ellipse([x + dx - 7, y + up_ * dy - 6, x + dx + 7, y + up_ * dy + 6], fill=GOLD)
save("o_bed_top", np.asarray(im, float) + SPECK(512, 1024, 14, 6, 127), (4.4, 2.2))
g = np.zeros((256, 256, 3))
yy, xx = np.mgrid[:256, :256]
lit = 0.72 + 0.28 * np.cos((xx % 32) / 32 * 2 * np.pi - 0.8)
row = ((yy % 64) < 5) * 0.35
save("m_roof_tiles", (np.array([176, 112, 74]) * (lit - row)[..., None]) + SPECK(256, 256, 9, 6, 81), (1.6, 1.6))
save("m_roof_tan", (np.array([204, 152, 108]) * (lit - row)[..., None]) + SPECK(256, 256, 9, 6, 82), (1.6, 1.6))
v = np.sin(np.arange(256) / 256 * 2 * np.pi * 16)[None, :] * np.ones((256, 1)) + 0.4 * noise(256, 256, 20, 1.5, seed=83)
save("m_reed", ramp(v, [(-1.4, (156, 112, 76)), (0, (212, 176, 134)), (1.4, (242, 222, 190))]), (2, 2))


# ------------------------------------------------------------------ ornament from the painting
def sample(X, Zr, H, lean=0.0):
    x, y = elev.project(X, Zr, H, lean)
    return np.stack([map_coordinates(IMG[:, :, c], [y, x], order=1, mode="nearest") for c in range(3)], -1)


def frontal(X0, X1, H0, H1, Zr, ppt, lean=0.0):
    w, h = int(round((X1 - X0) * ppt)), int(round((H1 - H0) * ppt))
    X, H = np.meshgrid(X0 + (np.arange(w) + 0.5) / ppt, H1 - (np.arange(h) + 0.5) / ppt)
    return sample(X, Zr, H, lean)


def even(a, sigma=0.35, keep=0.25):
    """Take shadows and stains out: the brightness of broad areas is brought to one level."""
    l = a.mean(2)
    s = max(4.0, sigma * a.shape[0])
    broad = gaussian_filter(l, s, mode="reflect")
    a = a * ((1 - keep) * np.median(l) / np.maximum(broad, 1) + keep)[..., None]
    return np.stack([median_filter(a[:, :, c], 2) for c in range(3)], -1)


def period(a, lo, hi):
    """The step at which a frieze repeats (px), from the match of the strip with itself."""
    l = a.mean(2)
    l = l - gaussian_filter(l, 12)
    best = max(range(lo, min(hi, l.shape[1] - 30)), key=lambda s: float((l[:, s:] * l[:, :-s]).mean() / (l[:, s:].std() * l[:, :-s].std() + 1e-9)))
    return best


def soft_wrap(a, n=10):
    """Blend the last columns into the first so that the picture repeats without a seam."""
    w = np.linspace(0, 1, n)[None, :, None]
    b = a[:, :-n].copy()
    b[:, :n] = a[:, :n] * w + a[:, -n:] * (1 - w)
    return b


def px_X(px, Zr, H, lean=0.0):
    return float((px - VX) * (Zr + Z0) / D + lean * H)


ppt = 380
Xa, Xb = px_X(1558, -0.03, 6.6, LEAN), px_X(1558 + 605 + 12, -0.03, 6.6, LEAN)
a = soft_wrap(even(frontal(Xa, Xb, 6.352, 6.915, -0.03, ppt, LEAN)), 12)
save("o_frieze_main", a, (a.shape[1] / ppt, 0.563))
for nm, h0, h1, zr, pa, pb, lo, hi in (("o_frieze_small", 5.826, 6.006, -0.146, 1885, 2225, 60, 220), ("o_eggs_low", 6.036, 6.112, -0.245, 1560, 2250, 50, 130), ("o_eggs_high", 6.882, 6.999, -0.205, 1600, 2280, 50, 130)):
    a = even(frontal(px_X(pa, zr, h0, LEAN), px_X(pb, zr, h0, LEAN), h0, h1, zr, ppt, LEAN), 0.5)
    s = period(a, lo, hi)
    m = max(1, (a.shape[1] - 14) // s)
    a = soft_wrap(a[:, :s * m + 10], 10)
    save(nm, a, (a.shape[1] / ppt, h1 - h0))
    print(nm, "repeats every", round(s / ppt, 3), "tiles")
for nm, x0 in (("o_shaft_left", 2.08), ("o_shaft_right", 5.07)):
    a = even(frontal(x0, x0 + 0.57, 0.33, 5.11, -0.088, 300, LEAN), 0.08, 0.5)
    if nm == "o_shaft_right":                                  # its right edge is cut by the picture's edge: the last strip is the left one turned round
        cut = int((px_X(2962, -0.088, 2.7, LEAN) - x0) * 300)
        a[:, cut:] = a[:, :a.shape[1] - cut][:, ::-1]
    save(nm, a, (0.57, 4.78))
h, w = int(5.71 * 260), int(0.45 * 260)
Z, H = np.meshgrid((np.arange(w) + 0.5) / 260, 5.81 - (np.arange(h) + 0.5) / 260)
save("o_jamb", even(sample(4.99, Z, H, LEAN), 0.06, 0.5), (0.45, 5.71))
a = frontal(2.95, 3.80, 0.095, 2.33, 0.5, 340, LEAN)                                                  # front of the reading desk; the strip behind the jamb is the next one turned round
k = int(0.045 * 340)
a[:, :k] = a[:, k:2 * k][:, ::-1]
save("o_desk", a, (0.85, 2.235), origin=[2.95, 0.095])
gz = 31.8
for nm, h0, h1, pa, pb, lo, hi in (("o_gate_frieze", 18.33, 19.40, 690, 1032, 60, 230), ("o_gate_eggs", 19.40, 19.93, 690, 1032, 14, 60), ("o_gate_leaves", 19.93, 20.42, 690, 1032, 20, 80), ("o_gate_laurel", 17.70, 18.30, 690, 1032, 60, 200)):
    a = even(frontal(px_X(pa, gz, h0), px_X(pb, gz, h0), h0, h1, gz, 90), 0.5)
    s = period(a, int(lo * 1.5), int(hi * 1.5))
    m = max(1, (a.shape[1] - 14) // s)
    a = soft_wrap(a[:, :s * m + 8], 8)
    save(nm, a, (a.shape[1] / 90, h1 - h0))
    print(nm, "repeats every", round(s / 90, 2), "tiles")
a = even(frontal(-6.52, -4.03, 9.28, 10.11, gz, 110), 0.6)
save("o_gate_pier_frieze", a, (2.49, 0.83))
cx, cy, pt = VX + D * 0.02 / (gz + Z0), VY - D * (11.55 - EYE_H) / (gz + Z0), D / (gz + Z0)        # the carved band of the arch, unrolled
ang, rad = np.meshgrid(np.linspace(np.pi, np.pi / 2, 760), np.linspace(5.36, 4.36, 100))
x, y = cx + np.cos(ang) * rad * pt, cy - np.sin(ang) * rad * pt
save("o_gate_arch", even(np.stack([map_coordinates(IMG[:, :, c], [y, x], order=1) for c in range(3)], -1), 0.5), (1, 1), note="u: from the left springing to the crown; v: from the inner to the outer edge")
s = np.linspace(-0.97, 0.97, 200)
save("o_gate_medallion", even(frontal(-4.90 - 0.95, -4.90 + 0.95, 16.47 - 0.95, 16.47 + 0.95, gz, 110), 0.5, 0.6), (1.9, 1.9))
z = 7.4
for nm, y0, y1, lo, hi in (("o_cherubs", 1972, 2031, 60, 150), ("o_green_leaves", 1931, 1970, 8, 40)):
    h1, h0 = EYE_H + (VY - y0) * (z + Z0) / D, EYE_H + (VY - y1) * (z + Z0) / D
    a = even(frontal(px_X(1832, z, 6), px_X(2205, z, 6), h0, h1, z, 170), 0.6, 0.5)
    s = period(a, lo, hi)
    m = max(1, (a.shape[1] - 12) // s)
    a = soft_wrap(a[:, :s * m + 8], 8)
    save(nm, a, (a.shape[1] / 170, h1 - h0), H=[h0, h1])
z = 3.63                                                       # front of the bed: the strip left of the Virgin's head, turned round and repeated
h1, h0 = 2.79, EYE_H + (VY - 2878) * (z + Z0) / D
a = even(frontal(px_X(1834, z, 2), px_X(2030, z, 2), h0, h1, z, 236), 0.8, 0.7)
save("o_bed_front", np.concatenate([a, a[:, ::-1]], 1), (2 * a.shape[1] / 236, h1 - h0), H=[h0, h1])
a = IMG[3974:4190, 31:2970].copy()                             # the front of the ledge with its inscription and arms
w0, w1 = 1005 - 31, 1160 - 31
a[:40, w0:w1] = a[:40, w0 - (w1 - w0):w0]                       # the tip of the gourd is taken off it
save("o_ledge_front", a[:, ::1], (2939 * (Z0 - 0.28) / D, 216 * (Z0 - 0.28) / D))
a = even(frontal(px_X(2335, -0.05, 7.6, LEAN), px_X(2800, -0.05, 7.6, LEAN), 7.53, 8.05, -0.05, 380, LEAN), 0.8, 0.6)
w = a.shape[1]
r = a[:, int(w * 0.70):]                                       # the peacock stands before the rest: the clear right part, and the same turned round
a = np.concatenate([r[:, ::-1], r], 1)
save("o_putti", a, (a.shape[1] / 380, 0.52))


def on_level(X0, X1, z0, z1, H, ppt, lean=0.0):
    w, h = int(round((X1 - X0) * ppt)), int(round((z1 - z0) * ppt))
    X, Z = np.meshgrid(X0 + (np.arange(w) + 0.5) / ppt, z1 - (np.arange(h) + 0.5) / ppt)
    return sample(X, Z, H, lean)


Image.fromarray(np.clip(on_level(2.2, 5.6, 0.3, 3.6, 11.39, 200, LEAN), 0, 255).astype(np.uint8)).save(T / "_ceiling_loggia.png")      # for looking at only
Image.fromarray(np.clip(on_level(3.6, 7.2, 3.6, 7.4, 6.3, 200, LEAN), 0, 255).astype(np.uint8)).save(T / "_ceiling_room.png")


# ------------------------------------------------------------------ coffers, drawn after the painted ones
def coffer(field, line, petals, centre, beams, cord, n=256):
    """One square coffer seen from below: beams, a sunk field with a line, a flower."""
    k = 3
    im = Image.new("RGB", (n * k, n * k), beams[0])
    d = ImageDraw.Draw(im)
    q = lambda v: v * n * k     # noqa: E731
    d.rectangle([q(0.0), q(0.0), q(1), q(0.035)], fill=beams[1])
    d.rectangle([q(0.0), q(0.0), q(0.035), q(1)], fill=beams[1])
    for t in np.arange(0.02, 1, 0.04):
        for x, y in ((t, 0.017), (0.017, t)):
            d.ellipse([q(x - 0.012), q(y - 0.012), q(x + 0.012), q(y + 0.012)], fill=cord)
    d.rectangle([q(0.13), q(0.13), q(0.905), q(0.905)], fill=beams[2])
    d.rectangle([q(0.17), q(0.17), q(0.865), q(0.865)], fill=field)
    d.rectangle([q(0.20), q(0.20), q(0.835), q(0.835)], outline=line, width=k)
    c = 0.5175
    if petals:
        for m, (rad, wid, col) in enumerate(((0.27, 0.085, petals[1]), (0.20, 0.075, petals[0]))):
            for i in range(8):
                an = np.pi / 4 * i + (np.pi / 8 if m else 0)
                tip = (c + rad * np.cos(an), c + rad * np.sin(an))
                s = (-np.sin(an) * wid / 2, np.cos(an) * wid / 2)
                mid = (c + rad * 0.5 * np.cos(an), c + rad * 0.5 * np.sin(an))
                d.polygon([(q(c), q(c)), (q(mid[0] + s[0]), q(mid[1] + s[1])), (q(tip[0]), q(tip[1])), (q(mid[0] - s[0]), q(mid[1] - s[1]))], fill=col, outline=tuple(int(v * 0.6) for v in col))
        d.ellipse([q(c - 0.035), q(c - 0.035), q(c + 0.035), q(c + 0.035)], fill=centre)
    d.ellipse([q(-0.03), q(-0.03), q(0.05), q(0.05)], fill=(150, 100, 60))
    return np.asarray(im.resize((n, n), Image.LANCZOS), float)


BEAM = ((122, 80, 44), (92, 58, 32), (196, 160, 90))
pink = coffer((196, 104, 98), (236, 190, 170), ((44, 76, 78), (28, 54, 58)), (214, 150, 130), BEAM, (66, 104, 120))
teal = coffer((34, 78, 80), (150, 190, 180), ((232, 188, 168), (204, 146, 128)), (60, 96, 100), BEAM, (66, 104, 120))
save("m_coffers_loggia", np.concatenate([np.concatenate([teal, pink], 1), np.concatenate([pink, teal], 1)], 0), (1.69, 1.0), origin=[3.97 - 0.015, 2.385 - 0.01], note="2 x 2 coffers")
n = 320                                                         # the room's coffers: deep wooden frames, red cords on the beams, a small blue panel with gilt sprays
im = Image.new("RGB", (n, n), (104, 64, 34))
d = ImageDraw.Draw(im)
q = lambda *v: [x * n for x in v]      # noqa: E731
d.rectangle(q(0.10, 0.10, 0.97, 0.97), fill=(74, 44, 22))
for poly, c in (((0.12, 0.12, 0.95, 0.12, 0.74, 0.33, 0.33, 0.33), (150, 98, 46)), ((0.95, 0.12, 0.95, 0.95, 0.74, 0.74, 0.74, 0.33), (176, 122, 58)), ((0.12, 0.95, 0.95, 0.95, 0.74, 0.74, 0.33, 0.74), (122, 78, 38)), ((0.12, 0.12, 0.33, 0.33, 0.33, 0.74, 0.12, 0.95), (98, 60, 30))):
    d.polygon(q(*poly), fill=c, outline=(60, 36, 18))
d.rectangle(q(0.33, 0.33, 0.74, 0.74), fill=(34, 60, 70), outline=(196, 156, 74), width=4)
c = np.array([0.535, 0.535]) * n
for i in range(12):
    an = np.pi / 6 * i
    for rr in np.linspace(6, 44 if i % 3 == 0 else 54, 8):
        p = c + rr * np.array([np.cos(an), np.sin(an)])
        d.ellipse([p[0] - 2.4, p[1] - 2.4, p[0] + 2.4, p[1] + 2.4], fill=(206, 168, 80))
d.ellipse([c[0] - 8, c[1] - 8, c[0] + 8, c[1] + 8], fill=(190, 84, 60), outline=(224, 188, 96))
for t_ in np.arange(0, 1, 0.025):
    for x, y in ((t_, 0.03), (0.03, t_)):
        d.ellipse(q(x - 0.012, y - 0.014, x + 0.012, y + 0.014), fill=(176, 60, 44))
save("m_coffer_room", np.asarray(im, float), (1.19, 1.6), origin=[6.12 - 0.036, 4.1 - 0.048], note="one coffer")
n = 384                                                         # carpet on the room's floor: only its near edge shows in the painting; drawn in the same colours
im = Image.new("RGB", (n, n), (150, 52, 36))
d = ImageDraw.Draw(im)
for y0, h, c in ((0, 40, (40, 24, 18)), (40, 14, (206, 170, 90)), (54, 60, (150, 52, 36)), (114, 14, (206, 170, 90)), (128, 44, (40, 24, 18)), (172, 12, (226, 214, 180)), (184, 80, (166, 62, 42)), (264, 12, (226, 214, 180)), (276, 44, (40, 24, 18)), (320, 14, (206, 170, 90)), (334, 50, (150, 52, 36))):
    d.rectangle([0, y0, n, y0 + h], fill=c)
for y0, c in ((20, (190, 70, 46)), (84, (40, 24, 18)), (150, (190, 70, 46)), (224, (222, 190, 110)), (298, (190, 70, 46)), (358, (40, 24, 18))):
    for i in range(12):
        x = i * 32 + 16
        d.polygon([(x - 11, y0), (x, y0 - 11), (x + 11, y0), (x, y0 + 11)], fill=c)
save("m_carpet_room", np.asarray(im, float) + SPECK(n, n, 3, 5, 91), (1.6, 1.6))


# ------------------------------------------------------------------ cut-outs
def cut(polys, key):
    xs, ys = [p[0] for q in polys for p in q], [p[1] for q in polys for p in q]
    x0, y0, x1, y1 = max(31, int(min(xs)) - 6), max(17, int(min(ys)) - 6), min(2970, int(max(xs)) + 7), min(4190, int(max(ys)) + 7)
    rgb = IMG[y0:y1, x0:x1]
    k = 4
    mask = Image.new("L", ((x1 - x0) * k, (y1 - y0) * k), 0)
    for q in polys:
        ImageDraw.Draw(mask).polygon([((a - x0) * k, (b - y0) * k) for a, b in q], fill=255)
    soft = np.asarray(mask.resize((x1 - x0, y1 - y0), Image.BOX), float) / 255
    m0 = soft > 0.5
    r, g, b = (gaussian_filter(rgb[:, :, c], 0.7) for c in range(3))
    lum = (r + g + b) / 3
    if key in ("edge", "fold"):
        size = min(x1 - x0, y1 - y0)
        wi, wo = (5, 5) if size > 500 else (3, 3) if size > 150 else (2, 2)
        inn, out = binary_erosion(m0, iterations=wi, border_value=1), ~binary_dilation(m0, iterations=wo)
        grad = np.sqrt(sum(gaussian_gradient_magnitude(rgb[:, :, c], 0.8) ** 2 for c in range(3)))
        mark = np.zeros(m0.shape, np.int16)
        mark[inn], mark[out] = 1, 2
        lab = watershed_ift((np.clip(grad / max(grad.max(), 1), 0, 1) * 65000).astype(np.uint16), mark, structure=np.ones((3, 3))) if inn.any() else np.where(m0, 1, 2)
        thin = m0 & ~binary_opening(m0, iterations=wi + 1)
        body = lab == 1
        alpha = gaussian_filter((body | thin).astype(float), 0.8)
        cutoff = np.where(gaussian_filter(thin.astype(float), 2) > 0.1, 0.5, 0.80 if size > 90 else 0.62)      # drawn in by about a pixel, so that no light rim of the ground is left
        alpha = np.clip((alpha - cutoff) * 2.4 + 0.5, 0, 1)
    elif key == "green":                                        # leaves: darker and greener than what is behind them
        green = np.clip((g - np.maximum(r * 0.93, b * 1.04)) / 10, 0, 1)
        dark = np.clip((118 - lum) / 24, 0, 1) if y0 < 1400 or y0 > 1700 else np.clip((150 - lum) / 24, 0, 1)
        warm = np.clip((r - g * 1.22) / 12, 0, 1)
        if x0 > 1700:                                           # the plant in the bowl hangs before a dark ceiling: only what is green counts
            alpha = np.clip((g - np.maximum(r * 0.97, b * 1.08)) / 6, 0, 1) * soft
        else:
            alpha = np.clip(np.maximum(green * (lum < 150), dark * (1 - warm)), 0, 1) * soft
        alpha = np.clip(gaussian_filter(alpha, 0.6) * 1.5, 0, 1)
        lab, n = label(alpha > 0.35)                            # loose specks are dropped
        big = np.concatenate([[False], np.bincount(lab.ravel(), minlength=n + 1)[1:] > 45])
        alpha *= binary_dilation(big[lab], iterations=2)
    elif key == "gold":                                         # the white dove and its gilt rays before the brown panelling
        alpha = np.clip((lum - 92) / 26, 0, 1) * soft
        alpha = np.clip(gaussian_filter(alpha, 0.5) * 1.4, 0, 1)
    else:                                                       # soft: cloud
        alpha = np.clip(distance_transform_edt(m0) / 9, 0, 1)
    solid = alpha > 0.75                                        # colours of the figure are carried outward under the clear edge, so that no rim of the old ground shows
    if solid.any():
        i = distance_transform_edt(~solid, return_distances=False, return_indices=True)
        rgb = np.where((alpha > 0.75)[..., None], rgb, rgb[i[0], i[1]])
    return np.dstack([rgb, alpha * 255]).clip(0, 255).astype(np.uint8), x0, y0


def card(id, name, group, zr, polys, key="edge", floor=None, conf="", note="", kind="thing", **kw):
    a, x0, y0 = cut(polys, key)
    Image.fromarray(a, "RGBA").save(T / f"c_{id}.png", optimize=True)
    scene["cards"].append(dict(id=id, name=name, group=group, file=f"c_{id}.png", box=[x0, y0, x0 + a.shape[1], y0 + a.shape[0]], zr=zr, floor=floor, confidence=conf, note=note, kind=kind, soft=key == "soft", **kw))


for c in CARDS:
    c = dict(c)
    card(c.pop("id"), c.pop("name"), c.pop("group"), c.pop("zr"), c.pop("polys"), **c)
H = {r["id"]: r for r in json.loads((HERE.parent / "heights" / "heights.json").read_text(encoding="utf-8"))["figures"]}
for f in FIGURES:
    p, h = PEOPLE[f["id"]], H[f["id"]]
    zr = p["zr"] if p["zr"] is not None else round(h["distance"] - Z0, 3)
    card(f["id"], f["name"], "Figures", zr, OUTLINES[f["id"]] + EXTRA.get(f["id"], []), floor=p.get("floor"), kind="person", conf={"good": "high"}.get("", "medium" if f["foot"] else "low"), note=f["note"], number=f["no"],
         height=round(h["height"], 2), height_range=[round(v, 2) for v in h["range"]], floor_H=h["floor_H"], body_px=f["body"],
         hidden_body=bool(f["foot"] is None and f["id"] != "virgin") or bool(f.get("ghost")))
# the sky: the colours of the painted one from the horizon up, with long streaks of cloud; a full panorama
sh, sw = 1536, 3072
el_ = np.linspace(90, -90, sh)[:, None] * np.ones((1, sw))
sky = ramp(el_, [(-90, (170, 168, 156)), (-3, (206, 206, 190)), (0, (222, 226, 210)), (12, (215, 219, 201)), (27, (199, 212, 195)), (32, (162, 176, 163)), (39, (103, 126, 120)), (43.5, (51, 79, 82)), (46, (41, 71, 71)), (90, (34, 60, 66))])
cl = noise(sh, sw, 7, 80, seed=95) + 0.7 * noise(sh, sw, 3, 30, seed=96) + 0.45 * noise(sh, sw, 1.2, 9, seed=99)
puff = noise(sh, sw, 16, 34, seed=97) + 0.7 * noise(sh, sw, 7, 11, seed=98) + 0.4 * noise(sh, sw, 2.5, 4, seed=94)
w = np.clip((cl - 0.1) / 2.0, 0, 1) * 0.62 * np.clip(el_ / 6, 0, 1) + np.clip((puff - 1.6) / 1.5, 0, 1) * 0.5 * np.clip((el_ - 14) / 12, 0, 1)
sky = sky * (1 - w[..., None]) + np.array([232, 230, 214]) * w[..., None]
Image.fromarray(sky.clip(0, 255).astype(np.uint8)).save(T / "sky.jpg", quality=82)
scene["observer"] = json.loads((HERE.parent / "heights" / "heights.json").read_text(encoding="utf-8"))["observer"]
im = Image.open(elev.IMAGE).convert("RGB").crop((31, 17, 2970, 4190))
im.resize((1100, int(4173 * 1100 / 2939)), Image.LANCZOS).save(T / "painting.jpg", quality=84)
(HERE / "scene.json").write_text(json.dumps(scene, indent=1, ensure_ascii=False), encoding="utf-8", newline="\n")
print(len(scene["materials"]), "surfaces,", len(scene["cards"]), "cut-outs;", round(sum(f.stat().st_size for f in T.iterdir()) / 1e6, 1), "MB")
