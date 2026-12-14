"""Task III: assemble elevation.json, the measured parts of the street side of the house.

Reads survey_reports/*.json (outlines, joint lists) and writes elevation.json.
Every number is a reading of the survey subagents, or a decision between two readings (noted here
and in README.md). draw.py draws from elevation.json only.

Usage: python build_elevation.py
"""
import json
from pathlib import Path

import numpy as np

import elev

OUT = Path(__file__).resolve().parent
R = {p.stem: json.loads(p.read_text(encoding="utf-8")) for p in (OUT / "survey_reports").glob("*.json")}
EL = {z: {e["id"]: e for e in r["elements"]} for z, r in R.items()}
SE = {z: {s["id"]: s for s in r["series"]} for z, r in R.items()}

E = []
FAR = 11.2            # far corner: the dark contour of the corner (11.15-11.23); the lit face ends at 11.06
TOP = 5.696           # top of the ground-storey wall face (underside of the grey bed moulding)
SLAB = 7.15           # top of the slab of the main cornice
CAP0, CAP = 8.095, 8.155      # string course over the parapet band
WALLTOP = 14.75       # top of the upper wall (14.71 at the far end section, 14.77-14.81 along the wall)
ROOF = 16.78


def cut(z):           # height at which the picture's top edge cuts the wall plane X = 2
    return 10.156 + 1.0022 * z


ALL = ("main", "window", "door", "entablature", "loggia", "small")
BIG = ("main", "window", "door", "entablature", "loggia")      # not in the small key drawing


def part(id, name, kind, shape, zh, X=2.0, seen="all", conf="high", note="", layers=ALL, src="", **kw):
    E.append(dict(id=id, name=name, kind=kind, shape=shape, zh=[[round(float(a), 3), round(float(b), 3)] for a, b in zh],
                  plane_X=round(float(X), 3), seen=seen, confidence=conf, note=note, source=src, layers=list(layers), **kw))


# ------------------------------------------------------------------ sections of the street face: [p, H]
ent = EL["entablature"]["ent_profile"]["zh"]          # wall 5.5 ... upper wall 9.2
roof = EL["roof-profile"]["rc_profile"]["zh"]         # 14.71 ... 16.78
roof = [[p, WALLTOP if h < 14.73 else h] for p, h in roof]
section = [[0, 0], [0, TOP]] + [q for q in ent if 5.6 < q[1] < 8.2][1:] + [[0, CAP], [0, WALLTOP]] + roof[1:] + [[0, ROOF]]


def envelope(sec, step=0.004):
    """Outermost p at each height: what a square-on view from the street shows."""
    hs = np.arange(0, 17.2, step)
    ps = np.zeros_like(hs)
    for (p0, h0), (p1, h1) in zip(sec[:-1], sec[1:]):
        lo, hi = min(h0, h1), max(h0, h1)
        m = (hs >= lo - 1e-9) & (hs <= hi + 1e-9)
        if hi - lo < 1e-9:
            ps[m] = np.maximum(ps[m], max(p0, p1))
        else:
            ps[m] = np.maximum(ps[m], p0 + (p1 - p0) * (hs[m] - h0) / (h1 - h0))
    keep = [0]
    for i in range(1, len(hs) - 1):
        if abs(ps[i] - ps[i - 1]) > 1e-6 or abs(ps[i + 1] - ps[i]) > 1e-6:
            keep.append(i)
    keep.append(len(hs) - 1)
    return [[round(float(hs[i]), 3), round(float(ps[i]), 3)] for i in keep]


profile_street = envelope(section)

# ------------------------------------------------------------------ outline of the house in the side view
ne = EL["roof-profile"]["ne_silhouette"]["zh"]
near = [q for q in ne if q[0] <= 0.0 and q[1] <= 9.96]            # (-0.135, 0) ... (-0.02, 9.95)
near_seen = near + [[-0.02, 10.13]]
near_top = [[-0.02, 10.13], [0.0, WALLTOP]] + [[-p, h] for p, h in roof[1:]]
silhouette = near_seen + near_top[1:] + [[FAR, ROOF], [FAR, 0.0]]

# ------------------------------------------------------------------ ground and step
part("pavement", "Pavement of the street (H 0)", "ground", "line", [(-0.29, 0), (13.3, 0)], src="roof-profile ne_kerb; Task II")
part("step", "Step at the front of the scene, with the inscription band", "ground", "line", [(-0.29, 0), (-0.29, -0.55)],
     note="The pavement ends at Zr -0.29 and drops; plain grey band to -0.10, dark-green inscription band -0.10 to -0.41, cut by the picture's bottom edge at about -0.55.", src="roof-profile ne_kerb")
part("room_floor", "Edge of the floor of the Virgin's room", "ground", "line", [(-0.03, 0.104), (0.0, 0.104)], note="Riser at Zr -0.03, floor 0.104 above the pavement.", src="roof-profile ne_floor", no_overlay=1)

# ------------------------------------------------------------------ ground storey
m = EL["masonry"]
part("wall_ground", "Ground-storey wall face", "wall", "rect", [(0, 0), (FAR, TOP)], nofill=1, src="masonry wall_face",
     note="Flat ashlar face in the plane X = 2.0. Near corner read at Zr 0.01-0.05, far corner 11.03-11.27.")
