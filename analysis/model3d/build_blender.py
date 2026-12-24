"""Task VII, step 2: the 3D model, built in Blender from the measured data (floor plan, both side views, heights).

    blender -b --factory-startup -P analysis/model3d/build_blender.py

Writes crivelli_model.blend and model.glb. Units: one pavement tile. Axes as in the floor plan: X to the right of the eye's axis, Y = depth Zr from the
first row of tiles, Z = height above the pavement. Every object says what it is, how big it is, where its size comes from and how sure it is (custom
properties; the browser page shows them). "assumed" marks what the painting does not show: plain grey, in the collection "Assumed".
"""
import json
import math
import sys
from pathlib import Path

import bmesh
import bpy
import zstandard
from mathutils import Vector
from mathutils.geometry import tessellate_polygon

HERE = Path(__file__).resolve().parent
A = HERE.parent
scene_d = json.loads((HERE / "scene.json").read_text(encoding="utf-8"))
HOUSE = json.loads((A / "sideview" / "elevation.json").read_text(encoding="utf-8"))
LEFT = json.loads((A / "leftbuilding" / "elevation.json").read_text(encoding="utf-8"))
EH, EL = {e["id"]: e for e in HOUSE["elements"]}, {e["id"]: e for e in LEFT["elements"]}
VX, VY, D, EYE_H, Z0, LEAN = 791.1, 2291.0, 2269.0, 4.19, 5.953, 0.006
SIDE, PLAN, SV, LB, HT = "side view of the house (Task III)", "floor plan (Task II)", "Task III", "side view of the left building (Task V)", "heights (Task VI)"
READ = "read on the painting for this model, with the camera of Task I"

bpy.ops.wm.read_factory_settings(use_empty=True)
GROUPS = {}
for g in ("Ground", "House", "Room", "Left building", "Gate", "Beyond", "Figures", "Light", "Assumed", "Observer"):
    c = bpy.data.collections.new(g)
    bpy.context.scene.collection.children.link(c)
    e = bpy.data.objects.new("group_" + g.replace(" ", "_"), None)
    c.objects.link(e)
    GROUPS[g] = (c, e)


# ---------------------------------------------------------------- materials
MATS = {}


