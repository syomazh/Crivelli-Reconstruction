"""Task V: assemble elevation.json, the measured parts of the street side of the left building.

The building at the left of the painting: a brick block with an outside stair and a landing, the
stone-faced wall behind and above it with two cornices, and a dovecote storey on top.

Reads survey_reports/*.json (the zone reports of the survey subagents) and writes elevation.json.
The parts come from the reports; DROP and PATCH below record what was left out or changed after
comparing the reports with each other and with the painting, and the rest of the file adds what
the drawing needs (faces and their planes, what the picture does not show, dimensions, labels).
analysis/sideview/draw.py draws from elevation.json only:

    python analysis/leftbuilding/build_elevation.py
    python analysis/sideview/draw.py analysis/leftbuilding
"""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "sideview"))
import elev  # noqa: E402

R = {p.stem: json.loads(p.read_text(encoding="utf-8")) for p in sorted((HERE / "survey_reports").glob("*.json"))}

# ------------------------------------------------------------------ planes and main levels (tiles)
BRICK_X = -2.84        # street face of the brick stair block (Task II: foot read at five points)
STONE_X = -4.2         # street face of the stone front: a choice of Task II (bounded -3.9 ... -4.6)
OUT = 1.0              # toward the street is toward larger X for this building


def edge(X):
    """Depth at which the left edge of the picture cuts the plane X: nothing nearer is painted."""
    return elev.D * abs(X) / (elev.VX - elev.PAINTED[0]) - elev.Z0


def top(z):
    """Height at which the top edge of the picture cuts any plane at depth z."""
    return elev.EYE_H + (elev.VY - elev.PAINTED[1]) * (z + elev.Z0) / elev.D


def shadow(z_front, X_front, X_back):
    """Depth on the plane X_back of the sight line that grazes a corner at (X_front, z_front)."""
    return (z_front + elev.Z0) * X_back / X_front - elev.Z0


C = dict(                      # main numbers, replaced by the survey's where it gives better ones
    block_far=7.15, landing=4.99, parapet_top=7.70, far=15.5, cornice1=(11.5, 12.7), cornice2=(16.0, 19.0),
    dove_foot=19.0, dove_near=11.8, dove_far=15.4,
)
C.update(json.loads((HERE / "decisions.json").read_text(encoding="utf-8")) if (HERE / "decisions.json").exists() else {})

E = []
ALL = ("main", "stair", "upper", "dovecote")
ZONE_LAYER = {"stair": ("main", "stair"), "stone": ("main", "upper"), "dovecote": ("main", "dovecote", "upper")}
DROP = set()           # ids of report elements left out, with the reason in README.md
PATCH = {}             # id -> changed fields


def part(id, name, kind, shape, zh, X, seen="all", conf="high", note="", layers=ALL, src="", **kw):
    E.append(dict(id=id, name=name, kind=kind, shape=shape, zh=[[round(float(a), 3), round(float(b), 3)] for a, b in zh],
                  plane_X=round(float(X), 3), seen=seen, confidence=conf, note=note, source=src, layers=list(layers), **kw))


KINDS = {"wall", "band", "moulding", "frame", "opening", "sill", "bar", "pole", "relief", "pier", "step", "object", "person", "hidden", "ground", "outline", "roof", "bracket"}
for zone, rep in R.items():
    for e in rep.get("elements", []):
        if f"{zone}.{e['id']}" in DROP or e["id"] in DROP:
            continue
        e = dict(e)
        e.update(PATCH.get(e["id"], {}))
        kind = e.get("kind", "band") if e.get("kind") in KINDS else "band"
        shape = e.get("shape", "polygon")
        zh = e["zh"]
        if shape == "rect" and len(zh) != 2:
            shape = "polygon"
        extra = {k: e[k] for k in ("fill", "nofill", "open", "width", "no_overlay") if k in e}
        if kind in ("wall", "hidden", "person"):
            extra.setdefault("nofill", 1)
        if kind in ("hidden", "person"):
            extra.setdefault("no_overlay", 0)
        part(e["id"], e.get("name", e["id"]), kind, shape, zh, e.get("plane_X", STONE_X), e.get("seen", "all"), e.get("confidence", "medium"),
             e.get("note", ""), layers=e.get("layers", ZONE_LAYER.get(zone, ("main",))), src=f"{zone} {e['id']}", **extra)

# ------------------------------------------------------------------ the faces of the street side and their planes
zb, zs = edge(BRICK_X), edge(STONE_X)                     # 2.52 and 6.58: the picture's left edge on the two planes
behind = shadow(C["block_far"], BRICK_X, STONE_X)          # 13.4: the stone front is hidden by the block nearer than this
surfaces = [
    dict(name="stone front", plane_X=STONE_X, poly=[[zs, 0], [C["far"] + 3, 0], [C["far"] + 3, 30], [zs, 30]]),
    dict(name="brick block and parapet", plane_X=BRICK_X, poly=[[zb, -1], [C["block_far"], -1], [C["block_far"], C["parapet_top"]], [zb, C["parapet_top"]]]),
]
silhouette = [[zb, 0], [zb, C["parapet_top"]], [zs, C["parapet_top"]], [zs, top(zs)], [C["far"], top(C["far"])], [C["far"], 0]]