part("plinth_near", "Plinth course, near part", "band", "rect", [(0.505, 0), (6.29, 0.391)], nofill=1, src="masonry plinth_near", note="Flush with the wall, no moulding, no vertical joints seen.")
part("plinth_far", "Plinth course, far part", "band", "rect", [(8.87, 0), (9.88, 0.391)], nofill=1, conf="medium", src="masonry plinth_far")
part("top_course", "Plain top course", "band", "rect", [(0.505, 5.558), (9.945, TOP)], nofill=1, src="masonry top_band")
q = [[0.0 if abs(a - 0.03) < 1e-6 else a, b] for a, b in m["quoins_near"]["zh"]]
q[-1][1] = q[-2][1] = TOP
part("quoins_near", "Quoin chain at the near corner (19 blocks)", "band", "polygon", q, nofill=1, src="masonry quoins_near")
q = [[FAR if abs(a - 11.06) < 1e-6 else a, b] for a, b in m["quoins_far"]["zh"]]
q[-1][1] = q[-2][1] = TOP
part("quoins_far", "Quoin chain at the far corner (19 blocks, painted 2.4 times too long)", "band", "polygon", q, nofill=1, conf="medium", src="masonry quoins_far")

# window
o = EL["openings"]
part("win_brown_course", "Window sill: red-brown course with a scrolled section", "sill", "rect", [(1.01, 1.937), (2.82, 2.154)], X=1.704, fill=[176, 120, 90],
     note="Stands out 0.296; painted to Zr 3.12 at the far end.", conf="medium", src="openings sill_course_*")
part("win_ovolo", "Window sill: grey ovolo", "sill", "polygon", o["sill_ovolo"]["zh"], X=1.66, fill=[205, 205, 205], conf="medium", src="openings sill_ovolo")
part("win_sill", "Window sill: white slab", "sill", "rect", [(0.856, 2.258), (2.95, 2.31)], X=1.613, note="0.052 thick, 0.387 out.", src="openings sill_slab")
part("win_frame", "Street window: stone frame", "frame", "rect", [(0.988, 2.31), (2.832, 5.559)], src="openings win_frame")
part("win_lintel_joint", "Street window: joint under the lintel", "frame", "line", [(0.988, 5.239), (2.832, 5.239)], width=1, src="openings win_lintel")
part("win_opening", "Street window: opening", "opening", "rect", [(1.485, 2.31), (2.325, 5.239)], src="openings win_opening")
part("jar", "Jar on the sill", "object", "polygon", o["pot"]["zh"], X=1.93, conf="low", fill=[240, 240, 232], layers=BIG, src="openings pot")
part("jar_band", "Yellow band of the jar", "object", "rect", [(1.635, 2.735), (1.925, 2.788)], X=1.93, conf="medium", fill=[225, 190, 80], layers=("window",), src="openings pot_band")
part("plant_stem", "Stem of the plant", "object", "line", [(1.78, 2.975), (1.78, 3.12)], X=1.93, layers=BIG, src="openings plant_stem")
part("plant", "Head of the plant", "object", "polygon", o["plant_crown"]["zh"], X=1.93, conf="low", fill=[150, 190, 150], layers=BIG, src="openings plant_crown")
UP = [1.245, 1.758, 2.173, 2.479, 2.693]
HB = [5.11, 4.797, 4.478, 4.168, 3.853, 3.55, 3.234, 2.936, 2.625]
for i, h in enumerate(HB):
    part(f"grille_h{i + 1}", "Grille: horizontal bar", "bar", "line", [(UP[0], h), (UP[-1], h)], X=1.705, width=2, layers=BIG, src="openings grille_hbar_H")
for i, z in enumerate(UP):
    part(f"grille_u{i + 1}", "Grille: upright bar", "bar", "line", [(z, 2.31), (z, 5.434)], X=1.705, src="openings grille_upright_Zr")
part("grille_eyes", "Grille: eyes where the bars cross", "bar", "points", [(z, h) for h in HB for z in UP], X=1.705, layers=("window",), conf="medium", src="openings grille_eyes")

# door
part("door_frame", "Street door: stone frame", "frame", "rect", [(6.29, 0.0), (8.87, 5.55)], src="openings door_frame")
part("door_threshold", "Street door: threshold stone", "frame", "line", [(6.29, 0.13), (8.87, 0.13)], width=1, conf="medium", src="openings door_threshold")
part("door_lintel_joint", "Street door: joint under the lintel", "frame", "line", [(6.29, 5.295), (8.87, 5.295)], width=1, src="openings door_lintel")
part("door_opening", "Street door: opening", "opening", "rect", [(7.15, 0.13), (8.235, 5.295)], src="openings door_opening")

# what stands in front of the wall in the painting
part("hid_model", "Hidden in the painting by the model of the town", "hidden", "polygon", m["hidden_town_model"]["zh"], seen="none", conf="medium", nofill=1, layers=("main", "door"), src="masonry hidden_town_model", no_overlay=1)
part("hid_mitre", "Hidden in the painting by the mitre", "hidden", "polygon", [[FAR if a > 11 else a, b] for a, b in m["hidden_mitre"]["zh"]], seen="none", conf="medium", nofill=1, layers=("main",), src="masonry hidden_mitre", no_overlay=1)
part("hid_cope", "Hidden in the painting by the cope", "hidden", "polygon", [[FAR if a > 11 else a, b] for a, b in m["hidden_cope"]["zh"]], seen="none", conf="medium", nofill=1, layers=("main",), src="masonry hidden_cope", no_overlay=1)