def material(name):
    if name in MATS:
        return MATS[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.55 if "marble" in name or name == "m_jug" else 0.88
    b.inputs["Specular IOR Level"].default_value = 0.25
    if name in ("m_gold", "capital"):
        b.inputs["Metallic"].default_value, b.inputs["Roughness"].default_value = 0.35, 0.45
    f = nt.nodes.new("ShaderNodeTexImage")
    cards = {c["id"]: c for c in scene_d["cards"]}
    file = scene_d["materials"][name]["file"] if name in scene_d["materials"] else cards[name[5:]]["file"]
    f.image = bpy.data.images.load(str(HERE / "textures" / file), check_existing=True)
    nt.links.new(f.outputs["Color"], b.inputs["Base Color"])
    if name.startswith("card_"):
        nt.links.new(f.outputs["Alpha"], b.inputs["Alpha"])
        m.surface_render_method = "BLENDED" if cards[name[5:]].get("soft") else "DITHERED"
        f.extension = "CLIP"
    MATS[name] = m
    return m


def tex_uv(mat, a, b):
    s = scene_d["materials"][mat]
    o = s.get("origin", [0.0, 0.0])
    return ((a - o[0]) / s["size"][0], (b - o[1]) / s["size"][1])


# ---------------------------------------------------------------- a mesh gathered piece by piece
class Mesh:
    def __init__(self):
        self.v, self.f, self.m, self.uv, self.smooth, self.mats = [], [], [], [], [], []

    def mi(self, mat):
        if mat not in self.mats:
            self.mats.append(mat)
        return self.mats.index(mat)

    def face(self, pts, mat, uv=None, smooth=False):
        pts = [Vector(p) for p in pts]
        if uv is None:                              # laid on flat, in tiles, along the main direction of the face
            n = Vector((0, 0, 0))
            for i in range(len(pts)):
                a, b = pts[i], pts[(i + 1) % len(pts)]
                n += Vector(((a.y - b.y) * (a.z + b.z), (a.z - b.z) * (a.x + b.x), (a.x - b.x) * (a.y + b.y)))
            k = max(range(3), key=lambda q: abs(n[q]))
            uv = [tex_uv(mat, *((p.y, p.z) if k == 0 else (p.x, p.z) if k == 1 else (p.x, p.y))) for p in pts]
        i = len(self.v)
        self.v += pts
        self.f.append(tuple(range(i, i + len(pts))))
        self.m.append(self.mi(mat))
        self.uv.append(uv)
        self.smooth.append(smooth)
        return self

    def box(self, x0, x1, y0, y1, z0, z1, mat, **sides):
        """sides: xm, xp, ym, yp, zm, zp = another material for that side, or None to leave it open."""
        P = lambda i, j, k: ((x0, x1)[i], (y0, y1)[j], (z0, z1)[k])      # noqa: E731
        q = dict(xm=[P(0, 1, 0), P(0, 0, 0), P(0, 0, 1), P(0, 1, 1)], xp=[P(1, 0, 0), P(1, 1, 0), P(1, 1, 1), P(1, 0, 1)], ym=[P(0, 0, 0), P(1, 0, 0), P(1, 0, 1), P(0, 0, 1)],
                 yp=[P(1, 1, 0), P(0, 1, 0), P(0, 1, 1), P(1, 1, 1)], zm=[P(0, 1, 0), P(1, 1, 0), P(1, 0, 0), P(0, 0, 0)], zp=[P(0, 0, 1), P(1, 0, 1), P(1, 1, 1), P(0, 1, 1)])
        for s, f in q.items():
            mm = sides.get(s, mat)
            if mm:
                self.face(f, mm)
        return self

    def prism(self, poly, axis, a, b, mat, cap_a=None, cap_b=None, holes=(), side=None, hole_side=None, no_cap=()):
        """A flat shape (with holes) made thick along an axis. Flat coordinates: axis x -> (Y, Z); y -> (X, Z); z -> (X, Y)."""
        P = {"x": lambda p, t: (t, p[0], p[1]), "y": lambda p, t: (p[0], t, p[1]), "z": lambda p, t: (p[0], p[1], t)}[axis]
        rings = [list(poly)] + [list(h) for h in holes]
        flat = [p for r in rings for p in r]
        tris = tessellate_polygon([[Vector((p[0], p[1], 0)) for p in r] for r in rings])
        for t, mm, nm in ((a, cap_a or mat, "a"), (b, cap_b or mat, "b")):
            if nm not in no_cap:
                for tri in tris:
                    self.face([P(flat[i], t) for i in tri], mm)
        for k, r in enumerate(rings):
            mm = (side or mat) if k == 0 else (hole_side or side or mat)
            for p, q in zip(r, r[1:] + r[:1]):
                self.face([P(p, a), P(q, a), P(q, b), P(p, b)], mm(p, q) if callable(mm) else mm)
        return self

    def sweep(self, profile, path, mats, bands=None, caps=True, cap_back=0.0, out=1):
        """A moulding: profile [(p, h)] = how far out, how high, carried along path [(x, y)] with mitred corners. The outside is at the right of the path
        when out = 1, at the left when -1. mats: function of the segment's middle (p, h) -> material. bands: material -> True where the picture fills the band."""
        n = len(path)
        off = []
        for i, (x, y) in enumerate(path):
            dirs = []
            if i > 0:
                dirs.append(Vector((x - path[i - 1][0], y - path[i - 1][1])).normalized())
            if i < n - 1:
                dirs.append(Vector((path[i + 1][0] - x, path[i + 1][1] - y)).normalized())
            ns = [Vector((q.y, -q.x)) * out for q in dirs]
            if len(ns) == 2:
                b = (ns[0] + ns[1])
                off.append(b / (1 + ns[0].dot(ns[1])))
            else:
                off.append(ns[0])
        length = [0.0]
        for i in range(1, n):
            length.append(length[-1] + math.dist(path[i], path[i - 1]))
        V = lambda i, p, h: (path[i][0] + off[i].x * p, path[i][1] + off[i].y * p, h)      # noqa: E731
        for (p0, h0), (p1, h1) in zip(profile[:-1], profile[1:]):
            if abs(p0 - p1) + abs(h0 - h1) < 1e-6:
                continue
            mm = mats((p0 + p1) / 2, (h0 + h1) / 2)
            for i in range(n - 1):
                quad = [V(i, p0, h0), V(i + 1, p0, h0), V(i + 1, p1, h1), V(i, p1, h1)]
                uv = None
                if bands and mm in bands:
                    lo, hi = bands[mm]
                    s = scene_d["materials"][mm]["size"][0]
                    w0, w1 = (h0 - lo) / (hi - lo), (h1 - lo) / (hi - lo)
                    uv = [(length[i] / s, w0), (length[i + 1] / s, w0), (length[i + 1] / s, w1), (length[i] / s, w1)]
                else:
                    sz = scene_d["materials"][mm]["size"]
                    run = abs(h1 - h0) + abs(p1 - p0)
                    uv = [(length[i] / sz[0], h0 / sz[1]), (length[i + 1] / sz[0], h0 / sz[1]), (length[i + 1] / sz[0], (h0 + run) / sz[1]), (length[i] / sz[0], (h0 + run) / sz[1])]
                self.face(quad, mm, uv)
        if caps:
            for i in ((0, n - 1) if caps is True else caps):
                ring = [(p, h) for p, h in profile]
                ring += [(cap_back, ring[-1][1]), (cap_back, ring[0][1])]
                clean = [q for k, q in enumerate(ring) if k == 0 or math.dist(q, ring[k - 1]) > 1e-6]
                mm = mats(0.0, (profile[0][1] + profile[-1][1]) / 2)
                mm = "m_house_grey" if mm.startswith("o_") else mm
                for tri in tessellate_polygon([[Vector((p, h, 0)) for p, h in clean]]):
                    self.face([V(i, *clean[j]) for j in tri], mm)
        return self

    def tube(self, pts, r, mat, n=8, close=True, r1=None):
        pts = [Vector(p) for p in pts]
        rings = []
        for i, p in enumerate(pts):
            t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
            a = t.cross(Vector((0, 0, 1)))
            a = a.normalized() if a.length > 1e-3 else Vector((1, 0, 0))
            b = t.cross(a).normalized()
            rr = r if r1 is None else r + (r1 - r) * i / (len(pts) - 1)
            rings.append([p + (a * math.cos(2 * math.pi * k / n) + b * math.sin(2 * math.pi * k / n)) * rr for k in range(n)])
        for i in range(len(rings) - 1):
            for k in range(n):
                self.face([rings[i][k], rings[i][(k + 1) % n], rings[i + 1][(k + 1) % n], rings[i + 1][k]], mat, smooth=True)
        if close:
            self.face(rings[0], mat)
            self.face(rings[-1], mat)
        return self

    def lathe(self, prof, c, mat, n=28, sx=1.0, mat_fn=None):
        """prof: [(radius, height)] turned round the upright line through c = (x, y)."""
        for (r0, h0), (r1, h1) in zip(prof[:-1], prof[1:]):
            for k in range(n):
                a, b = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n
                pts = [(c[0] + r0 * sx * math.cos(a), c[1] + r0 * math.sin(a), h0), (c[0] + r0 * sx * math.cos(b), c[1] + r0 * math.sin(b), h0),
                       (c[0] + r1 * sx * math.cos(b), c[1] + r1 * math.sin(b), h1), (c[0] + r1 * sx * math.cos(a), c[1] + r1 * math.sin(a), h1)]
                pts = [p for j, p in enumerate(pts) if math.dist(p, pts[j - 1]) > 1e-6]
                if len(pts) > 2:
                    mm = mat_fn((h0 + h1) / 2) if mat_fn else mat
                    s = scene_d["materials"][mm]["size"]
                    uv = [((a if j in (0, 3) else b) * max(r0, r1) / s[0], p[2] / s[1]) for j, p in enumerate(pts)] if len(pts) == 4 else None
                    self.face(pts, mm, uv, smooth=True)
        return self

    def ball(self, c, r, mat, n=16, sz=1.0, dimple=0.0):
        prof = []
        for i in range(n // 2 + 1):
            t = -math.pi / 2 + math.pi * i / (n // 2)
            prof.append((max(0.0, r * math.cos(t)), c[2] + r * sz * math.sin(t) - dimple * r * max(0, math.sin(t)) ** 8))
        return self.lathe(prof, c, mat, n)

    def done(self, name, group, label=None, size="", source="", conf="", note="", assumed=False, **props):
        if assumed:
            group = "Assumed"
        if not self.f:
            return None
        me = bpy.data.meshes.new(name)
        me.from_pydata(self.v, [], self.f)
        for m in self.mats:
            me.materials.append(material(m))
        lay = me.uv_layers.new(name="UVMap")
        k = 0
        for p, uv, mi, sm in zip(me.polygons, self.uv, self.m, self.smooth):
            p.material_index, p.use_smooth = mi, sm
            for q in uv:
                lay.data[k].uv = q
                k += 1
        bm = bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
        bm.to_mesh(me)
        bm.free()
        o = bpy.data.objects.new(name, me)
        GROUPS[group][0].objects.link(o)
        o.parent = GROUPS[group][1]
        if group in ("House", "Room") or (assumed and min(p[0] for p in self.v) > 1.9 and max(p[1] for p in self.v) < 12):
            o["house"] = 1                                      # what leans in the painting together with the house
        for a, b in dict(label=label or name, size=size, source=source, sure=conf, note=note, group=group, assumed=int(assumed), **props).items():
            if b != "" and b is not None:
                o[a] = b
        if (group in ("Left building", "Gate") and "cutout" not in props and "pole" not in name) or (assumed and "house" not in o):
            o["noshadow"] = 1                                   # the painter lets the left building and the gate throw no shadow on the street: it lies in full light
            o.visible_shadow = False
        return o


GREY = "m_assumed"
R = lambda a, b, c, d: [(a, b), (c, b), (c, d), (a, d)]      # noqa: E731    a rectangle
two = lambda v: f"{v:.2f}"      # noqa: E731


def arc(cx, cy, r, a0, a1, n=24):
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def by_dir(prof, light, shade, other, base=None):
    """Mouldings as the painter shows them: upright fillets light, undersides dark, curves in between. base(p, h) can settle a piece beforehand."""
    segs = {}
    for (p0, h0), (p1, h1) in zip(prof[:-1], prof[1:]):
        dp, dh = p1 - p0, abs(h1 - h0)
        segs[round((p0 + p1) / 2, 4), round((h0 + h1) / 2, 4)] = light if dh > 1.8 * abs(dp) or dp < -4 * dh else shade if dp > 1.2 * dh else other
    return lambda p, h: (base(p, h) if base else None) or segs.get((round(p, 4), round(h, 4)), other)


def reveal(top="m_soffit_grey", sides="m_reveal"):
    """The inner faces of an opening: its sides grey, its head darker."""
    return lambda p, q: top if abs(p[1] - q[1]) < 1e-6 and p[1] > 2.6 else sides


# ================================================================ GROUND
Mesh().prism([(-2.84, 0), (2.0, 0), (2.0, 11.2), (3.3, 22.34), (-5.54, 22.34), (-4.2, 15.46), (-4.2, 7.1), (-2.84, 7.1)], "z", -0.2, 0.0, "m_pavement", side=GREY, no_cap="a").done(
    "pavement", "Ground", "Pavement of the street", "tiles 1 x 1; the street is 4.84 wide", PLAN, "high", "The unit of the whole model. The painted joints in the far strip stand 1.0 to 1.25 apart; here they are even.")
Mesh().face([(-4.2, 3.54, 0.002), (-2.80, 3.54, 0.002), (-2.80, 5.19, 0.002), (-4.2, 5.19, 0.002)], "m_pavement").done("pavement_under_stair", "Ground", "Pavement in the opening under the stair", "", PLAN, "medium")
Mesh().prism([(-16, 15.46), (-4.2, 15.46), (-5.54, 22.34), (-16, 22.34)], "z", -0.2, -0.004, GREY).prism([(2.0, 11.2), (16, 11.2), (16, 22.34), (3.3, 22.34)], "z", -0.2, -0.004, GREY).done(
    "pavement_beyond", "Ground", "Cross street, beyond what is seen", source="assumed: the pavement runs on to both sides", assumed=True)
w = 2939 * (Z0 - 0.28) / D
x0 = (31 - VX) * (Z0 - 0.28) / D
m = Mesh().prism([(x0, -0.28), (x0 + w, -0.28), (5.72, 0.0), (-1.995, 0.0)], "z", -0.545, 0.0, "m_ledge", side=lambda p, q: GREY)
m.face([(x0, -0.281, -0.545), (x0 + w, -0.281, -0.545), (x0 + w, -0.281, 0), (x0, -0.281, 0)], "o_ledge_front", [(0, 0), (1, 0), (1, 1), (0, 1)])
m.done("ledge", "Ground", "Ledge with the inscription LIBERTAS ECCLESIASTICA", "0.28 deep, 7.35 long as painted", PLAN, "high", "Its front face is the plane of the picture. Letters and arms are lifted from the painting.")
Mesh().prism([(-9.4, -0.28), (x0, -0.28), (-1.995, 0.0), (-9.4, 0.0)], "z", -0.545, 0.0, GREY).prism([(x0 + w, -0.28), (11.15, -0.28), (11.15, 0.0), (5.72, 0.0)], "z", -0.545, 0.0, GREY).done("ledge_on", "Ground", "Ledge beyond the picture's edges", source="assumed", assumed=True)
sx = [(-6.85, 4.0), (-6.85, 4.0), (-6.85, 4.07)]
for i, (z0, z1, h0, h1, nm) in enumerate(((22.34, 25.62, 0, 0.59, "first"), (25.62, 29.05, 0, 1.07, "second"), (29.05, 31.8, 0, 1.50, "third"))):
    a, b = sx[i]
    Mesh().box(a, b, z0, z1, h0, h1, "m_stone_white", ym="m_stone_grey").done(f"far_step_{i + 1}", "Ground", f"Far steps: {nm} step", f"riser {two(h1 - (0, .59, 1.07)[i])}, tread {two(z1 - z0)}", PLAN, "medium",
                                                                              "Far too deep for steps of this rise: the painter stretched the depth.")
    Mesh().box(-14, a, z0, z1, h0, h1 - 0.003, GREY).box(b, 14, z0, z1, h0, h1 - 0.003, GREY).done(f"far_step_{i + 1}_on", "Ground", "Far steps, beyond what is seen", source="assumed", assumed=True)
m = Mesh()
for a, b, mt in ((31.8, 33.05, "m_stone_white"), (33.05, 45.12, "m_brown_floor"), (45.12, 49.8, "m_stone_white")):
    m.face([(-4.03, a, 1.5), (4.07, a, 1.5), (4.07, b, 1.5), (-4.03, b, 1.5)], mt)
m.done("platform", "Ground", "Platform under the gate", "1.50 above the pavement, 18 deep", PLAN, "medium")
Mesh().box(-14, 14, 31.8, 49.8, -0.2, 1.495, GREY).done("platform_body", "Ground", "Platform beside the passage", source="assumed", assumed=True)
Mesh().face([(-4.4, 49.8, 1.5), (4.4, 49.8, 1.5), (12.2, 148.7, 1.5), (-12.2, 148.7, 1.5)], "m_earth").done("ground_behind", "Ground", "Ground behind the gate", "99 deep on level ground", PLAN, "low",
                                                                                                     "Assumed level with the platform. The painting does not settle this; the figures on it come out 1.5 to 1.65 times as tall as the observer.")
Mesh().face([(-11.1, 49.8, 1.5), (-10.0, 49.8, 1.5), (-27.6, 148.7, 1.5), (-30.8, 148.7, 1.5)], "m_earth").done("ground_behind_left", "Ground", "Ground behind the side arch", source=PLAN, conf="low")
Mesh().face([(-34, 49.8, 1.44), (26, 49.8, 1.44), (26, 150, 1.44), (-34, 150, 1.44)], GREY).done("ground_behind_on", "Ground", "Ground beyond what is seen", source="assumed", assumed=True)

# ================================================================ HOUSE
WIN, WINF, DOOR, DOORF = R(1.49, 2.31, 2.33, 5.239), R(0.99, 2.31, 2.83, 5.559), R(7.15, 0.13, 8.24, 5.3), R(6.29, 0.0, 8.87, 5.55)
Mesh().prism(R(0.45, 0, 11.2, 5.696), "x", 2.0, 2.45, "m_cream", cap_a="m_ashlar_house", cap_b=GREY, side=GREY, holes=[WIN, DOOR], hole_side=reveal()).done(
    "house_street_wall", "House", "House: street wall, ground storey", "11.20 long, 5.70 high", SIDE, "high", "35 courses of ashlar at their measured heights. In the painting the wall leans by 0.34 degrees; here it stands upright.")
Mesh().box(2.0, 2.75, 0, 0.45, 0, 5.81, "m_cream", xm="m_ashlar_house", ym="m_orange", xp=GREY, yp=GREY).done("house_front_left", "House", "House: front wall left of the doorway", "0.75 wide, 0.45 thick", PLAN, "high")
m = Mesh().box(4.99, 5.72, 0, 0.45, 0, 5.81, GREY, ym="m_orange", xm=None)
m.face([(4.99, 0, 0.1), (4.99, 0.45, 0.1), (4.99, 0.45, 5.81), (4.99, 0, 5.81)], "o_jamb", [(0, 0), (1, 0), (1, 1), (0, 1)])
m.done("house_front_right", "House", "House: front wall right of the doorway", "seen to the picture's edge", PLAN, "high", "The carved reveal is straightened from the painting.")
Mesh().box(5.72, 11.15, 0, 0.45, 0, 5.81, GREY).box(10.7, 11.15, 0.45, 11.2, 0, 16.7, GREY).box(2.46, 11.15, 10.75, 11.19, 0, 16.7, GREY).box(2.45, 10.7, 7.42, 7.6, 0.0, 6.4, GREY).done(
    "house_body", "House", "House: right side, far end and inner walls", source="assumed: how far the house goes is not shown", assumed=True)
Mesh().prism(WINF, "x", 1.985, 2.0, "m_stone_white", holes=[WIN], hole_side=reveal()).done("window_frame", "House", "Street window: stone frame", "1.84 x 3.25, opening 0.84 x 2.93", SIDE, "high")
Mesh().prism(DOORF, "x", 1.985, 2.0, "m_stone_white", holes=[DOOR], hole_side=reveal()).done("door_frame", "House", "Street door: stone frame", "2.58 x 5.55, opening 1.09 x 5.17", SIDE, "medium")
Mesh().box(2.44, 2.46, 7.62, 8.4, 0.0, 5.4, "m_dark").done("door_dark", "House", "Street door: what lies behind is not shown", source="assumed", assumed=True)
Mesh().box(1.98, 2.0, 0.505, 6.29, 0, 0.391, "m_stone_beige").box(1.98, 2.0, 8.87, 9.88, 0, 0.391, "m_stone_beige").done("plinth_course", "House", "House: plinth course", "0.39 high", SIDE, "high")
m = Mesh().box(1.613, 2.0, 0.856, 2.95, 2.258, 2.31, "m_stone_white").prism([tuple(p) for p in EH["win_ovolo"]["zh"]], "x", 1.66, 2.0, "m_stone_grey")
m.box(1.704, 2.0, 1.01, 3.12, 2.058, 2.154, "m_brown_slab").box(1.8, 2.0, 1.01, 2.82, 1.937, 2.058, "m_brown_slab")
m.done("window_sill", "House", "Street window: sill", "2.09 long, 0.39 out", SIDE, "high")
m = Mesh()
GX, UP, LV = 1.705, [1.245, 1.758, 2.173, 2.479, 2.693], [5.11, 4.797, 4.478, 4.168, 3.853, 3.55, 3.234, 2.936, 2.625]
for h in LV:
    m.tube([(2.0, UP[0], h), (GX, UP[0], h), (GX, UP[-1], h), (2.0, UP[-1], h)], 0.021, "m_iron", 6)
for z in UP:
    m.tube([(GX, z, 2.31), (GX, z, 5.42), (GX + 0.03, z, 5.434), (2.0, z, 5.434)], 0.024, "m_iron", 6)
    for h in LV:
        m.ball((GX, z, h), 0.042, "m_iron", 8)
m.done("window_grille", "House", "Street window: iron grille", "5 uprights, 9 bars 0.31 apart, 0.30 out", SIDE, "high")
hh = [p[1] for p in EH["jar"]["zh"]]
m = Mesh().lathe([(0.0, 2.31), (0.131, 2.31), (0.131, 2.46), (0.145, 2.504), (0.145, 2.735), (0.146, 2.7351), (0.146, 2.788), (0.145, 2.7881), (0.145, 2.839), (0.135, 2.86), (0.135, 2.929), (0.14, 2.975), (0.12, 2.975), (0.12, 2.94), (0, 2.94)], (1.93, 1.78), "m_bowl",
                 mat_fn=lambda h: "m_gold" if 2.735 < h < 2.788 else "m_pink_plinth" if h < 2.46 else "m_bowl")
m.tube([(1.93, 1.78, 2.94), (1.93, 1.78, 3.2)], 0.02, "m_wood", 6)
m.done("window_jar", "House", "Jar with a plant in the street window", "0.67 high", SIDE, "medium")

# the entablature, the parapet and the roof cornice: sections of Task III; the bed moulding under the small frieze runs along the street only
SEC = [tuple(p) for p in HOUSE["section"]]
ENT = [p for p in SEC if 5.69 < p[1] <= 7.151 and p != (0.0, 5.696)][:]
ENT = [q for q in ENT if not (q[0] == 0.05 and q[1] == 7.15)] + [(0.0, 7.15)]
BANDS = dict(o_frieze_small=(5.824, 6.008), o_eggs_low=(6.036, 6.113), o_frieze_main=(6.349, 6.917), o_eggs_high=(6.946, 7.0191))


def ent_mat(p, h):
    if 5.824 < h < 6.008 and p < 0.15:
        return "o_frieze_small"
    if 6.036 < h < 6.113 and p < 0.31:
        return "o_eggs_low"
    if 6.35 < h < 6.917 and p < 0.04:
        return "o_frieze_main"
    if 6.9475 < h < 7.0191 and p < 0.221 and p > 0.1:
        return "o_eggs_high"
    if h > 7.06 and p > 0.3:
        return "m_brown_slab"
    return "m_house_grey"


path_seen, path_on = [(2.0, 11.2), (2.0, 0.0), (5.72, 0.0)], [(5.72, 0.0), (11.15, 0.0)]
LOW, ENT = [q for q in ENT if q[1] <= 5.824], [(0.0, 5.824)] + [q for q in ENT if q[1] >= 5.824]
ent_low = by_dir(LOW, "m_house_light", "m_house_dark", "m_house_grey")
ent_up = by_dir(ENT, "m_house_light", "m_house_dark", "m_house_grey", lambda p, h: "m_lintel" if h < 5.83 else next((v for v in [ent_mat(p, h)] if v != "m_house_grey"), None))
Mesh().sweep(LOW, [(2.0, 11.2), (2.0, 0.2)], ent_low, caps=True).sweep(ENT, path_seen, ent_up, BANDS, caps=(0,)).done("entablature", "House", "House: entablature", "1.45 high, 0.68 out at the slab", SIDE, "high",
                                                                          "The section measured on the street side. Above the bed moulding, which the painter ends 0.2 short of the corner, it is carried round to the front. The carved friezes are taken from the front, where they are painted square-on, and repeated along the street.")
Mesh().sweep(ENT, path_on, lambda p, h: GREY, caps=(1,)).done("entablature_on", "House", "Entablature beyond the picture's edge", source="assumed", assumed=True)
Mesh().box(2.002, 5.72, 0.002, 0.45, 5.81, 7.15, "m_lintel", yp=GREY).box(2.002, 2.45, 0.45, 11.2, 5.696, 8.15, "m_cream", xp=GREY, yp=GREY).done("entablature_core", "House", "Lintel over the doorway", "the doorway is 2.24 wide, 5.81 high", PLAN, "high")
Mesh().box(2.45, 10.7, 0.45, 11.2, 6.42, 7.15, GREY).box(5.72, 11.15, 0, 0.45, 5.81, 7.15, GREY).done("floor_between", "House", "Between the room and the loggia", source="assumed", assumed=True)
PAR = [(0.05, 7.15), (0.05, 8.065), (0.13, 8.07), (0.14, 8.08), (0.27, 8.084), (0.335, 8.09), (0.345, 8.15), (0.0, 8.15)]
Mesh().sweep(PAR, path_seen, by_dir(PAR, "m_house_light", "m_house_dark", "m_house_grey", lambda p, h: "m_house_grey" if h < 8.06 else None), caps=(0,)).box(2.0, 5.72, 0.0, 0.29, 7.15, 8.15, "m_house_grey", yp=GREY).done("parapet_house", "House", "Loggia: parapet with its coping", "1.00 high, coping 0.35 out", SIDE, "high")
Mesh().sweep(PAR, path_on, lambda p, h: GREY, caps=(1,)).done("parapet_on", "House", "Parapet beyond the picture's edge", source="assumed", assumed=True)
m = Mesh()
for a, b in ((2.42, 3.62), (4.045, 5.28)):
    m.face([(a, -0.056, 7.35), (b, -0.056, 7.35), (b, -0.056, 8.04), (a, -0.056, 8.04)], "o_putti", [(0, 0), (1, 0), (1, 1), (0, 1)] if a > 4 else [(1, 0), (0, 0), (0, 1), (1, 1)])
m.face([(1.944, 1.0, 7.35), (1.944, 0.28, 7.35), (1.944, 0.28, 8.04), (1.944, 1.0, 8.04)], "o_putti", [(0, 0), (0.7, 0), (0.7, 1), (0, 1)])
for a, b in ((2.08, 2.29), (3.78, 3.96), (5.41, 5.6)):
    m.face([(a, -0.056, 7.4), (b, -0.056, 7.4), (b, -0.056, 8.0), (a, -0.056, 8.0)], "m_marble_brown")
m.done("parapet_panels", "House", "Loggia: panels of the parapet", "", READ, "medium", "Terracotta reliefs with children, marble in the pedestals. Behind the carpet and the peacock the relief is repeated from the part that shows.")

# pilasters
m = Mesh()
for i, (x, sh) in enumerate(((2.08, "o_shaft_left"), (5.07, "o_shaft_right"))):
    base = [(0.135, 0.0), (0.135, 0.095), (0.115, 0.1), (0.115, 0.13), (0.095, 0.15), (0.1, 0.166), (0.1, 0.19), (0.115, 0.22), (0.093, 0.245), (0.093, 0.277), (0.088, 0.33)]
    m.box(x, x + 0.57, -0.088, 0.0, 0.33, 5.11, "m_shaft_grey", ym=None)
    m.face([(x, -0.088, 0.33), (x + 0.57, -0.088, 0.33), (x + 0.57, -0.088, 5.11), (x, -0.088, 5.11)], sh, [(0, 0), (1, 0), (1, 1), (0, 1)])
    m.sweep([(p - 0.045, h) for p, h in base] + [(0.0, 0.34)], [(x, 0.0), (x, -0.045), (x + 0.57, -0.045), (x + 0.57, 0.0)], lambda p, h: "m_shaft_grey", caps=False)
    m.box(x - 0.02, x + 0.59, -0.10, 0.0, 5.11, 5.15, "m_shaft_grey")
    m.box(x + 0.05, x + 0.52, -0.12, 0.0, 5.15, 5.80, "m_gold")
m.done("pilasters", "House", "Pilasters of the doorway", "0.57 wide, 0.09 proud, 5.11 to the capital", PLAN, "high", "Shafts with candelabra ornament and Crivelli's signature, lifted from the painting.")

# loggia
m, imp = Mesh(), Mesh()
for a, b in ((1.97, 2.37), (3.66, 4.07), (5.36, 5.76)):
    m.box(a, b, 0.0, 0.29, 8.15, 9.84, "m_cream", ym="m_orange")
    w = b - a
    m.prism(R(a + 0.02, 8.2, b - 0.02, 9.8), "y", -0.012, 0.0, "m_orange", holes=[R(a + 0.27 * w, 8.3, b - 0.27 * w, 9.68)])
    m.face([(a + 0.27 * w, -0.004, 8.3), (b - 0.27 * w, -0.004, 8.3), (b - 0.27 * w, -0.004, 9.68), (a + 0.27 * w, -0.004, 9.68)], "m_marble_brown")
    ring = [(a, 0.0), (b, 0.0), (b, 0.29), (a, 0.29), (a, 0.0)]
    imp.sweep([(0.0, 9.84), (0.035, 9.845), (0.035, 9.87), (0.05, 9.89), (0.1, 9.93), (0.11, 9.95), (0.11, 10.04), (0.0, 10.04)], ring[:1] + ring[1:], lambda p, h: "m_house_grey", caps=False)
    imp.box(a, b, 0.0, 0.29, 9.84, 10.04, "m_house_grey")
m.box(1.97, 2.27, 1.27, 1.52, 8.15, 9.95, "m_cream", ym="m_orange")
m.face([(2.075, 1.266, 8.3), (2.26, 1.266, 8.3), (2.26, 1.266, 9.80), (2.075, 1.266, 9.80)], "m_marble_brown").face([(2.05, 1.268, 8.27), (2.27, 1.268, 8.27), (2.27, 1.268, 9.83), (2.05, 1.268, 9.83)], "m_lintel")
imp.sweep([(0.0, 9.95), (0.05, 9.96), (0.1, 10.0), (0.12, 10.02), (0.12, 10.06), (0.0, 10.06)], [(1.97, 1.52), (1.97, 1.27), (2.27, 1.27), (2.27, 1.52)], lambda p, h: "m_house_grey", caps=False)
imp.box(1.97, 2.27, 1.27, 1.52, 9.95, 10.06, "m_house_grey")
m.done("loggia_piers", "House", "Loggia: piers", "0.40 x 0.29, 1.69 from middle to middle", PLAN, "high")
imp.done("loggia_imposts", "House", "Loggia: imposts of the piers", "top at 10.04", SIDE, "medium")
CUT = lambda z: 10.156 + 1.0022 * z      # noqa: E731    the picture's top edge on the street wall
outer, inner = arc(0.78, 10.40, 0.74, 0, 75.9, 20), arc(0.78, 10.40, 0.49, 0, 95.8, 24)
JOINTS = (0.0, 22.0, 41.5, 57.0, 73.0, 88.5)                    # joints of the arch stones, read on its underside
m = Mesh().prism([(1.27, 10.06), (1.52, 10.06)] + outer + inner[::-1], "x", 1.965, 2.27, "m_stone_white", side="m_reveal_dark").prism([(0, 10.04), (0.29, 10.04), (0.29, CUT(0.29)), (0, CUT(0))], "x", 1.965, 2.27, "m_stone_white")
m.prism([(1.52, 10.40)] + outer + [(1.52, CUT(1.52))], "x", 1.985, 2.26, "m_cream", cap_a="m_ashlar_house_up", side=GREY)
for t in JOINTS:
    p, q = [(0.78 + 0.488 * math.cos(math.radians(u)), 10.40 + 0.488 * math.sin(math.radians(u))) for u in (t - 0.6, t + 0.6)]
    m.face([(1.966, *p), (2.27, *p), (2.27, *q), (1.966, *q)], "m_dark")
    p, q = [(0.78 + r * math.cos(math.radians(t)), 10.40 + r * math.sin(math.radians(t))) for r in (0.49, 0.74)]
    if t < 75:
        m.tube([(1.964, *p), (1.964, *q)], 0.004, "m_soffit_grey", 4)
m.done("loggia_side_arch", "House", "Loggia: arch toward the street, as far as it is painted", "opening 0.98 wide", SIDE, "medium", "Its dark underside with the joints of the arch stones is what shows through the opening.")
Mesh().prism([(0, CUT(0)), (0.29, CUT(0.29)), (0.29, 10.40)] + arc(0.78, 10.40, 0.49, 180, 95.8, 14)[1:] + [(4.584, 14.75), (0, 14.75)], "x", 1.98, 2.26, GREY).done(
    "upper_wall_near", "House", "House: upper street wall above the picture's edge", source="assumed", assumed=True)
TOP = CUT(0.0)
m = Mesh()
for a, b in ((1.97, 2.37), (3.66, 4.07), (5.36, 5.76)):         # over each impost: a grey arch band, brick, a grey arch band; the inner side of each arch is white
    m.box(a, a + 0.115, -0.002, 0.28, 10.04, TOP, "m_stone_grey", xm="m_stone_white", zp=GREY).box(a + 0.115, b - 0.12, 0.0, 0.28, 10.04, TOP, "m_orange", zp=GREY).box(b - 0.12, b, -0.002, 0.28, 10.04, TOP, "m_stone_grey", zp=GREY)
    m.box(a + 0.115, b - 0.12, -0.001, 0.0, 10.095, 10.101, "m_stone_white").box((a + b) / 2 - 0.004, (a + b) / 2 + 0.004, -0.001, 0.0, 10.101, TOP, "m_stone_white")
m.done("arch_springings", "House", "Loggia: springing of the front arches", "0.12 of it seen, up to the picture's edge", READ, "medium")
Mesh().prism([(1.97, TOP), (2.37, TOP), (2.37, 10.40)] + arc(3.015, 10.40, 0.645, 180, 0, 20)[1:] + [(3.66, TOP), (4.07, TOP), (4.07, 10.40)] + arc(4.715, 10.40, 0.645, 180, 0, 20)[1:] +
             [(5.36, TOP), (5.76, TOP), (5.76, 8.15), (11.15, 8.15), (11.15, 14.75), (1.97, 14.75)], "y", 0.0, 0.28, GREY).done(
    "upper_front", "House", "House: front above the loggia", source="assumed: only the springing of the arches is painted", assumed=True)
W1, W2 = R(2.75, 9.0, 5.15, 12.7), R(6.31, 9.0, 9.23, 12.68)
Mesh().prism([(1.52, 8.15), (11.2, 8.15), (11.2, 14.75), (4.584, 14.75), (1.52, 11.68)], "x", 2.0, 2.45, "m_cream", cap_a="m_ashlar_house_up", cap_b=GREY, side=GREY, holes=[W1, W2], hole_side="m_reveal_brown").done(
    "upper_street_wall", "House", "House: street wall, upper storey", "6.60 high", SIDE, "medium")
Mesh().prism(W1, "x", 2.06, 2.43, "m_stone_white", holes=[R(3.61, 9.134, 4.56, 11.81)], hole_side=reveal()).prism(W2, "x", 2.06, 2.43, "m_stone_white", holes=[R(7.44, 9.134, 8.63, 11.81)], hole_side=reveal()).done(
    "upper_windows", "House", "Upper windows: frames", "2.40 and 2.92 wide, openings 0.95 and 1.19", SIDE, "medium", "The far window is 1.2 times as wide as the near one: painted so.")
Mesh().box(2.44, 2.46, 2.7, 9.3, 8.9, 12.8, "m_dark").done("upper_windows_dark", "House", "Upper windows: dark inside", source="assumed", assumed=True)
m = Mesh().tube([(1.72, 1.71, 9.89), (1.72, 11.18, 9.97)], 0.045, "m_bamboo", 8)
for z in (2.43, 5.87, 9.64):
    m.tube([(2.0, z, 9.93), (1.66, z, 9.86), (1.66, z, 9.99)], 0.014, "m_iron", 6).tube([(2.0, z, 9.70), (1.72, z, 9.87)], 0.012, "m_iron", 6)
m.done("street_pole", "House", "Long pole along the street wall", "9.47 long, 0.28 out, on three brackets", SIDE, "high")
m = Mesh().tube([(1.35, -0.2, 9.47), (5.76, -0.2, 9.47)], 0.034, "m_bamboo", 8)
for x in (2.1, 3.83, 5.55):
    m.tube([(x + 0.05, 0.0, 9.62), (x + 0.03, -0.12, 9.60), (x, -0.2, 9.43), (x - 0.03, -0.24, 9.47)], 0.014, "m_iron", 6)
m.done("front_pole", "House", "Pole across the loggia", "on iron hooks, 0.20 in front of the piers", PLAN, "medium")
ROOF = [p for k, p in enumerate(SEC) if p[1] >= 14.75 and SEC.index(p) == k]
rm = by_dir(ROOF, "m_fillet_grey", "m_soffit_grey", "m_stone_beige")
m, mo = Mesh(), Mesh()
START = lambda h: 4.55 if h < 14.98 else 4.82 if h < 15.72 else 5.55 if h < 15.80 else 5.61      # noqa: E731    where the picture's top edge cuts each member
runs = {}
for p, q in zip(ROOF[:-1], ROOF[1:]):
    runs.setdefault(START((p[1] + q[1]) / 2), []).append([p, q])
for y0, segs in runs.items():
    for seg in segs:
        m.sweep(seg, [(2.0, 11.2), (2.0, y0)], rm, caps=False)
        mo.sweep(seg, [(2.0, y0), (2.0, 0.0), (11.15, 0.0)], lambda p, h: GREY, caps=False)
m.sweep(ROOF, [(2.0, 11.2), (2.0, 11.19)], rm, caps=(0,))
m.done("roof_cornice", "House", "House: roof cornice", "2.03 high, 0.95 out", SIDE, "medium", "Painted from 4.6 to 5.6 tiles behind the front on, where the picture's top edge cuts its members.")
mo.box(2.0, 11.15, 0.0, 11.2, 16.7, 16.78, GREY).box(2.002, 2.45, 0.0, 11.2, 14.75, 16.7, GREY).box(2.45, 11.15, 0.0, 0.45, 14.75, 16.7, GREY).done("roof_cornice_on", "House", "Roof cornice above the picture's edge, and roof", source="assumed", assumed=True)
# inside the loggia
m = Mesh()
m.face([(3.6, 3.64, 7.25), (7.31, 3.64, 7.25), (7.31, 3.64, 11.39), (3.6, 3.64, 11.39)], "m_wall_blue_grey")
m.face([(7.31, 0.29, 7.25), (7.31, 3.64, 7.25), (7.31, 3.64, 11.39), (7.31, 0.29, 11.39)], "m_stone_grey")
m.done("loggia_walls", "House", "Loggia: back and right wall", "3.35 deep as drawn", PLAN, "low", "5.0 deep if its coffers are meant as squares.")
SPLIT = 3.97 - 0.015 + 0.845                                    # a line between two coffers, behind the middle pier: left of it the painter changes the two colours over
m = Mesh()
for poly, sh in (([(2.75, 1.2), (SPLIT, 1.2), (SPLIT, 3.64), (3.7, 3.64)], 0.5), ([(SPLIT, 1.2), (7.31, 1.2), (7.31, 3.64), (SPLIT, 3.64)], 0.0)):
    m.face([(x, y, 11.39) for x, y in poly], "m_coffers_loggia", [(tex_uv("m_coffers_loggia", x, y)[0] + sh, tex_uv("m_coffers_loggia", x, y)[1]) for x, y in poly])
m.done("loggia_ceiling", "House", "Loggia: coffered ceiling", "coffers 0.84 wide, 0.50 deep on average", PLAN, "low",
       "Pink and blue-green fields with flowers, drawn after the painted ones, with the break in their alternation behind the middle pier. The painted coffers shrink faster than perspective allows; here they are even.")
Mesh().face([(2.27, 0.29, 11.40), (7.31, 0.29, 11.40), (7.31, 3.64, 11.40), (2.27, 3.64, 11.40)], GREY).face([(2.27, 3.65, 7.25), (3.6, 3.65, 7.25), (3.6, 3.65, 11.39), (2.27, 3.65, 11.39)], GREY).face(
    [(2.27, 0.29, 7.24), (7.31, 0.29, 7.24), (7.31, 3.65, 7.24), (2.27, 3.65, 7.24)], GREY).done("loggia_rest", "House", "Loggia: floor, hidden wall and hidden ceiling", source="assumed", assumed=True)


def cage(m, x0, x1, y0, y1, z0, z1, rails, nx, ny, r=0.008, t=0.03, mat="m_bamboo"):
    for z in rails:
        for a in ((x0, y0, x1, y0), (x0, y1, x1, y1), (x0, y0, x0, y1), (x1, y0, x1, y1)):
            m.box(min(a[0], a[2]) - t / 2, max(a[0], a[2]) + t / 2, min(a[1], a[3]) - t / 2, max(a[1], a[3]) + t / 2, z - t / 2, z + t / 2, mat)
    for i in range(nx + 1):
        for y in (y0, y1):
            m.tube([(x0 + (x1 - x0) * i / nx, y, z0), (x0 + (x1 - x0) * i / nx, y, z1)], r if 0 < i < nx else r * 1.7, mat, 5)
    for j in range(1, ny):
        for x in (x0, x1):
            m.tube([(x, y0 + (y1 - y0) * j / ny, z0), (x, y0 + (y1 - y0) * j / ny, z1)], r, mat, 5)
        m.tube([(x0, y0 + (y1 - y0) * j / ny, z0), (x1, y0 + (y1 - y0) * j / ny, z0)], r, mat, 5)


m = Mesh()
cage(m, 2.14, 2.64, -0.2, 0.1, 8.79, 9.17, (8.79, 8.98, 9.17), 7, 5, mat="m_cane")
m.tube([(2.36, -0.05, 9.17), (2.33, -0.2, 9.46)], 0.006, "m_bamboo", 4)
m.done("cage", "House", "Bird cage on the pole", "0.50 x 0.30 x 0.38", READ, "medium", "The goldfinch inside is left out.")
m = Mesh()
el = [(1.955, 1.818 + 0.39 * math.cos(t * math.pi / 14), 6.605 + 0.287 * math.sin(t * math.pi / 14)) for t in range(29)]
for a, b in zip(el[:-1], el[1:]):
    k = 0.193 / 0.39, 0.193 / 0.287
    ia, ib = ((a[0], 1.818 + (a[1] - 1.818) * k[0], 6.605 + (a[2] - 6.605) * k[1]), (b[0], 1.818 + (b[1] - 1.818) * k[0], 6.605 + (b[2] - 6.605) * k[1]))
    m.face([a, b, ib, ia], "m_gold").face([ia, ib, (1.953, 1.818, 6.605)], "m_dark") if False else None
    m.face([a, b, ib, ia], "m_gold")
    m.face([ia, ib, (1.956, 1.818, 6.605)], "m_dark")
m.done("ray_hole", "House", "Gilded hole for the golden ray", "0.39 across, centre 1.82 from the front, 6.60 up", SIDE, "high")

# ================================================================ THE VIRGIN'S ROOM
Mesh().box(2.75, 4.99, 0.0, 0.45, 0.0, 0.095, "m_marble_veined", ym="m_orange").done("sill", "Room", "Marble sill of the doorway", "0.095 high", PLAN, "high")
Mesh().face([(3.75, 0.45, 0.094), (5.02, 0.45, 0.094), (7.48, 3.63, 0.094), (3.75, 3.63, 0.094)], "m_brown_floor").done("room_floor", "Room", "Floor of the Virgin's room", "the room is 6.95 deep", PLAN, "medium", "Only edges of it show beside the mantle and the desk.")
Mesh().face([(2.45, 0.45, 0.086), (10.7, 0.45, 0.086), (10.7, 7.42, 0.086), (2.45, 7.42, 0.086)], GREY).face([(2.45, 0.45, 6.312), (10.7, 0.45, 6.312), (10.7, 7.4, 6.312), (2.45, 7.4, 6.312)], GREY).done("room_rest", "Room", "Floor and ceiling of the room, hidden parts", source="assumed", assumed=True)
Mesh().face([(3.79, 0.46, 0.097), (5.0, 0.46, 0.097), (7.04, 3.1, 0.097), (3.79, 3.1, 0.097)], "m_carpet_room").done("room_carpet", "Room", "Carpet on the floor", "2.65 deep", PLAN, "medium", "Only edges of it show beside the mantle; the pattern is drawn in their manner.")
Mesh().face([(6.1, 7.4, 0.095), (10.5, 7.4, 0.095), (10.5, 7.4, 6.3), (6.1, 7.4, 6.3)], "m_wood_panel").done("room_back_wall", "Room", "Back wall: wooden panelling", "7.40 deep, 6.2 high", PLAN, "medium",
                                                                                                         "4.2 if the ceiling is level with the lintel: the painting supports both.")
m = Mesh()
for nm in ("o_cherubs", "o_green_leaves"):
    s = scene_d["materials"][nm]
    a, b = s["H"]
    p = 0.04 if nm == "o_cherubs" else 0.10
    m.box(6.1, 10.5, 7.4 - p, 7.4, a, b, "m_wood", ym=None)
    m.face([(6.1, 7.4 - p, a), (10.5, 7.4 - p, a), (10.5, 7.4 - p, b), (6.1, 7.4 - p, b)], nm, [(0, 0), (4.4 / s["size"][0], 0), (4.4 / s["size"][0], 1), (0, 1)])
m.done("room_frieze", "Room", "Frieze with cherubs and garlands", "", READ, "medium")
Mesh().face([(2.45, 7.405, 0.095), (6.1, 7.405, 0.095), (6.1, 7.405, 6.3), (2.45, 7.405, 6.3)], GREY).face([(10.5, 7.405, 0.095), (10.7, 7.405, 0.095), (10.7, 7.405, 6.3), (10.5, 7.405, 6.3)], GREY).done("room_back_rest", "Room", "Back wall, hidden parts", source="assumed", assumed=True)
Mesh().face([(3.8, 2.4, 6.3), (6.6, 2.4, 6.3), (10.5, 7.4, 6.3), (6.1, 7.4, 6.3)], "m_coffer_room").done("room_ceiling", "Room", "Coffered ceiling of the room", "coffers 1.19 x 1.60, 6.30 up", PLAN, "low", "5.8 if it is level with the lintel.")
Mesh().prism([(2.95, 0.2), (2.95, 2.30), (3.72, 1.63), (3.72, 0.2)], "y", 0.5, 1.45, "m_wood", cap_a="o_desk").prism(R(2.95, 0.095, 3.79, 0.2), "y", 0.5, 1.48, "m_wood", cap_a="o_desk").done(
    "desk", "Room", "Reading desk with a niche for books", "0.63 of it seen, 0.95 deep", PLAN, "medium", "Its front is taken from the painting. Its left end is hidden behind the jamb.")
bh = scene_d["materials"]["o_bed_front"]
XB = 7.45                                                       # how far to the right the doorway lets one see the front of the bed
m = Mesh().box(4.38, XB, 3.63, 7.35, 0.095, bh["H"][0], "m_wood_h", zp=None, yp=GREY, xm=GREY, xp=GREY)
m.face([(4.38, 3.625, bh["H"][0]), (XB, 3.625, bh["H"][0]), (XB, 3.625, 2.79), (4.38, 3.625, 2.79)], "o_bed_front", [(0, 0), ((XB - 4.38) / bh["size"][0], 0), ((XB - 4.38) / bh["size"][0], 1), (0, 1)])
m.face([(4.38, 3.625, 2.79), (XB, 3.625, 2.79), (10.4, 7.4, 2.79), (6.05, 7.4, 2.79)], "o_bed_top")
m.done("bed", "Room", "Bed", "3.77 deep, 2.69 above the floor", PLAN, "medium", "Both ends are hidden. The front of its cover is taken from the painting; the gilt sprays on top are drawn after the painted ones.")
Mesh().box(4.38, 9.6, 3.64, 7.35, bh["H"][0], 2.78, GREY).box(XB, 9.6, 3.64, 7.35, 0.095, bh["H"][0], GREY).done("bed_rest", "Room", "Bed, hidden parts", source="assumed", assumed=True)
lv = lambda x, y, h: ((x - VX) * D * (EYE_H - h) / (y - VY) / D + LEAN * h, D * (EYE_H - h) / (y - VY) - Z0, h)      # noqa: E731    a pixel on the level h
p, q = lv(2010, 2528, 2.796), lv(2472, 2625, 2.796)
Mesh().face([(p[0], 7.38, 2.796), (10.4, 7.38, 2.796), (XB, 3.62, 2.796), (q[0], 3.62, 2.796)], "o_linen").face([(q[0], 3.615, 1.94), (XB, 3.615, 1.94), (XB, 3.615, 2.796), (q[0], 3.615, 2.796)], "o_linen").done("sheet", "Room", "White sheet on the bed", "", READ, "medium")
m = Mesh().box(5.73, 10.3, 6.56, 7.4, 4.32, 4.38, "m_wood")
for x in (6.36, 8.42):
    m.prism([(6.62, 4.32), (6.66, 4.20), (6.9, 4.12), (7.0, 3.95), (7.38, 3.93), (7.38, 4.32)], "x", x - 0.07, x + 0.07, "m_wood")
m.done("shelf", "Room", "Wall shelf", "4.38 up, 0.84 deep", PLAN, "medium")
Mesh().tube([(3.9, 3.3, 6.17), (7.4, 3.3, 6.17)], 0.013, "m_iron", 8).done("curtain_rod", "Room", "Curtain rod", "", READ, "medium")

# ================================================================ LEFT BUILDING
BX, SX, FAR = -2.84, -4.2, 15.46
stair = [tuple(p) for p in EL["stair_outline"]["zh"]]
zr_steps = {k: (min(p[0] for p in EL[f"slab_{k}"]["zh"]), max(p[0] for p in EL[f"slab_{k}"]["zh"]), min(p[1] for p in EL[f"slab_{k}"]["zh"]), max(p[1] for p in EL[f"slab_{k}"]["zh"])) for k in "ABCDEFGH"}
head = [tuple(p) for p in EL["under_head"]["zh"]]
cz, r_ = 4.365, 1.08
crown = max(h for z, h in head)
ch = crown - r_
a0 = math.degrees(math.asin((1.9 - ch) / r_))
hole = [(3.54, 0.0), (3.54, 1.9)] + arc(cz, ch, r_, 180 - a0, a0, 16)[1:-1] + [(5.19, 1.9), (5.19, 0.0)]
up_ = stair if stair[0][0] > stair[-1][0] else stair[::-1]          # from the landing's far end down to the picture's edge
body_poly = [(2.525, 0.0)] + hole + [(7.10, 0.0)] + [p for p in up_ if p[0] > 2.53] + [(2.525, up_[-1][1])]
winL = R(5.73, 2.98, 6.33, 3.47)
Mesh().prism(body_poly, "x", SX, BX, "m_brick_left", holes=[winL], hole_side="m_stone_beige").done("stair_block", "Left building", "Brick stair block", "4.58 long as seen, landing at 4.98", LB, "high",
                                                                                                "47 courses at their measured heights; they grow lower going up, as painted.")
m = Mesh()
for k in "ABCDEFGH":
    z0, z1, h0, h1 = zr_steps[k]
    if k in "GH":
        z0 = 2.525
    m.box(SX, BX + 0.006, z0 - 0.004, z1, h0 + 0.0, h1 + 0.004, "m_stone_white", xp="m_stone_beige")
m.done("stair_slabs", "Left building", "Outside stair: step slabs", "rise 0.37, going 0.48; 8 of 13 steps seen", LB, "high")
un = [tuple(p) for p in EL["stair_unseen"]["zh"]]
Mesh().prism([(2.525, 0.0)] + [p for p in un if p[0] <= 2.53] + ([(-0.59, 0.0)] if un[-1] != (-0.59, 0.0) else []), "x", SX, BX - 0.002, GREY).done("stair_unseen", "Left building", "Outside stair, outside the picture", "first riser at -0.59 by rule", LB, assumed=True)
Mesh().face([(SX, 5.13, 4.986), (BX, 5.13, 4.986), (BX, 7.10, 4.986), (SX, 7.10, 4.986)], "m_stone_white").done("landing", "Left building", "Landing", "1.97 long, 1.36 wide if it reaches the stone front", LB, "medium")
m = Mesh().prism(R(5.13, 4.98, 7.10, 7.507), "x", BX - 0.233, BX, "m_stone_grey", holes=[], no_cap="b").prism(R(5.13, 4.98, 7.10, 7.507), "x", BX, BX + 0.0005, "m_stone_grey", holes=[R(5.72, 5.30, 6.68, 7.20)])
m.face([(BX - 0.03, 5.70, 5.28), (BX - 0.03, 6.70, 5.28), (BX - 0.03, 6.70, 7.22), (BX - 0.03, 5.70, 7.22)], "m_marble_green")
for a, b, c, d_ in ((5.72, 5.72, 5.3, 7.2), (6.68, 6.68, 5.3, 7.2)):
    m.face([(BX - 0.03, a, c), (BX, a, c), (BX, a, d_), (BX - 0.03, a, d_)], "m_stone_beige")
for h in (5.27, 7.21):
    m.box(BX - 0.235, BX + 0.002, 5.128, 7.102, h - 0.006, h + 0.006, "m_stone_dark")
m.done("parapet_box", "Left building", "Parapet with a sunk marble panel", "1.97 long, 2.53 high, 0.23 thick", LB, "high")
COP = [(p, h) for p, h in [(0, 7.507), (0.014, 7.511), (0.014, 7.528), (0.026, 7.536), (0.044, 7.565), (0.057, 7.596), (0.069, 7.62), (0.112, 7.627), (0.112, 7.693)]] + [(-0.233, 7.693)]
Mesh().sweep(COP, [(BX, 5.13), (BX, 7.10)], by_dir(COP, "m_stone_white", "m_stone_shade", "m_stone_beige"), caps=True, cap_back=-0.233).box(BX - 0.05, BX + 0.112, 7.10, 7.43, 7.627, 7.693, "m_stone_white").done(
    "parapet_coping", "Left building", "Coping of the parapet", "0.19 high, 0.11 out; its top member overruns the end by 0.33", LB, "high")
m = Mesh().prism(R(5.42, 2.87, 6.58, 3.57), "x", BX, BX + 0.008, "m_stone_beige", holes=[winL]).box(SX + 0.6, SX + 0.62, 5.6, 6.5, 2.9, 3.6, "m_dark")
for i in (1, 2, 3):
    p, q = EL[f"win_spike{i}"]["zh"]
    m.tube([(BX - 0.05, p[0], p[1]), (BX - 0.05, q[0], q[1])], 0.018, "m_iron", 6, r1=0.004)
m.done("stair_window", "Left building", "Small window with three iron spikes", "frame 1.16 x 0.70", LB, "high")
EDGE = 6.58                                                     # the picture's left edge on this wall
Mesh().prism(R(-0.59, 0, EDGE, 11.44), "x", SX - 0.45, SX, GREY).done("stone_front_on", "Left building", "Stone front, outside the picture", source="assumed", assumed=True)
Mesh().prism(R(EDGE, 0, FAR, 11.44), "x", SX - 0.45, SX, "m_ashlar_left", side=GREY, cap_a=GREY).done("stone_front", "Left building", "Stone front, lower storey", "far corner at 15.46, 11.44 to the red band", LB, "medium",
                                                                                                   "The upright joints were measured between 13.35 and the far corner; nearer they are carried on by rule. Its plane, X -4.2, is a choice: the painting allows -3.9 to -4.57, and all sizes on this wall move with it.")
SEC1, SEC2 = [tuple(p) for p in LEFT["sections"][1]["profile"]], [tuple(p) for p in LEFT["sections"][2]["profile"]]
lm1 = by_dir(SEC1 + [(0.0, SEC1[-1][1])], "m_stone_white", "m_stone_beige", "m_stone_white", lambda p, h: "m_red_field" if h < 11.566 and p < 0.05 else None)
lm2 = by_dir(SEC2 + [(0.0, SEC2[-1][1])], "m_stone_white", "m_stone_beige", "m_stone_light", lambda p, h: "m_red_field" if h < 16.471 and p < 0.02 else None)
for nm, sec, lm, hz, lab, sz in (("lower_cornice", SEC1, lm1, 5.4, "Lower cornice with a red band", "0.33 high, 0.40 out"), ("main_cornice", SEC2, lm2, 6.2, "Main cornice over a red frieze", "0.42 high, 0.59 out; top at 16.89")):
    top = sec[-1][1]
    prof = [q for q in sec if q != (0.0, 15.93) or True] + [(0.0, top)]
    Mesh().sweep(prof, [(SX, hz), (SX, FAR)], lm, caps=(1,)).done(nm, "Left building", lab, sz, LB, "high")
    Mesh().sweep(prof, [(SX, -0.59), (SX, hz)], lambda p, h: GREY, caps=(0,)).done(nm + "_on", "Left building", lab + ", outside the picture", source="assumed", assumed=True)
m = Mesh().box(SX - 0.45, SX, 6.58, 6.89, 11.77, 15.93, "m_ashlar_left_up").box(SX - 0.45, SX, 13.58, FAR, 11.77, 15.93, "m_ashlar_left_up").box(SX - 0.45, SX - 0.10, 9.325, 10.90, 11.77, 15.93, "m_ashlar_left_up")
m.done("upper_piers", "Left building", "Upper storey: stone piers", "far pier 1.88, middle pier 1.58 wide", LB, "medium")
m = Mesh()
for (a, b), o in (((6.89, 9.325), R(7.81, 11.77, 8.74, 15.23)), ((10.90, 13.58), R(11.67, 11.77, 12.85, 15.20))):
    m.prism([(a, 11.77), (o[0][0], 11.77), (o[0][0], o[2][1]), (o[1][0], o[2][1]), (o[1][0], 11.77), (b, 11.77), (b, 15.93), (a, 15.93)], "x", SX - 0.45, SX - 0.10, "m_red_field", side="m_red_reveal")
    m.face([(SX - 0.12, a, 15.928), (SX, a, 15.928), (SX, b, 15.928), (SX - 0.12, b, 15.928)], "m_red_dark")
m.face([(SX - 0.12, 9.325, 15.928), (SX, 9.325, 15.928), (SX, 10.90, 15.928), (SX - 0.12, 10.90, 15.928)], "m_red_dark")
m.done("upper_bays", "Left building", "Upper storey: red bays with tall openings", "2.44 and 2.68 wide, sunk 0.10", LB, "medium", "Whether the openings are windows or niches is not shown.")
Mesh().box(SX - 0.5, SX - 0.46, 6.9, 13.6, 11.77, 15.9, "m_dark").done("upper_bays_dark", "Left building", "Back of the openings", source="assumed", assumed=True)
Mesh().box(SX - 0.45, SX, -0.59, 6.58, 11.77, 15.93, GREY).box(SX - 5.5, SX - 0.45, -0.59, FAR, 0, 16.89, GREY).box(SX - 0.45, SX, -0.59, FAR, 15.93, 16.885, GREY, xp=None).box(SX - 0.45, SX, -0.59, FAR, 11.44, 11.77, GREY, xp=None).done(
    "left_body", "Left building", "Left building: body and near end", source="assumed: only its street side is shown", assumed=True)
# dovecote
N, AP, EV_N, EV_F = 11.82, (14.13, 24.20), 21.84, 21.78
holes = [[tuple(p) for p in R(*EL[f"dv_hole{i}"]["zh"][0], *EL[f"dv_hole{i}"]["zh"][1])] for i in range(1, 6)] + [R(13.6, 22.5, 14.0, 23.14), R(13.5, 19.7, 14.01, 20.33)]
Mesh().prism([(N, 16.89), (FAR, 16.89), (FAR, EV_F), AP, (N, EV_N)], "x", SX - 0.3, SX, "m_plaster_grey", holes=holes, hole_side="m_plaster_white").done("dovecote_side", "Left building", "Dovecote storey: street side", "3.64 long, eaves at 21.8, apex at 24.20", LB, "medium",
                                                                                                                                                 "Drawn flush with the stone front. Its foot is hidden behind the main cornice up to 19.0.")
Mesh().prism([(-5.05, 16.89), (SX, 16.89), (SX, EV_N), (-5.05, EV_N)], "y", N - 0.001, N + 0.3, "m_plaster_white", holes=[R(-4.80, 21.15, -4.45, 21.50)]).done("dovecote_front", "Left building", "Dovecote storey: white front", "0.81 of it seen", LB, "medium")
Mesh().prism(R(13.13, 19.34, 14.26, 20.66), "x", SX, SX + 0.012, "m_stone_beige", holes=[R(13.5, 19.7, 14.01, 20.33)]).done("dovecote_opening", "Left building", "Dovecote: framed opening", "1.13 x 1.32", LB, "medium")
m = Mesh().box(SX - 0.34, SX - 0.31, N + 0.31, FAR - 0.05, 17, 21.7, "m_dark").prism([(13.0, 21.7), (15.2, 21.7), (14.13, 23.9)], "x", SX - 0.34, SX - 0.31, "m_dark").done("dovecote_dark", "Left building", "Dovecote: dark inside", source="assumed", assumed=True)
s1, s2 = (AP[1] - EV_N) / (AP[0] - N), (AP[1] - EV_F) / (FAR - AP[0])
Mesh().prism([(N - 0.12, EV_N - 0.12 * s1), AP, (AP[0], AP[1] + 0.14), (N - 0.12, EV_N - 0.12 * s1 + 0.14)], "x", -5.05, SX + 0.33, "m_roof_tiles").done("dovecote_roof_near", "Left building", "Dovecote: tiled near slope", "46 degrees", LB, "high", "Both slopes are painted; the apex is just inside the picture.")
Mesh().prism([AP, (FAR + 0.06, EV_F - 0.06 * s2), (FAR + 0.06, EV_F - 0.06 * s2 + 0.16), (AP[0], AP[1] + 0.14)], "x", -5.05, SX + 0.33, "m_roof_tiles", side="m_wood", cap_b="m_jug").done("dovecote_roof_far", "Left building", "Dovecote: far slope with its boarded underside", "61 degrees", LB, "medium")
m = Mesh()
for i in range(1, 9):
    (a, b), (c, d_) = EL[f"dv_block{i}"]["zh"]
    m.box(SX, SX + 0.24, a, c, b - 0.03, d_ - 0.03, "m_wood")
m.done("dovecote_blocks", "Left building", "Block ends under the far slope", "8", LB, "medium")
Mesh().prism([(N + 0.3, 16.89), (FAR, 16.89), (FAR, EV_F), AP, (N + 0.3, EV_N + 0.3 * s1)], "x", -8.2, -5.05, GREY).box(-8.2, -5.05, N, N + 0.3, 16.89, EV_N, GREY).prism(
    [(N - 0.12, EV_N - 0.12 * s1), AP, (FAR + 0.06, EV_F - 0.06 * s2), (FAR + 0.06, EV_F - 0.06 * s2 + 0.16), (AP[0], AP[1] + 0.14), (N - 0.12, EV_N - 0.12 * s1 + 0.14)], "x", -8.3, -5.05, GREY).done("dovecote_rest", "Left building", "Dovecote: the rest of it", source="assumed", assumed=True)
for i, (z, h, xt) in enumerate(((13.98, 23.62, -2.12), (12.61, 20.38, -1.35), (14.86, 20.31, -1.37))):
    Mesh().tube([(SX - 0.02, z, h), (xt, z, h - 0.03)], 0.055, "m_bamboo", 8, r1=0.021).done(f"dovecote_pole_{i + 1}", "Left building", "Pole for the doves", f"{two(xt - SX)} long", LB, "high")

# ================================================================ GATE
G0, G1 = 31.8, 46.6
AC, AS, AR = 0.02, 11.55, 4.04
arch = [(AC - AR, 1.5), (AC - AR, AS)] + arc(AC, AS, AR, 180, 0, 40)[1:-1] + [(AC + AR, AS), (AC + AR, 1.5)]
side = [(-10.3, 1.5), (-10.3, 7.17)] + arc(-8.585, 7.17, 1.715, 180, 0, 20)[1:-1] + [(-6.87, 7.17), (-6.87, 1.5)]
XR, XP = 4.75, 4.32                         # the house hides everything to the right of this: XR above, XP low down at the pier
XL = -7.40                                  # and the left building everything to the left of this
hl = 7.17 + math.sqrt(1.715 ** 2 - (XL + 8.585) ** 2)
seen_, hid_ = [p for p in side if p[0] > XL], [p for p in side if p[0] < XL]
Mesh().prism([(XL, 17.75), (XL, hl)] + seen_ + [(-6.52, 1.5)] + arch + [(XR, 1.5), (XR, 17.75)], "y", G0, G1, "m_marble_brown", cap_b=GREY,
             side=lambda p, q: GREY if (p[0] == q[0] and p[0] in (XL, XR)) or p[1] == q[1] == 17.75 else "m_marble_brown").done(
    "gate", "Gate", "Gate over the street", "arch 8.08 wide, crown at 15.58, passage 14.8 long", PLAN, "medium", "The side arch at the left is of low confidence: only a sliver of it is painted.")
Mesh().prism([(-11.3, 1.5)] + hid_ + [(XL, hl), (XL, 17.75), (-11.3, 17.75)], "y", G0, G1, GREY).done("gate_left", "Gate", "Gate: left part, behind the left building", source="assumed", assumed=True)
m, rr = Mesh(), Mesh()
for t in range(0, 180, 3):                                     # white band round the side arch
    c = [(-8.585 + r * math.cos(math.radians(u)), 7.17 + r * math.sin(math.radians(u))) for r, u in ((1.715, t), (2.35, t), (2.35, t + 3), (1.715, t + 3))]
    (m if min(p[0] for p in c) > XL - 0.06 else rr).face([(x, G0 - 0.05, h) for x, h in c], "m_stone_white" if min(p[0] for p in c) > XL - 0.06 else GREY)
for t in range(0, 180, 6):                                     # its underside: one looks up into it through the opening
    p, q = [(-8.585 + 1.705 * math.cos(math.radians(u)), 7.17 + 1.705 * math.sin(math.radians(u))) for u in (t, t + 6)]
    m.face([(p[0], G0 + 0.01, p[1]), (p[0], G1, p[1]), (q[0], G1, q[1]), (q[0], G0 + 0.01, q[1])], "m_reveal_dark")
m.box(-6.87, -6.52, G0 - 0.06, G0, 1.5, 6.88, "m_stone_light").box(-6.93, -6.50, G0 - 0.12, G0, 6.88, 7.08, "m_stone_light").box(-7.0, -6.48, G0 - 0.18, G0, 7.08, 7.17, "m_stone_white")
for i in range(4):
    m.box(-6.84 + i * 0.085, -6.80 + i * 0.085, G0 - 0.062, G0 - 0.06, 2.3, 6.8, "m_reveal")
m.done("gate_side_arch", "Gate", "Side arch: white band and fluted pilaster", "band 0.63 wide", READ, "low")
rr.done("gate_side_arch_left", "Gate", "Side arch, behind the left building", source="assumed", assumed=True)
mside = [(11.3 - (p[0] + 11.3), p[1]) for p in side][::-1]
Mesh().prism([(XR, 1.5)] + [(6.56, 1.5)] + mside + [(11.3, 1.5), (11.3, 17.75), (XR, 17.75)], "y", G0, G1, GREY).done("gate_right", "Gate", "Gate: right part, behind the house", source="assumed: the mirror image of the left", assumed=True)
m = Mesh()
n = 0
ribs = [(0, 6), (33, 46), (84, 97), (132, 146), (174, 180)]             # read on the painting
for zone, (a, b) in enumerate(((G0, G0 + 1.6), (G0 + 1.6, G1 - 1.6), (G1 - 1.6, G1))):      # inside of the vault: stone ribs and marble fields
    for t in range(0, 180, 3):
        rib = zone != 1 or any(u <= t < v for u, v in ribs)
        r = AR - (0.05 if rib else 0.02)
        p, q = (AC + r * math.cos(math.radians(t)), AS + r * math.sin(math.radians(t))), (AC + r * math.cos(math.radians(t + 3)), AS + r * math.sin(math.radians(t + 3)))
        mm = "m_stone_beige" if rib else "m_marble_brown"
        k0, k1, sz = AR * math.radians(t), AR * math.radians(t + 3), scene_d["materials"][mm]["size"]
        m.face([(p[0], a, p[1]), (p[0], b, p[1]), (q[0], b, q[1]), (q[0], a, q[1])], mm, [(k0 / sz[0], a / sz[1]), (k0 / sz[0], b / sz[1]), (k1 / sz[0], b / sz[1]), (k1 / sz[0], a / sz[1])], smooth=True)
m.done("gate_vault", "Gate", "Vault of the passage", "ribs and marble fields", READ, "medium")
seen, unseen = Mesh(), Mesh()
for r0, r1, p, mt in ((4.03, 4.36, 0.10, "m_stone_white"), (4.36, 5.36, 0.05, "o_gate_arch"), (5.36, 5.62, 0.12, "m_stone_beige"), (5.62, 6.02, 0.20, "m_stone_white")):
    for t in range(0, 180, 3):
        tgt = seen if AC + r1 * math.cos(math.radians(t + 1.5)) < XR else unseen
        c = [(AC + r * math.cos(math.radians(u)), AS + r * math.sin(math.radians(u))) for r, u in ((r0, t), (r1, t), (r1, t + 3), (r0, t + 3))]
        mm = mt if tgt is seen else GREY
        uv = None
        if mm == "o_gate_arch":
            f = lambda u: (180 - u) / 90 if u >= 90 else u / 90      # noqa: E731
            uv = [(f(t), 0), (f(t), 1), (f(t + 3), 1), (f(t + 3), 0)]
        tgt.face([(x, G0 - p, h) for x, h in c], mm, uv)
        tgt.face([(c[1][0], G0 - p, c[1][1]), (c[1][0], G0, c[1][1]), (c[2][0], G0, c[2][1]), (c[2][0], G0 - p, c[2][1])], "m_stone_beige" if tgt is seen else GREY)
        tgt.face([(c[0][0], G0 - p, c[0][1]), (c[0][0], G0, c[0][1]), (c[3][0], G0, c[3][1]), (c[3][0], G0 - p, c[3][1])], "m_stone_beige" if tgt is seen else GREY)
seen.done("gate_archivolt", "Gate", "Carved band of the arch", "2.0 wide", READ, "medium", "The ornament is unrolled from the painting.")
unseen.done("gate_archivolt_right", "Gate", "Carved band, behind the house", source="assumed", assumed=True)
m, rr = Mesh(), Mesh()
CORN = [(0.0, 10.11), (0.05, 10.12), (0.07, 10.36), (0.19, 10.5), (0.21, 10.7), (0.36, 10.86), (0.42, 10.95), (0.42, 11.13), (0.0, 11.15)]
PLIN = [(0.5, 1.5), (0.5, 1.74), (0.44, 1.8), (0.26, 1.92), (0.1, 2.12), (0.06, 2.16), (0.05, 2.24), (0.0, 2.26)]
FW = scene_d["materials"]["o_gate_pier_frieze"]["size"][0]
cm, pm = by_dir(CORN, "m_stone_white", "m_stone_shade", "m_stone_beige"), lambda p, h: "m_pink_plinth"
grey = lambda p, h: GREY      # noqa: E731
m.sweep(CORN, [(XL, G0), (-4.03, G0), (-4.03, G1)], cm, caps=(0, 2)).sweep(PLIN, [(-6.52, G0 + 0.9), (-6.52, G0), (-4.03, G0), (-4.03, G1)], pm, caps=False)
m.prism(R(-6.46, 2.26, -4.08, 9.26), "y", G0 - 0.07, G0, "m_stone_white", holes=[R(-6.04, 2.75, -4.43, 8.83)])
m.prism(R(G0 + 0.5, 2.26, G1 - 0.5, 9.26), "x", -4.03, -3.97, "m_stone_white", holes=[R(G0 + 1.2, 2.75, G1 - 1.2, 8.83)])
m.face([(XL, G0 - 0.03, 9.28), (-4.0, G0 - 0.03, 9.28), (-4.0, G0 - 0.03, 10.11), (XL, G0 - 0.03, 10.11)], "o_gate_pier_frieze", [((XL + 6.52) / FW, 0), (1.01, 0), (1.01, 1), ((XL + 6.52) / FW, 1)])
m.face([(-4.0, G0 - 0.03, 9.28), (-4.0, G1, 9.28), (-4.0, G1, 10.11), (-4.0, G0 - 0.03, 10.11)], "o_gate_pier_frieze", [(0, 0), (14.83 / FW, 0), (14.83 / FW, 1), (0, 1)])
g = Mesh()                                                     # the right pier: its passage side and the first 0.23 of its front show past the corner of the house
g.sweep(CORN, [(XP, G0), (4.07, G0), (4.07, G1)], cm, caps=(2,), out=-1).sweep(PLIN, [(XP, G0), (4.07, G0), (4.07, G1)], pm, caps=False, out=-1)
g.box(4.12, XP, G0 - 0.07, G0, 2.26, 9.26, "m_stone_white", xp=GREY).prism(R(G0 + 0.5, 2.26, G1 - 0.5, 9.26), "x", 4.01, 4.07, "m_stone_white", holes=[R(G0 + 1.2, 2.75, G1 - 1.2, 8.83)])
g.face([(4.04, G0 - 0.03, 9.28), (XP, G0 - 0.03, 9.28), (XP, G0 - 0.03, 10.11), (4.04, G0 - 0.03, 10.11)], "o_gate_pier_frieze", [(0, 0), (0.26 / FW, 0), (0.26 / FW, 1), (0, 1)])
g.face([(4.04, G0 - 0.03, 9.28), (4.04, G1, 9.28), (4.04, G1, 10.11), (4.04, G0 - 0.03, 10.11)], "o_gate_pier_frieze", [(0, 0), (14.83 / FW, 0), (14.83 / FW, 1), (0, 1)])
g.done("gate_pier_right", "Gate", "Right pier: passage side", "0.23 of its front seen", PLAN, "medium", "The mirror image of the left pier; the painting shows it at a low angle past the corner of the house.")
rr.sweep(CORN, [(7.44, G0), (XP, G0)], grey, caps=(0,), out=-1).sweep(PLIN, [(6.56, G0 + 0.9), (6.56, G0), (XP, G0)], grey, caps=False, out=-1)
rr.prism(R(XP, 2.26, 6.5, 9.26), "y", G0 - 0.07, G0, GREY, holes=[R(4.47, 2.75, 6.08, 8.83)]).box(XP, 7.44, G0 - 0.03, G0, 9.28, 10.11, GREY)
m.done("gate_pier", "Gate", "Left pier: plinth, panel, frieze, cornice", "2.49 wide", PLAN, "medium")
rr.done("gate_pier_right_on", "Gate", "Right pier, behind the house", source="assumed: the mirror image of the left", assumed=True)
m, rr = Mesh(), Mesh()
for r, mm in ((0.95, "o_gate_medallion"),):
    c = arc(-4.90, 16.47, r, 0, 360, 40)[:-1]
    m.prism(c, "y", G0 - 0.08, G0, "m_terracotta", cap_a="m_terracotta")
    m.face([(x, G0 - 0.083, h) for x, h in c], mm, [(0.5 + (x + 4.90) / 1.9, 0.5 + (h - 16.47) / 1.9) for x, h in c])
    c2 = [(0.04 - x, h) for x, h in c]
    m.prism([p for p in c2 if p[0] <= XR], "y", G0 - 0.08, G0, "m_terracotta")
    rr.prism([p for p in c2 if p[0] >= XR - 0.1], "y", G0 - 0.08, G0, GREY)
m.done("gate_medallion", "Gate", "Roundel with a head", "1.90 across", READ, "medium")
rr.done("gate_medallion_right", "Gate", "Second roundel, behind the house", source="assumed: only its rim is painted", assumed=True)
m = Mesh()
for a, b, c, d_ in ((-6.76, -6.72, 11.2, 17.6), (-5.86, -5.82, 11.2, 14.3), (-5.82, -5.78, 14.3, 17.4), (-7.4, -5.8, 14.28, 14.33)):
    m.box(a, b, G0 - 0.006, G0, c, d_, "m_dark")
m.done("gate_joints", "Gate", "Joints of the marble slabs", "", READ, "low")
TB = dict(o_gate_laurel=(17.70, 18.33), o_gate_frieze=(18.33, 19.40), o_gate_eggs=(19.40, 19.93), o_gate_leaves=(19.93, 20.42))
TP = [(0.0, 17.38), (0.03, 17.38), (0.03, 17.70), (0.14, 17.70), (0.14, 18.33), (0.05, 18.33), (0.05, 19.40), (0.14, 19.401), (0.2, 19.93), (0.26, 19.931), (0.32, 20.42), (0.38, 20.421), (0.38, 20.61), (-0.55, 20.61)]


def top_mat(p, h):
    if p < 0:
        return "m_stone_beige"
    for k, (a, b) in TB.items():
        if a + 0.02 < h < b - 0.02 and ((k == "o_gate_laurel" and p > 0.13) or (k == "o_gate_frieze" and p < 0.06) or k in ("o_gate_eggs", "o_gate_leaves")):
            return k
    return "m_terracotta" if h < 17.71 and p < 0.04 else "m_stone_beige"


Mesh().sweep(TP, [(XL, G0), (XR, G0)], top_mat, TB, caps=True, cap_back=-0.55).box(XL, XR, G0, G0 + 0.55, 17.7, 20.6, "m_stone_beige", ym=None, yp=GREY, xm=GREY, xp=GREY).done("gate_top", "Gate", "Terrace parapet with its friezes", "coping at 20.6", PLAN, "medium")
Mesh().sweep(TP, [(XR, G0), (11.3, G0)], grey, caps=True, cap_back=-0.55).sweep(TP, [(-11.3, G0), (XL, G0)], grey, caps=True, cap_back=-0.55).box(-11.3, 11.3, G0 + 0.55, G1, 17.75, 18.2, GREY).box(-11.3, 11.3, G1 - 0.5, G1, 18.2, 20.6, GREY).done("gate_top_right", "Gate", "Terrace: deck and far parts", "deck at 18.2", source="assumed", assumed=True)
m = Mesh()
cage(m, 0.95, 1.80, 31.95, 32.7, 20.66, 21.45, (20.66, 21.05, 21.45), 7, 5, 0.02, 0.08, "m_cane")
m.done("terrace_cage", "Gate", "Cage on the terrace", "0.9 x 0.8", READ, "medium")
Mesh().lathe([(0.0, 20.61), (0.42, 20.61), (0.62, 21.0), (0.70, 21.28), (0.72, 21.3), (0.62, 21.3), (0.5, 21.1), (0.0, 21.05)], (2.98, 31.8), "m_jug", 28).done("terrace_pot", "Gate", "Clay pot on the terrace", "1.4 across", READ, "medium")
TX, T0, T1, TE = -5.73, 32.3, 46.46, 32.3
side_w = [R(34.9, 29.9, 38.8, 33.9), R(41.2, 29.9, 45.2, 33.9), R(34.9, 23.8, 38.8, 27.9), R(41.2, 23.8, 45.2, 27.9)]
op = [R(a + 1.25, b + 0.75, c - 1.25, d_ - 0.75) for (a, b), (c, _), (_, d_), _ in side_w]
Mesh().prism([(T0, 18.2), (T1, 18.2), (T1, TE), (40.94, 39.43), (T0, TE)], "x", TX - 0.6, TX, "m_reed", holes=op, hole_side="m_reveal", cap_a=GREY).done("tower_side", "Gate", "Tower: street side", "eaves at 32.3, gable to 39.4", PLAN, "low", "No tie to a floor: placed as standing on the gate.")
m = Mesh()
for w_, o_ in zip(side_w, op):
    m.prism(w_, "x", TX, TX + 0.05, "m_stone_beige", holes=[o_])
m.prism(arc(40.6, 36.9, 0.75, 0, 360, 24)[:-1], "x", TX, TX + 0.05, "m_stone_beige", holes=[arc(40.6, 36.9, 0.5, 360, 0, 24)[:-1]]).prism(arc(40.6, 36.9, 0.5, 0, 360, 24)[:-1], "x", TX, TX + 0.01, "m_dark")
m.done("tower_windows", "Gate", "Tower: windows", "", READ, "low")
door = [(-7.9, 20.0), (-7.9, 22.9)] + arc(-7.25, 22.9, 0.65, 180, 0, 14)[1:-1] + [(-6.6, 22.9), (-6.6, 20.0)]
Mesh().prism([(-7.45, 18.2)] + [(TX - 0.6 + 0.6, 18.2), (TX, TE), (-7.45, TE)], "y", T0, T0 + 0.6, "m_brick_tower", holes=[R(-7.40, 30.88, -6.81, 31.94)]).done("tower_front", "Gate", "Tower: brick front", "", PLAN, "low")
m = Mesh().prism(R(-7.45, 30.67, -6.56, 32.2), "y", T0 - 0.05, T0, "m_stone_white", holes=[R(-7.40, 30.88, -6.81, 31.94)])
for i in range(18):
    h = 20.65 + i * 0.665
    m.box(TX - (0.37 if i % 2 else 0.16), TX + 0.02, T0 - 0.03, T0 + 0.02, h, min(h + 0.655, TE), "m_stone_white")
m.prism(arc(-7.45, 23.53, 0.86, 90, 0, 12) + [(-6.59, 20.6), (-6.98, 20.6)] + arc(-7.45, 23.53, 0.47, 0, 90, 12), "y", T0 - 0.05, T0, "m_stone_white").prism([(-7.45, 20.6), (-6.98, 20.6)] + arc(-7.45, 23.53, 0.47, 0, 90, 12), "y", T0 - 0.02, T0, "m_dark")
m.done("tower_quoins", "Gate", "Tower: quoins, window and door", "", READ, "low")
s1, s2 = (39.43 - TE) / (40.94 - T0), (39.43 - TE) / (T1 - 40.94)
Mesh().prism([(T0 - 0.5, TE - 0.5 * s1), (40.94, 39.43), (40.94, 39.93), (T0 - 0.5, TE - 0.5 * s1 + 0.5)], "x", -9.4, TX + 0.43, "m_roof_tan").prism([(40.94, 39.43), (T1 + 0.2, TE - 0.2 * s2), (T1 + 0.2, TE - 0.2 * s2 + 0.5), (40.94, 39.93)], "x", -9.4, TX + 0.43, "m_roof_tan", side="m_wood", cap_b="m_wood").done(
    "tower_roof", "Gate", "Tower: tiled roof", "apex at 62 per cent of its length, as at the dovecote", LB, "low")
Mesh().prism([(T0, 18.2), (T1, 18.2), (T1, TE), (40.94, 39.43), (T0, TE)], "x", -11.0, -7.45, GREY).prism([(T0 - 0.5, TE - 0.5 * s1), (40.94, 39.43), (T1 + 0.2, TE - 0.2 * s2), (T1 + 0.2, TE - 0.2 * s2 + 0.5), (40.94, 39.93), (T0 - 0.5, TE - 0.5 * s1 + 0.5)], "x", -11.3, -9.4, GREY).box(
    -7.45, TX - 0.6, T1 - 0.5, T1, 18.2, TE, GREY).box(-7.45, TX - 0.65, T0 + 0.61, T0 + 0.7, 18.2, TE, "m_dark").prism([(T0 + 0.7, 18.2), (T1 - 0.5, 18.2), (T1 - 0.5, TE), (40.94, 38.4), (T0 + 0.7, TE)], "x", TX - 0.68, TX - 0.62, "m_dark").done("tower_rest", "Gate", "Tower: the rest of it", source="assumed", assumed=True)

# ================================================================ BEYOND THE GATE
WZ, PXT = 148.7, D / (148.7 + Z0)
hx = lambda x: (x - VX) / PXT      # noqa: E731
hy = lambda y: EYE_H + (VY - y) / PXT      # noqa: E731
wo = R(hx(735), hy(2235), hx(818), hy(2148))
split = hy(2106)
m = Mesh().prism([(-13, 1.5), (13, 1.5), (13, split), (-13, split)], "y", WZ, WZ + 1.6, "m_brick_far", holes=[wo], hole_side="m_stone_beige").box(-13, 13, WZ, WZ + 1.6, split, hy(2076), "m_brick_far_top").box(-13, 13, WZ - 0.12, WZ, 1.5, hy(2295), "m_stone_grey")
m.prism(R(hx(718), hy(2248), hx(833), hy(2132)), "y", WZ - 0.25, WZ, "m_stone_beige", holes=[wo])
m.box(-31.0, -27.4, WZ, WZ + 1.6, 1.5, hy(2076), "m_brick_far_top")
m.done("far_wall", "Beyond", "Wall with merlons", "17 high at 149 deep on level ground", PLAN, "low", "85 to 110 deep if judged by the size of the figures in front of it.")
m = Mesh()
for i in range(-1, 6):
    a = hx(657 + 61.2 * i)
    b = a + 2.12
    h0, h1 = hy(2076), hy(2034)
    m.prism([(a, h0), (b, h0), (b, h1), ((a + b) / 2, h1 - 0.8), (a, h1)], "y", WZ, WZ + 1.6, "m_brick_far_top" if i < 4 else "m_brick_far")
m.done("merlons", "Beyond", "Swallow-tail merlons", "4.2 apart", READ, "low")
m = Mesh()
for i in range(6):
    x = wo[0][0] + (wo[1][0] - wo[0][0]) * i / 5
    m.tube([(x, WZ + 0.2, wo[0][1]), (x, WZ + 0.2, wo[2][1])], 0.11, "m_iron", 6)
for i in range(7):
    h = wo[0][1] + (wo[2][1] - wo[0][1]) * i / 6
    m.tube([(wo[0][0], WZ + 0.2, h), (wo[1][0], WZ + 0.2, h)], 0.11, "m_iron", 6)
m.box(wo[0][0] - 1, wo[1][0] + 1, WZ + 1.7, WZ + 1.8, wo[0][1] - 1, wo[2][1] + 1, "m_greenery")
m.done("far_grille", "Beyond", "Barred window in the far wall, with green behind it", "", READ, "low")
Mesh().box(-34, -31, WZ, WZ + 1.6, 1.5, hy(2076), GREY).box(-27.4, -13, WZ, WZ + 1.6, 1.5, hy(2076), GREY).box(13, 26, WZ, WZ + 1.6, 1.5, hy(2076), GREY).done("far_wall_on", "Beyond", "Far wall beyond what is seen", source="assumed", assumed=True)

# ================================================================ CUT-OUTS
CX = {}


def card(c):
    x0, y0, x1, y1 = c["box"]
    zr = c["zr"]
    lean = LEAN if c["group"] in ("House", "Room") else 0.0      # the house stands upright here, so its things move with it
    if isinstance(zr, list):
        knots = [(float(a), float(b)) for a, b in zr]

        def depth(y):
            if y <= knots[0][0]:
                return knots[0][1]
            for (a, p), (b, q) in zip(knots[:-1], knots[1:]):
                if a <= y <= b:
                    return p + (q - p) * (y - a) / max(b - a, 1e-9)
            return knots[-1][1]
        ys = sorted({float(y0), float(y1), *[k[0] for k in knots if y0 < k[0] < y1]})
        n = max(2, int((y1 - y0) / 25))
        ys = sorted({*ys, *[y0 + (y1 - y0) * i / n for i in range(n + 1)]})
    else:
        depth = lambda y: zr      # noqa: E731
        ys = [float(y0), float(y1)]
    fl = c.get("floor")
    yf = VY - (fl - EYE_H) * D / (zr + Z0) if fl is not None else None
    if yf is not None and y0 < yf < y1:                       # cloth and shoes nearer than the figure lie on the floor
        ys = [float(y0), yf] + [yf + (y1 - yf) * i / 10 for i in range(1, 11)]
    P = []
    for y in ys:
        z = depth(y)
        if yf is not None and y > yf + 1e-6:
            z = D * (EYE_H - fl) / (y - VY) - Z0
            if zr > 20:                                       # far off, one pixel is a tile or more of floor: the hem is kept to half a tile
                z = max(z, zr - 0.5 * (y - yf) / (y1 - yf))
            h = fl + 0.012
        else:
            h = EYE_H + (VY - y) * (z + Z0) / D
        P.append([((x - VX) * (z + Z0) / D + lean * h, z, h) for x in (x0, x1)])
    m = Mesh()
    for a, b, ya, yb in zip(P[:-1], P[1:], ys[:-1], ys[1:]):
        va, vb = 1 - (ya - y0) / (y1 - y0), 1 - (yb - y0) / (y1 - y0)
        m.face([b[0], b[1], a[1], a[0]], "card_" + c["id"], [(0, vb), (1, vb), (1, va), (0, va)])
    d_ = zr if not isinstance(zr, list) else None
    src = {"person": HT}.get(c["kind"], PLAN)
    if c["kind"] == "person":
        size = f"{c['height']:.2f} tall ({c['height_range'][0]:.2f} to {c['height_range'][1]:.2f})"
    else:
        ze = (depth((y0 + y1) / 2) + Z0) / D
        size = f"{(x1 - x0 - 12) * ze:.2f} wide, {(y1 - y0 - 12) * ze:.2f} high"
    g = c["group"]
    if c.get("copy_dx"):
        m2 = Mesh()
        for v0, u in zip([m.v[i:i + 4] for i in range(0, len(m.v), 4)], m.uv):
            m2.face([(p.x + c["copy_dx"], p.y, p.z) for p in v0], "card_" + c["id"], u)
        m2.done("cut_" + c["id"] + "_2", g, c["name"], size, src, "low", c.get("note", ""), cutout=1, soft=0, person=0)
    m.done("cut_" + c["id"], g, c["name"], size, src, c.get("confidence", ""), c.get("note", ""), cutout=1, soft=1 if c.get("soft") else 0, person=1 if c["kind"] == "person" else 0, depth=round(depth((y0 + y1) / 2), 2))


HALF = [(0.0, 1.0), (0.032, 0.995), (0.052, 0.965), (0.054, 0.925), (0.042, 0.885), (0.03, 0.865), (0.034, 0.84), (0.085, 0.825), (0.122, 0.80), (0.135, 0.74), (0.138, 0.55), (0.125, 0.45), (0.13, 0.2), (0.138, 0.012), (0.12, 0.0)]


def figure_shape(h, cx, base):
    pts = [(cx + a * h, base + b * h) for a, b in HALF]
    return pts + [(2 * cx - x, z) for x, z in reversed(pts[1:])]


def trim(poly, f):
    """The part of a shape where f >= 0."""
    o = []
    for i in range(len(poly)):
        p, q = poly[i], poly[(i + 1) % len(poly)]
        a, b = f(*p), f(*q)
        if a >= 0:
            o.append(p)
        if (a >= 0) != (b >= 0):
            t = a / (a - b)
            o.append((p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1])))
    return o


# the grey bodies fill only what something else hides from the observer: [left px, right px, highest H]
HIDE = dict(monk_front=(-60, 96, 8.9), man_red=(150, 222, 7.62), monk_back=(100, 146, 8.3), man_terrace_black=(560, 700, 20.55), man_terrace_brown=(690, 820, 20.55), figure_red_hood=(585, 630, 8.4))
for c in scene_d["cards"]:
    card(c)
    if c.get("hidden_body"):
        z = c["zr"]
        a, b, top_h = HIDE[c["id"]]
        tx = lambda px: (px - VX) * (z + Z0) / D      # noqa: E731
        shape = figure_shape(c["height"] * 0.985, tx(c["body_px"]), c["floor_H"])
        shape = trim(trim(trim(shape, lambda x, h: x - tx(a)), lambda x, h: tx(b) - x), lambda x, h: top_h - h)
        Mesh().prism(shape, "y", z + 0.03, z + 0.05, GREY).done("body_" + c["id"], "Figures", c["name"] + ": hidden part of the body", source="assumed", assumed=True)
b = [c for c in scene_d["cards"] if c["id"] == "bush"][0]
for k in range(3):                                              # the plant in the window: leaves of the potted bush, crossed
    an = math.pi * k / 3 + 0.3
    dx, dy = 0.34 * math.cos(an), 0.34 * math.sin(an)
    Mesh().face([(1.93 - dx, 1.78 - dy, 3.08), (1.93 + dx, 1.78 + dy, 3.08), (1.93 + dx, 1.78 + dy, 3.70), (1.93 - dx, 1.78 - dy, 3.70)], "card_bush", [(0, 0.0), (1, 0.0), (1, 0.86), (0, 0.86)]).done(f"window_plant_{k}", "House", "Plant in the street window", "0.56 across", SIDE, "medium", cutout=1)

# things on the ledge
m = Mesh()
a, b_ = Vector((0.57, -0.50, 0.12)), Vector((1.10, 0.13, 0.12))
ax = (b_ - a).normalized()
nrm, up = Vector((-ax.y, ax.x, 0)), Vector((0, 0, 1))
rings = []
for i in range(29):
    t = i / 28
    r = 0.097 * max(0.02, 1 - abs(2 * t - 1) ** 2.6) ** 0.55 * (1.0 + 0.1 * t)
    c = a.lerp(b_, t) + up * (0.02 * math.sin(math.pi * t))
    rings.append([c + (nrm * math.cos(q) + up * math.sin(q)) * r * (1 + 0.035 * math.cos(q * 6 + 2 * math.sin(i / 2))) for q in [2 * math.pi * j / 30 for j in range(30)]])
for r0, r1 in zip(rings[:-1], rings[1:]):
    for j in range(30):
        m.face([r0[j], r0[(j + 1) % 30], r1[(j + 1) % 30], r1[j]], "m_gourd", smooth=True)
m.face(rings[0], "m_gourd").face(rings[-1], "m_gourd")
m.done("gourd", "Ground", "Gourd on the ledge", "0.82 long", PLAN, "medium", "Overhangs the front edge of the ledge.")
Mesh().ball((1.54, -0.06, 0.155), 0.16, "m_apple", 24, 0.97, 0.22).tube([(1.54, -0.06, 0.27), (1.55, -0.06, 0.36)], 0.008, "m_wood", 5).done("apple", "Ground", "Apple on the ledge", "0.32 across", PLAN, "high")

# ================================================================ LIGHT
ring = [c for c in scene_d["cards"] if c["id"] == "ring"][0]
zr = ring["zr"]
src_p = ((797 - VX) * (zr + Z0) / D, zr - 0.02, EYE_H + (VY - 768) * (zr + Z0) / D)
hole_p, brow = (1.955, 1.818, 6.605), (3.95, 1.1, 3.22)
Mesh().tube([src_p, hole_p], 0.034, "m_gold", 8, r1=0.016).done("ray_outside", "Light", "Golden ray, from the ring of cloud to the hole", "13.4 long at the least", PLAN, "medium",
                                                            "Straight in the painting, but not in space: it turns by 37 degrees at the hole. On its way it would have to pass through the cornice slab of the house.")
u_ = (Vector(hole_p) - Vector(src_p)).normalized()
s_ = u_.cross(Vector((0, 1, 0))).normalized()
m = Mesh()
for i, (off, a, b) in enumerate(((-0.42, 0.55, 1.35), (-0.34, 0.5, 1.75), (-0.26, 0.5, 1.5), (-0.18, 0.45, 2.1), (-0.10, 0.5, 1.8), (0.10, 0.5, 2.0), (0.18, 0.45, 1.7), (0.26, 0.5, 2.2), (0.34, 0.5, 1.6), (0.42, 0.55, 1.4))):
    p = Vector(src_p) + s_ * off
    m.tube([p + u_ * a, p + (u_ + s_ * off * 0.12) * b], 0.008, "m_gold", 5)
m.done("rays_small", "Light", "Fine rays beside the golden ray", "", READ, "low", "Ten stand for the many fine gold strokes round the ring.")
Mesh().tube([hole_p, brow], 0.007, "m_gold", 8).done("ray_inside", "Light", "Golden ray, from the hole to the Virgin's brow", "3.98 long", PLAN, "medium")

# ================================================================ OBSERVER
ob = scene_d["observer"]
Mesh().prism(figure_shape(ob["height"], 0.0, 0.0), "y", -Z0 - 0.02, -Z0 + 0.02, "m_observer").box(-0.7, 0.7, -Z0 - 0.5, -Z0 + 0.5, -0.08, 0.0, GREY).ball((0, -Z0 - 0.0, EYE_H), 0.045, "m_iron", 10).done(
    "observer", "Observer", "The observer", f"eye 4.19 up, about {ob['height']:.2f} tall", "perspective (Task I), heights (Task VI)", "high", "Stands on the level of the pavement, 5.95 tiles in front of its first joint.")

# ================================================================ camera, sun, sky
sc = bpy.context.scene
cam = bpy.data.cameras.new("Observer's eye")
co = bpy.data.objects.new("Observer's eye", cam)
sc.collection.objects.link(co)
co.location, co.rotation_euler = (0, -Z0, EYE_H), (math.pi / 2, 0, 0)
PW, PH = 2939, 4173
cam.sensor_fit = "VERTICAL"
cam.sensor_height = 36.0
cam.lens = D / PH * 36.0
cam.shift_x, cam.shift_y = (PW / 2 - (VX - 31)) / PH, ((VY - 17) - PH / 2) / PH
cam.clip_start, cam.clip_end = 0.05, 600
sc.camera = co
sun = bpy.data.lights.new("Daylight", "SUN")
sun.energy, sun.angle, sun.color = 2.5, math.radians(1.2), (1.0, 0.95, 0.86)
so = bpy.data.objects.new("Daylight", sun)
sc.collection.objects.link(so)
d3 = Vector((math.cos(math.radians(46)) * math.cos(math.radians(30)), math.sin(math.radians(46)) * math.cos(math.radians(30)), -math.sin(math.radians(30))))
so.rotation_euler = d3.to_track_quat("-Z", "Y").to_euler()
so.location = (-14, -16, 18)
wd = bpy.data.worlds.new("Sky")
sc.world = wd
wd.use_nodes = True
nt = wd.node_tree
bg = nt.nodes["Background"]
en = nt.nodes.new("ShaderNodeTexEnvironment")
en.image = bpy.data.images.load(str(HERE / "textures" / "sky.jpg"))
nt.links.new(en.outputs[0], bg.inputs[0])
bg.inputs[1].default_value = 1.0      # the sky shows in its own colours
fill = bpy.data.lights.new("Fill light", "SUN")                    # no such light is painted: it stands for the even light in which the painter shows the rooms
fill.energy, fill.use_shadow, fill.color = 1.45, False, (1.0, 0.97, 0.92)
fo = bpy.data.objects.new("Fill light", fill)
sc.collection.objects.link(fo)
fo.rotation_euler = Vector((0.3, 1.0, 0.5)).to_track_quat("-Z", "Y").to_euler()
fo.location = (-6, -18, 6)
sc.view_settings.view_transform = "Standard"
sc.render.resolution_x, sc.render.resolution_y = PW, PH
sc.unit_settings.system = "NONE"
n = sum(1 for o in bpy.data.objects if o.type == "MESH")
print("objects", n, "faces", sum(len(o.data.polygons) for o in bpy.data.objects if o.type == "MESH"), "assumed", sum(1 for o in bpy.data.objects if o.get("assumed")))

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
bpy.ops.export_scene.gltf(filepath=str(HERE / "model.glb"), export_format="GLB", export_image_format="WEBP", export_image_quality=86, export_yup=True, export_extras=True, export_apply=True, export_cameras=False, export_lights=False)
for m in bpy.data.materials:                                         # cut-outs and ornament bring their painted light and shade with them: half of their colour shines by itself
    if m.name.startswith(("card_", "o_", "m_coffer")):
        nt = m.node_tree
        b, t = nt.nodes["Principled BSDF"], next(n for n in nt.nodes if n.type == "TEX_IMAGE")
        h = nt.nodes.new("ShaderNodeHueSaturation")
        h.inputs["Value"].default_value = 0.62
        nt.links.new(t.outputs["Color"], h.inputs["Color"])
        nt.links.new(h.outputs["Color"], b.inputs["Base Color"])
        nt.links.new(t.outputs["Color"], b.inputs["Emission Color"])
        b.inputs["Emission Strength"].default_value = 0.42
bpy.ops.file.pack_all()
for im in bpy.data.images:                                          # the pictures are inside the file: keep only their names, not the folders of this computer
    rel = "//textures/" + Path(im.filepath.replace("\\", "/")).name
    im.filepath_raw = rel
    for pf in im.packed_files:
        pf.filepath = rel
bpy.context.preferences.filepaths.save_version = 0
out = HERE / "crivelli_model.blend"
bpy.ops.wm.save_as_mainfile(filepath=str(out), compress=False)
raw, home = out.read_bytes(), str(Path.home())
for h in {home, home.replace("\\", "/")}:                             # Blender notes the folders of the computer in the file; they are blotted out, at equal length
    raw = raw.replace(h.encode(), b"C:" + b"_" * (len(h.encode()) - 2))
out.write_bytes(zstandard.ZstdCompressor(level=12).compress(raw))
print("glb MB", round((HERE / "model.glb").stat().st_size / 1e6, 2), "blend MB", round((HERE / "crivelli_model.blend").stat().st_size / 1e6, 2))