part("pavement", "Pavement of the street (H 0)", "ground", "line", [(1.5, 0), (C["far"] + 1.6, 0)], BRICK_X, src="Task II", no_overlay=1)

not_seen = [
    dict(zh=[[zb - 1.6, -0.6], [zb, -0.6], [zb, C["parapet_top"]], [zs, C["parapet_top"]], [zs, top(zs)], [zb - 1.6, top(zs)]], label="left of the picture's edge:\nnot painted", label_at=[zb - 0.8, 3.0]),
    dict(zh=[[C["block_far"], 0], [behind, 0], [behind, C["parapet_top"]], [C["block_far"], C["parapet_top"]]], step=7, label="stone front hidden in the painting\nbehind the stair block", label_at=[(C["block_far"] + behind) / 2, 2.6]),
    dict(zh=[[zs, top(zs)], [C["far"], top(C["far"])], [zs, top(C["far"])]], label="above the top edge of the picture", label_at=[zs + 2.6, top(C["far"]) - 2.2]),
]
false_regions = []
masonry = {}

dimensions = {"main": [], "stair": [], "upper": [], "dovecote": []}
labels = {"main": [], "stair": [], "upper": [], "dovecote": []}
details = [
    dict(layer="stair", title="A. Stair block: stair, landing, parapet", z=[1.6, 8.6], h=[-0.6, 9.2], s=120, tick=0.5, tick_label=1.0),
    dict(layer="upper", title="B. Upper storey and the two cornices", z=[6.0, 16.6], h=[10.6, 19.8], s=92, tick=1.0, tick_label=1.0),
    dict(layer="dovecote", title="C. Dovecote storey", z=[8.5, 16.8], h=[18.2, 27.2], s=92, tick=1.0, tick_label=1.0),
]
sections = []
plane_views = []
overlay_crops = [dict(crop=[31, 17, 620, 1500], scale=1.3, title="upper part"), dict(crop=[31, 1400, 620, 3300], scale=1.0, title="lower part")]
M, proportions = [], []


def meas(key, what, value, sure="", group=""):
    M.append(dict(key=key, what=what, value=round(float(value), 3), sure=sure, group=group))


exec((HERE / "sheet.py").read_text(encoding="utf-8")) if (HERE / "sheet.py").exists() else None   # dimensions, labels, measures

out = dict(
    about="Side view (street elevation) of the left building: the measured parts. Zr (depth) across, H (height above the pavement) up, in tiles. "
          "plane_X is the plane the part lies in (brick face -2.84, stone front -4.2; a larger X is further out into the street). "
          "seen: all, part or none (not shown by the picture). source names the survey report and the element it comes from.",
    title="Side view of the left building: the street side, in units of one pavement tile",
    subtitle="From the painting alone, drawn as a person standing in the street sees it: the near end (toward the viewer of the painting) is at the left. Depth Zr and height H as in the floor plan. Camera of Task I; this building's verticals are upright, so no lean is taken out.",
    subtitle2="Black: measured outlines. Grey line work: joints and ornament traced from the painting after straightening. Light grey joints: continued by rule where the painting hides the wall. Hatched or dashed: not shown by the picture.",
    main_title="Street side of the left building, seen square-on from the street: the near end is at the left, depth Zr runs to the right, height H up; blue: lengths in tiles",
    camera=dict(V=[elev.VX, elev.VY], focal_px=elev.D, eye_height=elev.EYE_H, eye_to_row0=elev.Z0, lean=0.0, wall_X=STONE_X, out=OUT), mirror=False,
    planes=dict(brick_face=BRICK_X, stone_front=STONE_X, left_edge_on_brick=round(zb, 2), left_edge_on_stone=round(zs, 2), stone_hidden_behind_block_to=round(behind, 2)),
    surfaces=surfaces, silhouette=[[round(float(a), 3), round(float(b), 3)] for a, b in silhouette], masonry=masonry, elements=E,
    not_seen=not_seen, false_regions=false_regions, dimensions=dimensions, labels=labels, details=details, sections=sections,
    main=dict(z=[0.6, 17.6], h=[-1.4, 27.4], s=62, margin=[60, 16, 60, 44]),
    painting_main=dict(z=[1.8, 17.2], h=[-0.6, 27.2], s=56, title="The painting redrawn as a side view of the left building, seen from the street (near end at the left)",
                       sub="The brick block is taken in its plane (X -2.84), everything else in the plane of the stone front (X -4.2). Yellow: grid of one tile. Red: measured outlines that lie in those planes.\n"
                           "Grey: outside the painted surface. Parts in other planes (cornices, people, the dovecote's front) come out displaced here."),
    sheet_rows=[["stair", "upper"], ["dovecote", "sec:0", "sec:1", "sec:2"]], sheet_left=[["dims", "props"]],
    plane_views=plane_views, overlay_crops=overlay_crops, measures=M, proportions=proportions,
    overlay_legend="red: walls, frames, piers · yellow: openings · green: mouldings, courses, steps · cyan: bars and poles · orange: people",
)
(HERE / "elevation.json").write_text(json.dumps(out, indent=1), encoding="utf-8", newline="\n")
print(len(E), "parts;", len(M), "measures; left edge on brick", round(zb, 2), "on stone", round(zs, 2), "; stone hidden to", round(behind, 2))