# ------------------------------------------------------------------ entablature: one level line at each arris
members = [  # H, p, near end (None = mitred round the corner: -p), name
    (5.696, 0.05, 0.2, "bed moulding, underside"), (5.794, 0.144, 0.2, "bed moulding, top"), (5.824, 0.146, None, "small frieze, foot"),
    (6.008, 0.146, None, "small frieze, top"), (6.036, 0.185, None, "fillet"), (6.110, 0.297, None, "leaf moulding, top"),
    (6.167, 0.33, None, "lower corona, top"), (6.349, 0.062, None, "main frieze, foot"), (6.917, 0.062, None, "main frieze, top"),
    (6.946, 0.075, None, "astragal, top"), (6.978, 0.213, None, "egg-and-dart, top"), (7.019, 0.22, None, "fascia, top"),
    (7.092, 0.29, None, "corona, top"), (7.093, 0.68, None, "slab, lower edge"), (SLAB, 0.682, None, "slab, top"),
    (CAP0, 0.335, None, "string course, lower edge"), (CAP, 0.345, None, "string course, top"),
]
for h, p, z0, name in members:
    seen = "none" if abs(h - 6.349) < 1e-6 else "all"
    part(f"ent_{h:.3f}", "Entablature: " + name, "moulding", "line", [(-p if z0 is None else z0, h), (FAR, h)], X=2 - p, seen=seen, conf="medium", width=2 if h in (SLAB, CAP) else 1,
         src="entablature ent_profile", note="Mitred round the near corner." if z0 is None else "Stops 0.2 short of the near corner; does not turn it.")
en = EL["entablature"]
part("hole_rim", "Golden rim of the hole of the ray", "relief", "polygon", en["ent_hole_rim"]["zh"], X=1.938, seen="part", conf="medium", fill=[226, 190, 90],
     note="0.77 across and 0.57 high as painted: not a ring of even width. Lower third hidden behind the lower cornice.", src="entablature ent_hole_rim")
part("hole", "Hole of the golden ray in the frieze", "opening", "polygon", en["ent_hole_opening"]["zh"], X=1.938, seen="part", conf="medium", fill=[70, 50, 40],
     note="Circle of diameter 0.38, centre Zr 1.69, H 6.565; only the part above H 6.487 is seen.", src="entablature ent_hole_opening")

# parapet band above the slab, seen only at the near corner
part("parapet_corner_strip", "Parapet band: white corner strip", "frame", "rect", [(-0.05, SLAB), (0.16, CAP0)], X=1.95, seen="part", conf="low", layers=BIG, src="entablature ent_dado; roof-profile ne_parapet")
part("parapet_panel", "Parapet band: pink panel (seen to Zr 1.0)", "band", "rect", [(0.16, SLAB), (1.0, CAP0)], X=1.95, seen="part", conf="low", fill=[226, 196, 180], layers=BIG, src="entablature ent_dado",
     note="A small pale relief figure at Zr 0.33-0.41, H 7.79-7.97. Beyond Zr 1.0 the band is hidden behind the slab's edge.")
part("parapet_figure", "Parapet band: small relief figure", "relief", "rect", [(0.33, 7.79), (0.41, 7.97)], X=1.95, conf="low", layers=("entablature", "loggia"), src="entablature ent_dado")

# ------------------------------------------------------------------ upper storey
u = EL["upper"]
part("wall_upper", "Upper-storey wall face", "wall", "rect", [(0, CAP), (FAR, WALLTOP)], nofill=1, seen="part", src="upper wall_face",
     note="Seen from H 9.0 (the string course hides its foot) and below the line H = 10.16 + Zr (top edge of the picture).")
# loggia return: corner pier, side opening, end of the wall dressed as a pier. Read in the plane of the corner arris (X 1.97).
part("side_opening", "Opening of the loggia toward the street", "opening", "polygon", [(0.29, CAP), (1.27, CAP), (1.27, 11.2), (1.19, cut(1.19) - 0.08), (0.29, cut(0.29) - 0.08)], X=1.97, seen="part", conf="medium",
     fill=[185, 185, 190], src="roof-profile ne_side_opening; upper side_opening", note="0.98 wide (0.96-1.09 by the plane assumed). Its head is above the picture's top edge; the far jamb is upright to H 11.2 and then begins to curve.")
part("corner_pier", "Corner pier of the loggia", "pier", "rect", [(0.0, CAP), (0.29, 9.84)], X=1.97, seen="part", conf="medium", src="roof-profile ne_pier; upper corner_pier", note="0.29-0.30 deep on the street, 0.40 wide on the front.")
part("corner_impost", "Impost of the corner pier", "pier", "polygon", [(-0.04, 9.84), (-0.04, 9.86), (-0.10, 9.90), (-0.10, 9.95), (0.39, 9.95), (0.39, 9.90), (0.33, 9.86), (0.33, 9.84)], X=1.85, seen="part", conf="low",
     fill=[200, 200, 200], src="roof-profile ne_impost", note="Top 9.92-9.96 (10.04 if read flat in the front plane). Overhang into the opening hidden; drawn as on the front.", no_overlay=1)
part("corner_above", "Wall above the corner impost", "pier", "rect", [(0.0, 9.95), (0.29, 10.13)], X=1.97, seen="part", conf="medium", src="roof-profile ne_wall_above")
part("wall_end_band", "End of the upper wall, dressed as a pier, with the band round the opening", "pier", "polygon",
     [(1.27, CAP), (1.52, CAP), (1.52, 11.4), (1.46, cut(1.46) - 0.02), (1.19, cut(1.19) - 0.08), (1.27, 11.2)], X=1.97, seen="part", conf="medium", src="upper arch_band, wall_end_pier; roof-profile ne_far_pier",
     note="Band 0.22-0.30 wide; its joints fan like voussoirs although the band is straight for 0.9 tile.")
for i, h in enumerate([10.51, 10.73, 10.96, 11.14]):
    part(f"band_joint_{i}", "Joint of the band", "band", "line", [(1.27, h), (1.52, h + [0.02, 0.11, 0.18, 0.21][i])], X=1.97, conf="low", width=1, layers=("loggia", "main"), src="upper arch_band_joints", no_overlay=1)
