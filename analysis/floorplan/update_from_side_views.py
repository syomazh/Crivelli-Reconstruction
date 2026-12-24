"""Task II, brought up to date with the side views (Prompt 24).

The side views of the house (Task III) and of the left building (Task V) measured parts of the street sides more closely than
the survey for the plan. This script takes those parts from their data files, puts them into survey.json, and leaves the rest
of the survey as it is. No number is typed in here that a side view has.

    python analysis/floorplan/update_from_side_views.py     then     python analysis/floorplan/plan.py

A point taken from a side view is stored under "side": [label, X, Zr, H, pixel x, pixel y]. The pixel is where the side view's
own camera puts the point on the painting (with the lean of the house taken into account); plan.py marks it there on the overlay.
The survey's earlier readings of the same feature are kept under "earlier". Running the script again changes nothing.
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "sideview"))
import elev  # noqa: E402

LEFT = json.loads((HERE.parent / "leftbuilding" / "elevation.json").read_text(encoding="utf-8"))
HOUSE = json.loads((HERE.parent / "sideview" / "elevation.json").read_text(encoding="utf-8"))
L, H = ({e["id"]: e for e in d["elements"]} for d in (LEFT, HOUSE))
s = json.loads((HERE / "survey.json").read_text(encoding="utf-8"))
F = {f["id"]: f for f in s["features"]}


def side(fid, pts, lean, source, note=None, name=None, given=None):
    """Replace the points of a feature by points of a side view: [label, X, Zr, H]."""
    f = F[fid]
    if "side" not in f:
        f["earlier"] = {k: f.pop(k) for k in ("pts", "given", "note", "name") if k in f}
        f["name"] = f["earlier"]["name"]
    f["side"] = []
    for label, X, Zr, h in pts:
        x, y = elev.project(X, Zr, h, lean)
        f["side"].append([label, round(X, 3), round(Zr, 3), round(h, 3), round(float(x), 1), round(float(y), 1)])
    if given is not None:
        f["given"] = [[g[0]] + [round(v, 3) for v in g[1:]] for g in given]
    f["source"] = source
    if note:
        f["note"] = note
    elif "note" in f.get("earlier", {}):
        f["note"] = f["earlier"]["note"]
    if name:
        f["name"] = name
    return f["draw"]


V, T = "side view of the left building (Task V)", "side view of the house (Task III)"
r2 = lambda v: f"{v:.2f}"  # noqa: E731

# ---------------------------------------------------------------- left building
BX, SX = LEFT["planes"]["brick_face"], LEFT["planes"]["stone_front"]
FAR = LEFT["far_corner"]
(z_box, h_land), (z_end, h_box) = L["box"]["zh"]
(o0, _), (o1, spring) = L["under"]["zh"]
unseen = L["stair_unseen"]["zh"]
first = unseen[-1][0]
inner = BX - 0.233                                   # inner face of the parapet (README of Task V: 0.233 thick)
tops = {min(q[0] for q in L[f"slab_{k}"]["zh"]): max(q[1] for q in L[f"slab_{k}"]["zh"]) for k in "ABCDEF"}     # riser -> tread top
risers = sorted(tops)
s["surfaces"]["landing"].update(value=h_land, how="landing at the head of the outside stair, from the side view of Task V")
s["surfaces"]["landing_front"].update(value=z_box, how="top riser of the outside stair and near face of the parapet box, from the side view of Task V")
side("left_building", [], 0, V, given=[["a", SX, first, 0], ["b", SX, FAR, 0], ["c", -14.0, FAR, 0], ["d", -14.0, first, 0]])
for g in F["pavement"]["given"]:                      # the pavement ends at the same corners
    if g[0] in "fgh":
        g[2] = FAR if g[0] == "f" else z_end
for g in F["left_far_end"]["given"]:
    g[2] = FAR
z_edge, z_seen = LEFT["planes"]["left_edge_on_stone"], LEFT["planes"]["left_edge_on_brick"]
d = side("left_facade", [["at the picture's edge", SX, z_edge, 9.0], ["far corner", SX, FAR, 0.36]], 0, V,
         "Foot hidden by the angel's wing, so X is bounded, not measured: -3.9 to -4.57, taken -4.2. The far corner moves with it: Zr 13.93 to 17.35.")
d["verticals"] = [["far corner", 11.44]]
side("left_facade_near", [], 0, V, given=[["a", SX, first, 0], ["b", SX, z_edge, 0]])
side("stair_block", [], 0, V, given=[["a", BX, first, 0], ["b", BX, z_end, 0], ["c", SX, z_end, 0], ["d", SX, first, 0]])
side("stair_face_a", [["foot at the picture's edge", BX, z_seen, 0], ["near jamb of the opening", BX, o0, 0]], 0, V)
d = side("stair_face_b", [["far jamb of the opening", BX, o1, 0], ["far end", BX, z_end, 0]], 0, V)
d["verticals"] = [["far end", h_box]]
side("stair_face_out", [], 0, V, given=[["a", BX, first, 0], ["b", BX, z_seen, 0]])
side("stair_opening", [["near jamb", BX, o0, 0], ["far jamb", BX, o1, 0], ["far reveal, leftmost seen", BX - 0.48, o1, 0]], 0, V,
     f"{o1 - o0:.2f} wide (Zr {o0:.2f} to {o1:.2f}), at least 0.48 deep. An arch springs at H {spring:.2f}; its crown is hidden by the angel's wing. "
     "The pavement runs into it. Passage or recess: not shown.", given=[["near side (hidden)", BX - 0.48, o0, 0]])
side("stair_risers", [[f"riser {i + 1}", BX, z, tops[z] - 0.18] for i, z in enumerate(risers)], 0, V,
     f"Rise 0.37, going 0.48. Thirteen risers if uniform; the first would stand at Zr {first:.2f} (-0.4 to -0.9), outside the picture.")
low = sorted({p[0] for p in unseen if p[0] < z_seen - 0.05}, reverse=True)
side("stair_risers_out", [], 0, V, given=[[f"riser at {z:.2f}", BX, z, max(p[1] for p in unseen if p[0] == z)] for z in low])
side("landing", [["front right", BX, z_box, h_land], ["far right", BX, z_end, h_land]], 0, V,
     f"{z_end - z_box:.2f} deep; 1.36 wide if the stone front is at X -4.2 and the landing reaches it (at least 0.87 is seen). Parapet with coping 2.71 high along the street side.",
     name=f"Landing at the head of the stair (H {h_land:.2f})", given=[["far left", SX, z_end, h_land], ["front left", SX, z_box, h_land]])
side("parapet", [["pier front left", inner, z_box, h_land], ["pier front right", BX, z_box, h_land], ["far end", BX, z_end, h_land]], 0, V,
     given=[["far end inner", inner, z_end, h_land]])
(w0, wh0), (w1, wh1) = L["win_frame"]["zh"]
side("stair_window", [["frame bottom near", BX, w0, wh0], ["frame bottom far", BX, w1, wh0]], 0, V,
     f"Stone frame Zr {w0:.2f} to {w1:.2f}, H {wh0:.2f} to {wh1:.2f}, with three iron spikes: there is a space under the landing.")
dz0, dz1 = min(p[0] for p in L["dv_wall"]["zh"]), max(p[0] for p in L["dv_wall"]["zh"])
apex = max(L["dv_wall"]["zh"], key=lambda p: p[1])
s["surfaces"]["attic_front"].update(value=dz0)
d = side("dovecote", [["white front, leftmost seen", -5.01, dz0, 21.8], ["front corner", SX, dz0, 19.0], ["far corner", SX, dz1, 19.0]], 0, V,
         f"Top storey set back from the street end of the building: a white front facing the viewer at Zr {dz0:.2f} with a pigeon hole, and a side along the stone front to its far corner. "
         f"Its foot is hidden behind the main cornice (seen from H 19.0). A gable across it, its ridge at Zr {apex[0]:.2f}, H {apex[1]:.1f}, running away from the street. Its depth hangs on the chosen X -4.2.")
d["level"] = 19.0
d["label_near"]["text"], d["label_all"]["text"] = f"dovecote\nstorey above,\nup to H {apex[1]:.1f}", f"dovecote storey\n(above, to H {apex[1]:.1f})"
F.setdefault("dovecote_ridge", None)
if F["dovecote_ridge"] is None:
    F["dovecote_ridge"] = {"id": "dovecote_ridge", "name": "Dovecote storey: ridge of its roof", "kind": "building", "confidence": "medium",
                           "draw": {"type": "upper", "panels": ["all", "near"]}}
    s["features"].insert(s["features"].index(F["dovecote"]) + 1, F["dovecote_ridge"])
F["dovecote_ridge"].update(side=[["apex on the side wall", SX, apex[0], apex[1], *(round(float(v), 1) for v in elev.project(SX, *apex, 0))]],
                           given=[["ridge, inward (not seen)", -5.5, apex[0], apex[1]]], source=V, note="Runs away from the street; its length is not seen.")
for fid, k in (("dovecote_poles", 1), ("dovecote_pole2", 2), ("dovecote_pole3", 3)):
    z, h = L[f"pole{k}_root"]["zh"][0]
    tip = SX + float(L[f"pole{k}"]["name"].split("runs ")[1].split(" ")[0])
    s["surfaces"][f"pole{k}"].update(value=z)
    side(fid, [["fixing", SX, z, h], ["tip", tip, z, h]], 0, V)
P = {p["name"]: p for p in LEFT["overlay_people"]}
MID = {"child": 128, "friar 1": 98, "friar 2": 125, "man in red": 220}    # px: the middle of each figure's painted breadth


def person(fid, who, zr, head, note, facing):
    X = (MID[who] - elev.VX) * (zr + elev.Z0) / elev.D
    F[fid]["draw"]["facing"] = facing
    side(fid, [], 0, V, note, given=[["standing point", X, zr, h_land], ["_top of head", X, zr, head]])


shoes = [p[0] for p in L["child_hidden"]["zh"] if abs(p[1] - h_land) < 0.005]
person("child", "child", sum(shoes) / len(shoes), 6.755,
       "On the landing at the edge of the top step, 1.77 tall. Shoes and body are behind the front plane of the parapet box (Zr 5.13), head and hand in front of it: the child peeps round the box.", [1, -0.3])
person("monk_front", "friar 1", P["friar 1"]["Zr"], P["friar 1"]["H"][1],
       "Feet hidden (the landing is above eye level). Depth from the assumption that his eyes are 4.2 above the landing. His back is cut by the picture's edge.", [1, 0])
person("man_red", "man in red", P["man in red"]["Zr"], P["man in red"]["H"][1],
       "Feet hidden. Depth from the assumption that his eyes are 4.2 above the landing. He does not fit the space: his left shoulder (x 298) is painted over the parapet, "
       "and to stand clear behind it he would have to be at Zr 8.2, beyond the landing's end (7.10).", [-1, 0])
person("monk_back", "friar 2", P["friar 2"]["Zr"], P["friar 2"]["H"][1],
       "Only a face (x 102 to 148) and a cowl are seen, overlapped by the first monk and by the shoulder of the man in red, so he is placed behind both, before the landing's end.", [0, -1])

F["monk_front"]["name"] = "Monk in a light habit"        # his sleeve passes behind the pier; his hands do not rest on it

# ---------------------------------------------------------------- house
WX, LEAN = HOUSE.get("camera", {}).get("wall_X", 2.0), elev.LEAN
(s0, _), (s1, sh) = H["win_sill"]["zh"]
sx = H["win_sill"]["plane_X"]
side("window_sill", [["near inner", WX, s0, sh], ["far outer", sx, s1, sh]], LEAN, T,
     f"Sill {s1 - s0:.2f} long (Zr {s0:.2f} to {s1:.2f}) projecting {WX - sx:.2f} into the street at H {sh:.2f}; the grille stands on it at X 1.70.",
     given=[["near outer", sx, s0, sh], ["far inner", WX, s1, sh]])
(a, b), (c, e) = H["win_opening"]["zh"]
fr = H["win_frame"]["zh"]
side("street_window", [["near jamb", WX, a, 3.5], ["far jamb", WX, c, 3.5]], LEAN, T,
     f"Opening Zr {a:.2f} to {c:.2f}, H {b:.2f} to {e:.2f}, in a stone frame Zr {fr[0][0]:.2f} to {fr[1][0]:.2f}.")
(a, b), (c, e) = H["door_opening"]["zh"]
fr = H["door_frame"]["zh"]
side("street_door", [["near jamb", WX, a, 1.0], ["far jamb", WX, c, 1.0]], LEAN, T,
     f"Opening {c - a:.2f} wide (Zr {a:.2f} to {c:.2f}) and {e - b:.2f} high over a low threshold, in a frame Zr {fr[0][0]:.2f} to {fr[1][0]:.2f}. Seen very obliquely: door or narrow passage.")
F["street_door"]["draw"]["label"]["text"] = f"doorway\n(Zr {a:.1f} ... {c:.1f})"
hole_e = H["hole"]
hz = (min(p[0] for p in hole_e["zh"]) + max(p[0] for p in hole_e["zh"])) / 2
hh = (min(p[1] for p in hole_e["zh"]) + max(p[1] for p in hole_e["zh"])) / 2
hx = hole_e["plane_X"]
brow = F["golden_ray"].get("earlier", F["golden_ray"])["pts"][-1]
note = F["golden_ray"].get("earlier", F["golden_ray"])["note"].split(" The hole is taken")[0]
side("golden_ray", [["hole in the wall", hx, hz, hh]], LEAN, T,
     note + f" The hole is in the frieze of the entablature, {WX - hx:.2f} out from the wall (X {hx:.2f}, Zr {hz:.2f}, H {hh:.2f}, with the lean of the house taken out).")
F["golden_ray"]["pts"] = [brow]
side("up_hole", [["hole", hx, hz, hh]], LEAN, T, name=f"Hole in the entablature where the golden ray enters (H {hh:.1f})")
(p0, ph0), (p1, ph1) = H["pole"]["zh"]
px = H["pole"]["plane_X"]
side("up_street_pole", [["near end", px, p0, ph0], ["far end", px, p1, ph1]], LEAN, T,
     f"One level pole {WX - px:.2f} out from the wall, {p1 - p0:.1f} long, on three iron brackets.", name=f"Long pole along the street wall on three brackets (H {(ph0 + ph1) / 2:.1f})")
F["up_street_pole"]["draw"]["label"]["text"] = f"long pole along the street wall\n(H {(ph0 + ph1) / 2:.1f}, from Zr {p0:.1f} to {p1:.1f})"

z_open = max(p[0] for p in H["side_opening"]["zh"])      # the loggia's opening ends at the near face of its second pier
s["surfaces"]["anta_front"].update(value=z_open, how="second pier on the street side of the loggia, from the side view of Task III")
old = F["up_anta"].get("earlier", F["up_anta"])["pts"]
d = side("up_anta", [[q[0], float(X), z_open, float(h)] for q in old for X, h in [elev.on_frontal(q[1], q[2], z_open, LEAN)]], LEAN, T)
d["label"]["at"][1] = z_open

# ---------------------------------------------------------------- dimensions printed on the plan
for dm in s["dimensions"]:
    if dm["from"][0] == -5.0:
        dm["to"][1], dm["text"] = FAR, "{:.1f}\n(13.9 ...\n17.3)"
    if dm["from"][0] == -4.2:
        dm["text"] = "{:.2f} (1.1 ... 1.7)"
s["updated"] = "Prompt 24: features with \"side\" points were taken over from the side views (Tasks III and V) by update_from_side_views.py; \"earlier\" keeps the survey's own readings."
(HERE / "survey.json").write_text(json.dumps(s, indent=1, ensure_ascii=False), encoding="utf-8", newline="\n")
for f in s["features"]:
    if "side" in f:
        old = {q[0]: q for q in f["earlier"].get("given", [])} if "earlier" in f else {}
        print(f["id"], [q[:4] for q in f["side"]], [g for g in f.get("given", [])][:2])