part("wall_end_impost", "Impost of the wall-end pier (painted 0.1-0.2 higher than the corner one)", "pier", "polygon",
     [(1.13, 9.95), (1.13, 9.97), (1.19, 10.01), (1.19, 10.06), (1.58, 10.06), (1.58, 9.95)], X=1.85, seen="part", conf="low", fill=[200, 200, 200], src="roof-profile ne_far_pier; upper wall_end_capital", no_overlay=1)
# windows: plain stone frames set 0.06 behind the wall face
for k, (r0, r1, o0, o1, top) in enumerate([(2.75, 5.15, 3.62, 4.54, 12.70), (6.31, 9.23, 7.45, 8.59, 12.68)]):
    n = k + 1
    part(f"w{n}_recess", f"Upper window {n}: recess with the stone frame", "frame", "polygon", [(r0, 9.0), (r0, top), (r1, top), (r1, 9.0)], X=2.0, seen="part", src=f"upper w{n}_recess, w{n}_frame", open=1,
         note="Frame set 0.06 behind the wall face. Bottom hidden behind the string course.")
    part(f"w{n}_opening", f"Upper window {n}: opening", "opening", "polygon", [(o0, 9.0), (o0, 11.81), (o1, 11.81), (o1, 9.0)], X=2.06, seen="part", conf="medium", src=f"upper w{n}_opening", open=1)
    part(f"w{n}_lintel_joint", f"Upper window {n}: joint under the lintel", "frame", "line", [(r0, 11.81), (o0, 11.81)], X=2.06, width=1, src=f"upper w{n}_lintel_joint", no_overlay=1)
    part(f"w{n}_lintel_joint_b", f"Upper window {n}: joint under the lintel", "frame", "line", [(o1, 11.81), (r1, 11.81)], X=2.06, width=1, src=f"upper w{n}_lintel_joint")
# pole and brackets
part("pole", "Long wooden pole", "pole", "rect", [(1.71, 9.89), (11.18, 9.97)], X=1.72, conf="medium", src="upper pole", note="0.08 thick, 0.28 out from the wall, level at H 9.93.")
for i, (z, hb, hs) in enumerate([(2.43, 9.93, 9.73), (5.87, 10.01, 9.81), (9.64, 9.96, 9.71)]):
    part(f"bracket_{i + 1}", "Iron bracket: stay on the wall", "bracket", "line", [(z, hb), (z, hs)], X=2.0, conf="medium", src=f"upper bracket_{i + 1}",
         note="In the side view the bar is seen end-on; it runs 0.40-0.46 out from the wall, with a U cradle for the pole and a stay to the wall 0.20-0.25 below.")
    part(f"cradle_{i + 1}", "Iron bracket: cradle of the pole", "bracket", "line", [(z - 0.06, 9.97), (z - 0.06, 9.87), (z + 0.06, 9.87), (z + 0.06, 9.97)], X=1.72, conf="medium", src=f"upper bracket_{i + 1}", layers=BIG, no_overlay=1)
# gilded winged heads
for i in (1, 2, 3):
    part(f"relief_{i}", "Gilded winged head", "relief", "polygon", u[f"relief_{i}"]["zh"], X=2.0, conf="low", src=f"upper relief_{i}",
         note="Centre, wing tips and projection (0.15) measured; the outline is schematic: the wall is seen 7 degrees from edge-on.")
    c = {1: 4.70, 2: 6.42, 3: 8.62}[i]
    part(f"relief_head_{i}", "Gilded winged head: the head", "relief", "polygon", [(c + 0.14 * np.cos(a), 13.5 + 0.14 * np.sin(a)) for a in np.linspace(0, 2 * np.pi, 13)[:-1]], X=1.86, conf="low",
         fill=[226, 190, 90], layers=BIG, src=f"upper relief_{i}", no_overlay=1)

# ------------------------------------------------------------------ roof cornice: level lines, seen only beyond where the picture's top cuts them
edges = [(WALLTOP + 0.005, 0.058, 4.55, "first fascia, lower edge"), (14.98, 0.056, 4.81, "first fascia, top"), (14.981, 0.25, 4.82, "second fascia, lower edge"),
         (15.72, 0.252, 5.55, "second fascia, top"), (15.80, 0.922, 5.61, "crowning fascia, lower edge"), (ROOF, 0.946, 6.61, "crowning fascia, top")]
for h, p, zc, name in edges:
    part(f"roof_{h:.3f}_unseen", "Roof cornice: " + name + " (above the picture, continued)", "moulding", "line", [(-p, h), (zc, h)], X=2 - p, seen="none", conf="low", width=1, src="roof-profile rc_near_unseen", no_overlay=1)
    part(f"roof_{h:.3f}", "Roof cornice: " + name, "moulding", "line", [(zc, h), (FAR, h)], X=2 - p, conf="high", width=2 if h == ROOF else 1, src="roof-profile rc_profile, rc_top_cut")

# ------------------------------------------------------------------ outline
part("outline_near", "Near end: what stands in front of the front wall (pilaster, entablature, parapet, pier)", "outline", "line", near_seen, conf="medium", src="roof-profile ne_silhouette", no_overlay=1,
     note="Pilaster shaft 0.088 out, its plinth 0.135; capital horn drawn at 0.36 (0.15-0.54); entablature as on the street side; rail 0.35 (0.18-0.35).")
part("outline_near_top", "Near end above the picture's top edge (assumed)", "outline", "line", near_top, seen="none", conf="low", src="assumed", no_overlay=1,
     note="Not painted. The corner is continued upright and the roof cornice is assumed to turn the corner with the same section.")
part("outline_far", "Far end of the house", "outline", "line", [(FAR, 0), (FAR, ROOF)], conf="medium", src="masonry far_corner; upper far_corner; roof-profile rc_far_end", no_overlay=1)
part("outline_top", "Top of the roof cornice", "outline", "line", [(-0.946, ROOF), (6.61, ROOF)], seen="none", conf="low", src="roof-profile", no_overlay=1)

# ------------------------------------------------------------------ what the picture does not show
not_seen = [
    dict(zh=[[-0.95, cut(-0.95)], [4.6, WALLTOP], [4.82, 14.98], [5.55, 15.72], [5.61, 15.80], [6.61, ROOF], [-0.95, ROOF]], label="above the top edge of the picture:\nnot painted, continued by assumption", label_at=[1.9, 14.1]),
    dict(zh=[[-0.33, 6.167], [FAR, 6.167], [FAR, 6.487], [-0.062, 6.487], [-0.062, 6.349], [-0.186, 6.251]], step=6),
    dict(zh=[[1.0, SLAB], [FAR, SLAB], [FAR, CAP0], [1.0, CAP0]], step=6),
    dict(zh=[[1.52, CAP], [FAR, CAP], [FAR, 9.0], [1.52, 9.0]], step=6, label="hidden behind the string course and the cornice slab", label_at=[6.2, 8.58]),
]
# places where the straightened painting shows something that is not the surface there
false_regions = [
    dict(poly=[[-1.6, -0.7], [0.0, -0.7], [0.0, 17.2], [-1.6, 17.2]], why="in front of the front wall: nothing of the street side"),
    dict(poly=m["hidden_sill_bracket"]["zh"], why="displaced picture of the sill and its course", fill="ground"),
    dict(poly=[[0.86, 1.6], [5.2, 1.6], [5.2, 2.31], [0.86, 2.31]], why="displaced picture of the sill and its shadow", fill="ground"),
    dict(poly=[[2.832, 2.0], [4.4, 2.0], [4.4, 5.68], [2.832, 5.68]], why="displaced picture of the grille", fill="ground"),
    dict(poly=[[0.9, 5.559], [4.4, 5.559], [4.4, TOP], [0.9, TOP]], why="displaced picture of the top of the grille", fill="ground"),
    dict(poly=[[3.1, 0.391], [6.29, 0.391], [6.29, 1.2], [3.1, 1.2]], why="the model of the town is in front", fill="ground"),
    dict(poly=[[3.1, 0.0], [6.29, 0.0], [6.29, 0.391], [3.1, 0.391]], why="the model of the town is in front (plinth)"),
    dict(poly=[[9.3, 1.4], [FAR, 1.4], [FAR, 2.5], [9.3, 2.5]], why="the mitre is in front", fill="ground"),
    dict(poly=[[9.9, 0.0], [FAR, 0.0], [FAR, 0.391], [9.9, 0.391]], why="the cope is in front"),
    dict(poly=[[-0.4, 6.167], [FAR + 0.2, 6.167], [FAR + 0.2, 6.487], [-0.4, 6.487]], why="hidden behind the lower cornice"),
    dict(poly=[[-0.8, SLAB + 0.004], [FAR + 0.2, SLAB + 0.004], [FAR + 0.2, CAP0 - 0.004], [-0.8, CAP0 - 0.004]], why="parapet band: hidden behind the slab"),
    dict(poly=[[-0.8, CAP + 0.004], [1.52, CAP + 0.004], [1.52, 11.9], [-0.8, 11.9]], why="loggia return: drawn from the measured numbers"),
    dict(poly=[[1.52, CAP + 0.004], [FAR + 0.2, CAP + 0.004], [FAR + 0.2, 9.15], [1.52, 9.15]], why="foot of the upper wall: hidden behind the string course"),
    dict(poly=[[1.52, 10.80], [FAR, 10.80], [FAR, 11.16], [1.52, 11.16]], why="displaced picture of the pole", fill="upper"),
    dict(poly=[[1.52, 9.6], [3.9, 9.6], [3.9, 10.8], [1.52, 10.8]], why="displaced pictures of bracket 1 and of the impost", fill="upper"),
    dict(poly=[[5.7, 9.6], [7.6, 9.6], [7.6, 10.8], [5.7, 10.8]], why="displaced picture of bracket 2", fill="upper"),
    dict(poly=[[9.4, 9.5], [FAR, 9.5], [FAR, 10.8], [9.4, 10.8]], why="displaced picture of bracket 3", fill="upper"),
    dict(poly=[[4.3, 9.15], [5.9, 9.15], [FAR, 12.9], [FAR, 14.2], [10.9, 14.2]], why="the golden ray passes in front", fill="upper"),
    dict(poly=[[3.9, 13.05], [10.4, 13.05], [10.4, 14.45], [3.9, 14.45]], why="displaced pictures of the winged heads", fill="upper"),
    dict(poly=[[9.23, 9.15], [FAR + 0.2, 9.15], [FAR + 0.2, WALLTOP], [9.23, WALLTOP]], why="far end of the upper wall: blurred, joints continued", fill="upper"),
]
masonry = {
    "ground": {"joints_H": SE["masonry"]["bed_joints"]["values"], "top": 5.558,
               "perpends": [0.699, 1.246, 1.829, 2.484, 3.314, 4.069, 4.969, 5.791, 6.7, 7.7, 8.7, 9.54, 10.5],
               "note": "Bed joints as measured (35 courses). Upright joints after course 07 of the survey, the alternate courses half a block on: the painted blocks lengthen with depth."},
    "upper": {"joints_H": SE["upper"]["bed_joints"]["values"][:-1], "top": WALLTOP,
              "perpends": [1.75, 2.02, 2.33, 2.6] + SE["upper"]["perpends_above_windows"]["values"],
              "note": "Bed joints as measured in the far half. Upright joints after the course above the window heads."},
}

# ------------------------------------------------------------------ dimensions drawn on the sheets
dimensions = {
    "main": [
        dict(t="hchain", z=[0, 0.988, 2.832, 6.29, 8.87, FAR], at_h=0, off=34, above=False, witness=[[0.988, 2.31], [2.832, 2.31]]),
        dict(t="h", z=[0, FAR], at_h=0, off=72, above=False),
        dict(t="hchain", z=[0.29, 1.27, 2.75, 5.15, 6.31, 9.23, FAR], at_h=12.98),
        dict(t="vchain", h=[0, TOP, SLAB, CAP, WALLTOP, ROOF], at_z=FAR + 0.3, off=22),
        dict(t="v", h=[0, ROOF], at_z=FAR + 0.3, off=84),
        dict(t="vchain", h=[CAP, 9.93, 11.81, 12.70, WALLTOP], at_z=10.62),
        dict(t="vchain", h=[0, 2.31, 5.559], at_z=3.25),
        dict(t="v", h=[0, 5.55], at_z=9.2),
    ],
    "window": [
        dict(t="hchain", z=[0.988, 1.485, 2.325, 2.832], at_h=1.86),
        dict(t="h", z=[0.856, 2.95], at_h=1.86, off=38, above=False, witness=[[0.856, 2.258], [2.95, 2.258]]),
        dict(t="vchain", h=[1.937, 2.31, 5.239, 5.559], at_z=3.12),
        dict(t="v", h=[2.31, 5.434], at_z=0.66, left=True),
        dict(t="hchain", z=UP, at_h=5.434, off=-22),
    ],
    "door": [
        dict(t="hchain", z=[6.29, 7.15, 8.235, 8.87], at_h=0, off=30, above=False),
        dict(t="h", z=[6.29, 8.87], at_h=0, off=62, above=False),
        dict(t="vchain", h=[0, 0.13, 5.295, 5.55], at_z=9.1),
    ],
    "entablature": [
        dict(t="vchain", h=[TOP, 5.824, 6.008, 6.167, 6.349, 6.917, SLAB], at_z=2.62),
        dict(t="vchain", h=[SLAB, CAP0, CAP], at_z=2.62),
        dict(t="v", h=[TOP, SLAB], at_z=2.98),
        dict(t="h", z=[1.50, 1.88], at_h=6.30, above=False, text="0.38"),
    ],
    "loggia": [
        dict(t="hchain", z=[0, 0.29, 1.27, 1.52, 2.75, 3.62, 4.54, 5.15], at_h=8.62),
        dict(t="vchain", h=[CAP, 9.84, 9.95], at_z=-0.55, left=True),
        dict(t="vchain", h=[CAP, 9.93, 11.81, 12.70], at_z=5.55),
        dict(t="h", z=[2.43, 5.87], at_h=9.93, off=26, above=False),
    ],
    "small": [],
}
labels = {
    "main": [
        dict(at=[1.69, 6.6], text="hole of the golden ray\n0.38 across, centre Zr 1.69, H 6.57", leader=[-150, 36], anchor="rm"),
        dict(at=[2.0, 3.9], text="window, iron grille\n0.30 out from the wall", leader=[150, 10]),
        dict(at=[7.7, 2.6], text="doorway", bare=1),
        dict(at=[7.2, 9.93], text="pole on three iron brackets, 0.28 out, H 9.93", leader=[10, -52], anchor="md"),
        dict(at=[6.42, 13.5], text="three gilded winged heads, centres at H 13.5", leader=[40, -58], anchor="ld"),
        dict(at=[8.6, 16.3], text="roof cornice, 0.95 out", bare=1),
        dict(at=[5.6, 7.12], text="cornice slab, 0.68 out", leader=[90, -42], anchor="ld"),
        dict(at=[0.78, 10.2], text="loggia: open to the street,\n0.98 wide; head not painted", leader=[-120, 40], anchor="rm"),
        dict(at=[4.7, 0.55], text="hidden in the painting by the model of the town", leader=[40, 70], anchor="la", colour=[120, 120, 120]),
        dict(at=[10.4, 2.0], text="hidden by\nthe mitre", bare=1, colour=[120, 120, 120]),
        dict(at=[-0.29, -0.3], text="step with the\ninscription band", leader=[-36, 40], anchor="ma", colour=[120, 120, 120]),
        dict(at=[12.98, 3.0], text="beyond the\ncorner: the\narchway over\nthe street\n(another\nbuilding)", bare=1, colour=[120, 120, 120]),
    ],
    "window": [
        dict(at=[1.9, 3.4], text="plant in a jar", leader=[150, -120], colour=[40, 120, 60]),
        dict(at=[2.4, 2.03], text="red-brown course", leader=[120, 60]),
        dict(at=[2.693, 4.478], text="5 uprights,\n9 bars 0.31 apart", leader=[36, -70], anchor="la"),
    ],
    "door": [dict(at=[6.72, 2.9], text="jamb\n0.86", bare=1), dict(at=[8.55, 2.9], text="jamb\n0.64", bare=1)],
    "entablature": [
        dict(at=[0.9, 5.745], text="grey bed moulding (street side only)", leader=[180, 78], anchor="la"),
        dict(at=[0.45, 5.92], text="small frieze: lyres and buds", leader=[-90, 40], anchor="ra"),
        dict(at=[-0.2, 6.14], text="lower corona, 0.33 out", leader=[-60, 30], anchor="ra"),
        dict(at=[0.6, 6.7], text="main frieze", leader=[-150, -10], anchor="rm"),
        dict(at=[1.2, 6.965], text="egg-and-dart", leader=[190, -62], anchor="ld"),
        dict(at=[-0.5, 7.12], text="slab, 0.68 out", leader=[-20, -50], anchor="md"),
        dict(at=[0.6, 7.6], text="parapet band (seen to Zr 1.0)", leader=[120, -30], anchor="lm"),
        dict(at=[2.0, 8.125], text="string course, 0.35 out", leader=[30, -34], anchor="ld"),
    ],
    "loggia": [
        dict(at=[0.78, 9.3], text="open", bare=1),
        dict(at=[3.2, 10.6], text="frame", bare=1), dict(at=[4.08, 10.6], text="opening", bare=1, colour=[255, 255, 255]),
        dict(at=[2.43, 9.83], text="bracket", leader=[-20, 60], anchor="ma"),
    ],
    "small": [],
}
details = [
    dict(layer="window", title="A. Street window with its iron grille", z=[0.45, 3.7], h=[1.62, 5.95], s=215, sub="frame 1.84 x 3.25, opening 0.84 x 2.93; sill 0.39 out, grille 0.30 out"),
    dict(layer="door", title="B. Street doorway", z=[5.85, 9.75], h=[-0.62, 5.95], s=128, sub="frame 2.58 x 5.55, opening 1.09 x 5.17"),
    dict(layer="entablature", title="C. Entablature and parapet band at the near corner", z=[-1.15, 3.35], h=[5.5, 8.45], s=235, tick=0.5, sub="grey line work: the painting, each band straightened in its own plane"),
    dict(layer="loggia", title="D. Loggia return, near upper window, pole", z=[-1.3, 6.3], h=[8.0, 13.15], s=112, tick=1.0, tick_label=1.0, sub="the picture's top edge cuts this part of the wall"),
]
sections = [
    dict(title="E. Section of the entablature", h=[5.5, 8.45], s=235, marks=[[5.794, 0.144], [6.167, 0.33], [6.6, 0.062], [7.092, 0.29], [SLAB, 0.682], [CAP, 0.345]]),
    dict(title="F. Section of the roof cornice", h=[14.4, 17.0], s=120, marks=[[14.98, 0.058], [15.72, 0.25], [ROOF, 0.946]]),
]
plane_views = [
    dict(title="Grille and sill: plane 0.30 in front of the wall", X=1.705, z=[0.4, 3.6], h=[1.6, 5.9], s=150),
    dict(title="Pole: plane 0.28 in front of the wall", X=1.72, z=[1.0, 12.0], h=[9.2, 10.7], s=62, grid=1.0),
    dict(title="Edge of the cornice slab: plane 0.68 in front of the wall", X=1.318, z=[-1.0, 12.0], h=[6.6, 7.6], s=62, grid=1.0),
    dict(title="Crowning fascia of the roof cornice: plane 0.94 in front of the wall", X=1.06, z=[4.0, 12.0], h=[15.2, 17.4], s=62, grid=1.0),
]
overlay_crops = [dict(crop=[850, 17, 1720, 2250], scale=1.25, title="upper part"), dict(crop=[850, 2200, 1720, 4190], scale=1.25, title="lower part")]
front_crop = dict(crop=[1440, 990, 2200, 1760], title="The same entablature on the front of the house",
                  sub="A piece of the painting as it is: here the mouldings and both friezes are seen square-on (about 385 px per tile).")


# ------------------------------------------------------------------ dimensions and proportions for the table
def as_is(z, h, X=2.0):
    """The same painted point read with the camera as it is (no lean): depth and height on the plane X."""
    x, y = elev.project(X, z, h)
    return [round(float(v), 2) for v in elev.on_wall(x, y, X0=X, lean=0.0)]


M = []


def meas(key, what, value, sure="", group="", alt=None):
    d = dict(key=key, what=what, value=round(float(value), 3), sure=sure, group=group)
    if alt is not None:
        d["camera_as_is"] = alt
    M.append(d)


top_as_is = as_is(FAR, ROOF, 2 - 0.946)[1]
meas("length", "Length of the street side (near corner to far corner)", FAR, "11.03-11.27", "whole", as_is(FAR, 0)[0])
meas("height", "Height to the top of the roof cornice", ROOF, "+-0.1; rests on the lean", "whole", top_as_is)
meas("h_ground", "Ground-storey wall, pavement to bed moulding", TOP, "+-0.01", "whole", as_is(5.0, TOP)[1])
meas("h_ent", "Entablature, wall top to top of the cornice slab", SLAB - TOP, "+-0.02", "whole")
meas("h_parapet", "Parapet band with its string course", CAP - SLAB, "+-0.05", "whole")
meas("h_upper", "Upper wall, string course to roof cornice", WALLTOP - CAP, "+-0.05", "whole", round(as_is(8.0, WALLTOP)[1] - as_is(8.0, CAP)[1], 2))
meas("h_roof", "Roof cornice, height", ROOF - WALLTOP, "+-0.05", "whole")
meas("p_roof", "Roof cornice, projection", 0.946, "+-0.02", "whole")
meas("p_slab", "Cornice slab, projection", 0.682, "0.67-0.69", "whole")
meas("slab_top", "Top of the cornice slab above the pavement", SLAB, "+-0.02", "whole", as_is(1.0, SLAB, 2 - 0.682)[1])
meas("plinth", "Plinth course, height", 0.391, "+-0.005", "ground")
meas("course", "Masonry course, mean height (35 courses)", (5.558 - 0.391) / 35, "0.07-0.23", "ground")
meas("corner_win", "Near corner to window frame", 0.988, "+-0.01", "ground")
meas("win_fw", "Window frame, width", 2.832 - 0.988, "+-0.02", "ground")
meas("win_fh", "Window frame, height", 5.559 - 2.31, "+-0.01", "ground")
meas("win_ow", "Window opening, width", 0.84, "+-0.01", "ground")
meas("win_oh", "Window opening, height", 5.239 - 2.31, "+-0.01", "ground")
meas("sill_h", "Window sill top above the pavement", 2.31, "+-0.005", "ground")
meas("sill_p", "Window sill, projection", 0.387, "0.376-0.387", "ground")
meas("grille_p", "Grille, projection (bar axes)", 0.295, "0.29-0.30", "ground")
meas("grille_h", "Grille, height", 5.434 - 2.31, "+-0.01", "ground")
meas("win_door", "Wall between window frame and door frame", 6.29 - 2.832, "+-0.03", "ground")
meas("door_fw", "Door frame, width", 8.87 - 6.29, "+-0.05", "ground")
meas("door_fh", "Door frame, height", 5.55, "+-0.01", "ground")
meas("door_ow", "Door opening, width", 8.235 - 7.15, "+-0.03", "ground")
meas("door_oh", "Door opening, height", 5.295 - 0.13, "+-0.01", "ground")
meas("door_far", "Door frame to far corner", FAR - 8.87, "2.19-2.40", "ground")
meas("frieze", "Main frieze, height", 6.917 - 6.349, "+-0.01", "entablature")
meas("hole", "Hole of the ray, diameter", 0.38, "+-0.02", "entablature")
meas("hole_z", "Hole of the ray, centre from the near corner", 1.69, "+-0.02", "entablature")
meas("hole_h", "Hole of the ray, centre above the pavement", 6.565, "+-0.02", "entablature")
meas("side_open", "Loggia opening toward the street, width", 0.98, "0.96-1.09", "upper")
meas("w1", "Near upper window, recess width", 2.40, "2.29-2.44", "upper")
meas("w2", "Far upper window, recess width", 2.92, "+-0.05", "upper")
meas("w1o", "Near upper window, opening width", 0.92, "+-0.04", "upper")
meas("w2o", "Far upper window, opening width", 1.14, "+-0.04", "upper")
meas("w_head", "Upper windows, opening head above the pavement", 11.81, "+-0.02", "upper", as_is(4.0, 11.81, 2.06)[1])
meas("w_top", "Upper windows, top of the frames above the pavement", 12.70, "+-0.03", "upper", as_is(4.0, 12.70)[1])
meas("pole_h", "Pole, height above the pavement", 9.93, "9.90-9.99", "upper", as_is(6.0, 9.93, 1.72)[1])
meas("pole_l", "Pole, length", 11.18 - 1.71, "+-0.3", "upper")
meas("relief_h", "Winged heads, centre above the pavement", 13.5, "+-0.05", "upper", as_is(6.4, 13.5)[1])
proportions = [
    dict(what="Length : height of the ground-storey wall", a="length", b="h_ground", near="2 : 1"),
    dict(what="Whole height : length", a="height", b="length", near="3 : 2"),
    dict(what="Entablature : ground-storey wall", a="h_ent", b="h_ground", near="1 : 4"),
    dict(what="Upper wall : ground-storey wall", a="h_upper", b="h_ground", near=""),
    dict(what="Roof cornice, height : projection", a="h_roof", b="p_roof", near=""),
    dict(what="Window frame, width : height", a="win_fw", b="win_fh", near="4 : 7"),
    dict(what="Window opening, width : height", a="win_ow", b="win_oh", near="2 : 7"),
    dict(what="Door frame, width : height", a="door_fw", b="door_fh", near=""),
    dict(what="Door opening, width : height", a="door_ow", b="door_oh", near="1 : 5"),
    dict(what="Door opening : window opening, width", a="door_ow", b="win_ow", near=""),
    dict(what="Far : near upper window, recess width", a="w2", b="w1", near="1 : 1 expected"),
    dict(what="Hole of the ray : height of the frieze", a="hole", b="frieze", near="2 : 3"),
]

out = dict(
    about="Side view (street elevation) of the house with the Virgin's room: the measured parts. Zr (depth from the house front) across, H (height above the pavement) up, in tiles. "
          "plane_X is the plane the part lies in (the street wall is X = 2.0; smaller = further out into the street). seen: all, part or none (not shown by the picture). "
          "source names the survey report and the element it comes from.",
    title="Side view of the house with the Virgin's room: the street side, in units of one pavement tile",
    subtitle="From the painting alone, drawn as a person standing in the street sees the wall: the house front is at the right, as in the painting. Depth Zr is measured from the house front, height H from the pavement. Camera of Task I, with the lean of the house (0.006 per unit of height) taken out.",
    subtitle2="Black: measured outlines. Grey line work: joints and ornament traced from the painting after straightening. Light grey joints: continued by rule where the painting hides the wall. Hatched or dashed: not shown by the picture.",
    camera=dict(V=[elev.VX, elev.VY], focal_px=elev.D, eye_height=elev.EYE_H, eye_to_row0=elev.Z0, lean=elev.LEAN, wall_X=elev.WALL_X),
    far_corner=FAR, section=[[round(float(p), 3), round(float(h), 3)] for p, h in section], profile_street=profile_street,
    silhouette=[[round(float(a), 3), round(float(b), 3)] for a, b in silhouette], masonry=masonry, elements=E,
    not_seen=not_seen, false_regions=false_regions, dimensions=dimensions, labels=labels, details=details, sections=sections,
    plane_views=plane_views, overlay_crops=overlay_crops, front_crop=front_crop, measures=M, proportions=proportions,
    interior=dict(note="From the floor plan (Task II); not measured in this task. Drawn only in the small key drawing.",
                  front_wall_thickness=0.45, room_floor=0.10, room_back_wall=[7.4, 4.2], room_ceiling=[6.3, 5.8], loggia_floor=SLAB, loggia_back_wall=3.6, loggia_ceiling=11.4),
)
(OUT / "elevation.json").write_text(json.dumps(out, indent=1), encoding="utf-8", newline="\n")
print(len(E), "parts;", len(M), "measures; profile points", len(profile_street))
print("camera as is: far corner top", as_is(FAR, WALLTOP), "roof top", top_as_is)
