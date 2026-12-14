"""Task V: assemble elevation.json, the structure of the street side of the left building.

The building at the left of the painting: a brick block with an outside stair and a landing, the
stone-faced wall behind and above it with two cornices, and a dovecote storey on top.

STRUCTURE ONLY (Prompt 18): main outlines, levels, openings and projections. Ornament, masonry
joints, the people and the poles are not measured; see TODO.md in the repository root.

Every number below was read by the main session on straightened views of the painting
(analysis/sideview/elev.py with --lean 0, planes X = -2.84 and X = -4.2), the cornice projections
from their cut ends at the far corner. No survey by subagents and no independent check stands
behind them yet. analysis/sideview/draw.py draws from elevation.json only:

    python analysis/leftbuilding/build_elevation.py
    python analysis/sideview/draw.py analysis/leftbuilding
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "sideview"))
import elev  # noqa: E402

# ------------------------------------------------------------------ planes (tiles)
BRICK_X = -2.84        # street face of the brick stair block (Task II: foot read at five points)
STONE_X = -4.2         # street face of the stone front: a choice of Task II (bounded -3.9 ... -4.6)
OUT = 1.0              # toward the street is toward larger X for this building


def edge(X):
    """Depth at which the left edge of the picture cuts the plane X: nothing nearer is painted."""
    return elev.D * abs(X) / (elev.VX - elev.PAINTED[0]) - elev.Z0


def top(z):
    """Height at which the top edge of the picture cuts any plane at depth z."""
    return elev.EYE_H + (elev.VY - elev.PAINTED[1]) * (z + elev.Z0) / elev.D


def top_z(h):
    """Depth at which the top edge of the picture cuts the height h."""
    return (h - elev.EYE_H) * elev.D / (elev.VY - elev.PAINTED[1]) - elev.Z0


def behind(z_front, X_front, X_back):
    """Depth on the plane X_back of the sight line that grazes an upright edge at (X_front, z_front)."""
    return (z_front + elev.Z0) * X_back / X_front - elev.Z0


def over(h_edge, p):
    """Height on the stone front up to which a ledge at height h_edge, standing out p, hides the wall above it."""
    return elev.EYE_H + (h_edge - elev.EYE_H) * abs(STONE_X) / (abs(STONE_X) - p)


ZB, ZS = edge(BRICK_X), edge(STONE_X)          # 2.52 and 6.58: the picture's left edge on the two planes

# ------------------------------------------------------------------ levels and depths read from the painting
# brick stair block (plane X = -2.84)
BLOCK_FAR = 7.12                               # far end of the brick face
RISERS = [5.20, 4.66, 4.20, 3.75, 3.25, 2.75]  # depth of the risers seen, top one first
TREADS = [5.00, 4.63, 4.27, 3.90, 3.52, 3.13, 2.75]   # tread heights, the landing first
RISE, GOING = 0.375, 0.49
LANDING = 5.00
PAR_NEAR, PAR_BOX, PAR_TOP = 5.15, 7.55, 7.72  # parapet: near end, top of its box, top of the coping
PAR_THICK = 0.24
COPING_FAR = 7.8                               # the coping runs on past the end of the block (7.5 ... 7.9)
WIN = (5.42, 2.87, 6.60, 3.58)                 # small window: stone frame
WIN_O = (5.72, 3.03, 6.33, 3.45)               # its opening
UNDER = (3.57, 0.0, 5.20, 2.1)                 # opening under the stair (head hidden by the angel's wing; Task II)
PANEL = (5.72, 5.28, 6.55, 7.20)               # sunk panel in the parapet
# stone front (plane X = -4.2)
FAR = 15.48                                    # far corner
BAND1, C1, C1_TOP, C1_OUT = 11.50, 11.67, 11.85, 0.40   # red band, lower cornice: springs, front top edge, stands out
PIER_TOP, BAND2, C2, C2_TOP, C2_OUT = 15.93, 15.98, 16.55, 16.90, 0.60   # upper storey top, red band, main cornice
BAYS = [(6.87, 8.98), (10.54, 13.17)]          # the two sunk bays of the upper storey
PIER_SIDE = 13.63                              # face of the far pier starts here; 13.17-13.63 is its side, seen slanting
BAY_HEAD = 15.60
SEEN1, SEEN2 = over(C1_TOP, C1_OUT), over(C2_TOP, C2_OUT)     # 12.66 and 19.02: the wall is seen again from here
# dovecote storey (taken in the plane of the stone front: not checked)
DV_NEAR, DV_FAR = 11.82, 15.42
HOLES = [(12.17, 12.58), (12.94, 13.25), (13.56, 13.90), (14.20, 14.60), (14.83, 15.16)]
HOLE_H = (21.10, 21.42)
DV_FRAME, DV_OPEN, DV_HOLE2 = (13.17, 19.35, 14.26, 20.66), (13.47, 19.68, 14.03, 20.32), (13.61, 22.56, 14.01, 23.12)
ROOF = [(15.42, 22.14), (14.37, 23.93)]        # lower edge of the roof where it overlaps the side wall

HID = behind(BLOCK_FAR, BRICK_X, STONE_X)      # 13.38: the stone front is hidden by the block nearer than this

E = []
ALL = ("main", "stair", "upper", "small")
RED, GREEN, STONE = [232, 190, 175], [190, 200, 160], [236, 232, 222]


def part(id, name, kind, shape, zh, X, seen="all", conf="medium", note="", layers=ALL, **kw):
    E.append(dict(id=id, name=name, kind=kind, shape=shape, zh=[[round(float(a), 3), round(float(b), 3)] for a, b in zh],
                  plane_X=round(float(X), 3), seen=seen, confidence=conf, note=note, source="main session, Prompt 18", layers=list(layers), **kw))


def rect(id, name, kind, r, X, **kw):
    part(id, name, kind, "rect", [(r[0], r[1]), (r[2], r[3])], X, **kw)


# ---- stone front, back to front
part("stone_corner", "Far corner of the stone front", "wall", "line", [(FAR, 0), (FAR, C2)], STONE_X, note="15.5 in Task II (13.9 ... 17.5 with the plane)")
part("stone_edge", "Stone front at the picture's left edge", "wall", "line", [(ZS, PAR_TOP), (ZS, top(ZS))], STONE_X, seen="none", no_overlay=1,
     note="not an end of the building: the picture stops here")
part("stone_foot", "Foot of the stone front", "wall", "line", [(HID, 0), (FAR, 0)], STONE_X, conf="low", note="where it is not hidden by the block; the foot itself was not read")
rect("band1", "Red band under the lower cornice", "band", (ZS, BAND1, FAR, C1), STONE_X, fill=RED)
rect("cornice1", "Lower cornice (front edge)", "moulding", (ZS, C1, FAR, C1_TOP), STONE_X + C1_OUT, fill=STONE,
     note="springs from the wall at 11.67; front top edge 11.85, standing out 0.40 (read at its far end)")
part("upper_foot", "Upper storey: lowest line seen above the cornice", "band", "line", [(ZS, SEEN1), (FAR, SEEN1)], STONE_X, seen="none", no_overlay=1)
for i, (a, b) in enumerate(BAYS):
    rect(f"bay{i + 1}", f"Upper storey: sunk bay {i + 1}", "opening", (a, C1_TOP, b, PIER_TOP), STONE_X, fill=[240, 205, 185],
         note="orange-red sunk bay with a lighter panel in it; its foot is hidden behind the cornice; what it is (window, niche) is not settled")
    part(f"bay{i + 1}_head", f"Bay {i + 1}: line under its head", "band", "line", [(a, BAY_HEAD), (b, BAY_HEAD)], STONE_X)
part("pier_side", "Far pier: its near side, seen slanting", "pier", "line", [(PIER_SIDE, C1_TOP), (PIER_SIDE, PIER_TOP)], STONE_X, conf="low",
     note="the strip 13.17-13.63: the bay is sunk about 0.1 behind the face of the pier")
rect("band2", "Red band under the main cornice", "band", (ZS, BAND2, FAR, C2), STONE_X, fill=RED)
rect("cornice2", "Main cornice (front edge)", "moulding", (top_z(C2_TOP), C2, FAR, C2_TOP), STONE_X + C2_OUT, fill=STONE,
     note="springs from the wall at 16.55; front top edge 16.90, standing out 0.60 (read at its far end)")
# ---- dovecote storey
part("dove_wall", "Dovecote storey: side wall", "wall", "polygon", [(DV_NEAR, top(DV_NEAR)), (DV_NEAR, SEEN2), (DV_FAR, SEEN2), (DV_FAR, ROOF[0][1]), ROOF[1], (top_z(ROOF[1][1] + 0.6), ROOF[1][1] + 0.6)],
     STONE_X, conf="low", open=1, nofill=1, note="taken in the plane of the stone front (not checked); its foot is hidden behind the cornice; cut by the picture's top edge")
part("dove_foot", "Dovecote storey: lower part hidden behind the cornice", "wall", "polygon", [(DV_NEAR, SEEN2), (DV_NEAR, C2_TOP), (DV_FAR, C2_TOP), (DV_FAR, SEEN2)], STONE_X, seen="none", open=1, nofill=1, no_overlay=1)
for i, (a, b) in enumerate(HOLES):
    rect(f"dove_hole{i + 1}", "Dovecote: pigeon hole", "opening", (a, HOLE_H[0], b, HOLE_H[1]), STONE_X)
rect("dove_frame", "Dovecote: framed opening", "frame", DV_FRAME, STONE_X)
rect("dove_open", "Dovecote: framed opening, the hole", "opening", DV_OPEN, STONE_X)
rect("dove_hole_up", "Dovecote: upper hole", "opening", DV_HOLE2, STONE_X)
part("dove_roof", "Dovecote: edge of the roof over the far end", "roof", "line", ROOF, STONE_X, conf="low", note="form of the roof not worked out")
# ---- brick stair block, in front
stair = [(RISERS[0], TREADS[0])]
for i, z in enumerate(RISERS):
    stair += [(z, TREADS[i + 1]), (RISERS[i + 1] if i + 1 < len(RISERS) else ZB, TREADS[i + 1])]
part("block", "Brick block under the stair and landing", "wall", "polygon",
     [(ZB, 0), (BLOCK_FAR, 0), (BLOCK_FAR, LANDING), (RISERS[0], LANDING)] + stair[1:], BRICK_X, conf="high", fill=[244, 226, 214], open=1,
     note="face X = -2.84; cut by the picture's left edge at depth 2.52")
part("stair", "Stair: treads and risers", "step", "line", stair, BRICK_X, conf="high", note="rise 0.375, going 0.49; the steps lie behind the face, their ends show in it")
n_more = round(TREADS[-1] / RISE)                 # risers that would lead down to the pavement
rise = TREADS[-1] / n_more
unseen = [(ZB, TREADS[-1])]
for k in range(1, n_more + 1):
    z = RISERS[-1] - GOING * k
    unseen += [(z, TREADS[-1] - rise * (k - 1)), (z, TREADS[-1] - rise * k)]
FIRST = unseen[-1][0]
part("stair_unseen", "Stair continued to the pavement by rule", "step", "line", unseen, BRICK_X, seen="none", conf="low", no_overlay=1,
     note=f"outside the picture: {n_more} more risers at the same going would start at depth {FIRST:.1f}")
rect("under", "Opening under the stair", "opening", UNDER, BRICK_X, conf="low", note="jambs read; head hidden by the angel's wing, 2.1 from Task II; form of the head not read")
rect("window_frame", "Small window: stone frame", "frame", WIN, BRICK_X, conf="high")
rect("window", "Small window: opening", "opening", WIN_O, BRICK_X, conf="high")
rect("parapet", "Parapet of the landing (stone box)", "pier", (PAR_NEAR, LANDING, BLOCK_FAR, PAR_BOX), BRICK_X, conf="high", note=f"about {PAR_THICK} thick")
rect("parapet_panel", "Parapet: sunk panel", "band", PANEL, BRICK_X, fill=GREEN)
rect("coping", "Parapet: coping", "moulding", (PAR_NEAR - 0.1, PAR_BOX, COPING_FAR, PAR_TOP), BRICK_X + 0.1, fill=STONE, conf="low",
     note="runs on past the far end of the block; its far end is between 7.5 and 7.9")
part("pavement", "Pavement of the street (H 0)", "ground", "line", [(FIRST - 0.9, 0), (FAR + 1.6, 0)], BRICK_X, no_overlay=1)

# ------------------------------------------------------------------ what the picture does not show
not_seen = [
    dict(zh=[[FIRST - 0.9, -0.5], [ZB, -0.5], [ZB, PAR_TOP], [ZS, PAR_TOP], [ZS, top(ZS)], [FIRST - 0.9, top(ZS)]], step=11,
         label="left of the picture's edge:\nnot painted", label_at=[(FIRST + ZB) / 2 - 0.2, 10.5]),
    dict(zh=[[BLOCK_FAR, 0], [HID, 0], [HID, PAR_TOP], [BLOCK_FAR, PAR_TOP]], step=7, label="stone front here is hidden\nbehind the stair block", label_at=[(BLOCK_FAR + HID) / 2, 3.2]),
    dict(zh=[[ZS, C1_TOP], [FAR, C1_TOP], [FAR, SEEN1], [ZS, SEEN1]], step=5),
    dict(zh=[[top_z(C2_TOP), C2_TOP], [FAR, C2_TOP], [FAR, SEEN2], [top_z(SEEN2), SEEN2]], step=5, label="hidden behind the cornice", label_at=[12.6, 17.95]),
    dict(zh=[[ZS, top(ZS)], [FAR + 1.2, top(FAR + 1.2)], [ZS, top(FAR + 1.2)]], label="above the top edge\nof the picture", label_at=[ZS + 2.6, top(FAR) - 2.4]),
]

surfaces = [
    dict(name="stone front", plane_X=STONE_X, poly=[[ZS, 0], [FAR + 3, 0], [FAR + 3, 30], [ZS, 30]]),
    dict(name="brick block and parapet", plane_X=BRICK_X, poly=[[ZB, -1], [BLOCK_FAR, -1], [BLOCK_FAR, PAR_TOP], [ZB, PAR_TOP]]),
]

# ------------------------------------------------------------------ dimensions and labels
dimensions = {
    "main": [
        dict(t="hchain", z=[ZB, BLOCK_FAR, FAR], at_h=-0.75, above=False),
        dict(t="hchain", z=[DV_NEAR, DV_FAR], at_h=24.6),
        dict(t="vchain", h=[0, LANDING, PAR_TOP], at_z=1.7, left=True),
        dict(t="vchain", h=[0, C1, C2], at_z=FAR + 0.75),
        dict(t="vchain", h=[C1_TOP, PIER_TOP], at_z=FAR + 1.6),
    ],
    "stair": [
        dict(t="hchain", z=RISERS[::-1], at_h=2.45),
        dict(t="vchain", h=TREADS[::-1], at_z=2.2, left=True),
        dict(t="hchain", z=[PAR_NEAR, BLOCK_FAR], at_h=8.15),
        dict(t="vchain", h=[LANDING, PAR_TOP], at_z=7.45),
        dict(t="hchain", z=[WIN[0], WIN[2]], at_h=2.62, above=False),
        dict(t="vchain", h=[WIN[1], WIN[3]], at_z=6.85),
        dict(t="hchain", z=[UNDER[0], UNDER[2]], at_h=0.45),
        dict(t="vchain", h=[0, UNDER[3]], at_z=5.45),
    ],
    "upper": [
        dict(t="hchain", z=[BAYS[0][0], BAYS[0][1], BAYS[1][0], BAYS[1][1], PIER_SIDE, FAR], at_h=14.0),
        dict(t="vchain", h=[C1, C1_TOP], at_z=FAR + 0.5),
        dict(t="vchain", h=[C2, C2_TOP], at_z=FAR + 0.5),
        dict(t="vchain", h=[C1_TOP, PIER_TOP], at_z=FAR + 1.3),
        dict(t="hchain", z=[DV_NEAR, DV_FAR], at_h=24.6),
        dict(t="hchain", z=[DV_FRAME[0], DV_FRAME[2]], at_h=18.95),
    ],
}
labels = {
    "main": [
        dict(at=[4.0, 6.5], text="people stand on the landing\n(child, two friars, man in red):\nnot drawn", anchor="mm"),
        dict(at=[9.9, 9.4], text="stone front, X = -4.2 (a choice)", anchor="mm"),
        dict(at=[4.9, 1.2], text="brick block,\nX = -2.84", leader=[-70, 60], anchor="rm"),
        dict(at=[13.6, 22.2], text="dovecote storey", leader=[-150, 40], anchor="rm"),
        dict(at=[9.0, C1], text="lower cornice", leader=[-60, 46], anchor="rm"),
        dict(at=[9.0, C2 + 0.2], text="main cornice", leader=[-60, -46], anchor="rm"),
        dict(at=[FIRST + 1.2, 1.4], text="stair continued by rule", leader=[-10, -70], anchor="mm"),
    ],
    "stair": [
        dict(at=[4.35, 1.05], text="opening under the stair\n(head hidden: about 2.1)", anchor="mm"),
        dict(at=[3.6, 6.4], text="people on the landing:\nnot drawn", anchor="mm"),
        dict(at=[6.13, 6.25], text="sunk\npanel", anchor="mm", bare=1),
        dict(at=[7.5, PAR_TOP], text="coping", leader=[30, -30], anchor="lm"),
    ],
    "upper": [
        dict(at=[7.9, 13.2], text="bay 1", anchor="mm", bare=1),
        dict(at=[11.85, 13.2], text="bay 2", anchor="mm", bare=1),
        dict(at=[9.75, 15.0], text="pier", anchor="mm", bare=1),
        dict(at=[14.55, 15.0], text="far pier", anchor="mm", bare=1),
        dict(at=[13.4, 15.2], text="side of\nthe pier", leader=[-40, 70], anchor="mm"),
        dict(at=[13.0, 22.0], text="dovecote storey\n(plane not checked)", anchor="mm"),
    ],
}
details = [
    dict(layer="stair", title="A. Stair block: stair, landing, parapet", z=[1.6, 8.6], h=[-0.6, 9.0], s=96, tick=0.5, tick_label=1.0),
    dict(layer="upper", title="B. Upper storey, cornices and dovecote storey", z=[6.0, 17.6], h=[10.8, 26.0], s=62, tick=1.0, tick_label=1.0),
]
P_BLOCK = BRICK_X - STONE_X        # 1.36: the brick face stands this far in front of the stone front
profile = [[P_BLOCK, 0], [P_BLOCK, PAR_BOX], [P_BLOCK + 0.1, PAR_BOX], [P_BLOCK + 0.1, PAR_TOP], [P_BLOCK - PAR_THICK - 0.1, PAR_TOP], [P_BLOCK - PAR_THICK - 0.1, PAR_BOX],
           [P_BLOCK - PAR_THICK, PAR_BOX], [P_BLOCK - PAR_THICK, LANDING], [0, LANDING], [0, C1], [C1_OUT, C1 + 0.05], [C1_OUT, C1_TOP], [0, C1_TOP],
           [0, C2], [C2_OUT, C2 + 0.1], [C2_OUT, C2_TOP], [0, C2_TOP], [0, 23.0]]
sections = [dict(title="C. Section across the street side", sub="looking into depth, the street at the right;\nblue: how far out from the stone front.\nTops of the cornices and the width of\nthe landing are not seen: drawn square", h=[-0.6, 23.0], s=40, profile=profile,
                 marks=[[3.0, P_BLOCK], [C1_TOP, C1_OUT], [C2_TOP, C2_OUT]])]

M = []


def meas(key, what, value, sure="", group=""):
    M.append(dict(key=key, what=what, value=round(float(value), 3), sure=sure, group=group))


meas("block_seen", "Brick block: length seen (picture's edge to its far end)", BLOCK_FAR - ZB, "+-0.05", "stair block")
meas("block_far", "Brick block: depth of its far end", BLOCK_FAR, "7.10 ... 7.15", "stair block")
meas("landing_h", "Landing: height above the pavement", LANDING, "+-0.03", "stair block")
meas("landing_l", "Landing: length (top riser to the far end)", BLOCK_FAR - RISERS[0], "+-0.08", "stair block")
meas("rise", "Stair: rise of one step", RISE, "0.36 ... 0.39", "stair block")
meas("going", "Stair: going of one step", GOING, "0.43 ... 0.57 between steps", "stair block")
meas("risers", "Stair: risers from the pavement to the landing (6 seen)", len(RISERS) + n_more, "13 or 14", "stair block")
meas("first", "Stair: depth of the first riser (outside the picture)", FIRST, "-0.4 ... -1.1", "stair block")
meas("parapet_h", "Parapet: height above the landing, with coping", PAR_TOP - LANDING, "+-0.05", "stair block")
meas("parapet_top", "Parapet: top above the pavement", PAR_TOP, "+-0.05", "stair block")
meas("parapet_l", "Parapet: length", BLOCK_FAR - PAR_NEAR, "+-0.05", "stair block")
meas("win_w", "Small window: width of the frame", WIN[2] - WIN[0], "+-0.04", "stair block")
meas("win_h", "Small window: height of the frame", WIN[3] - WIN[1], "+-0.04", "stair block")
meas("win_sill", "Small window: foot of the frame above the pavement", WIN[1], "+-0.04", "stair block")
meas("under_w", "Opening under the stair: width", UNDER[2] - UNDER[0], "+-0.08", "stair block")
meas("under_h", "Opening under the stair: height", UNDER[3], "head hidden; Task II", "stair block")
meas("ahead", "Brick face in front of the stone front", P_BLOCK, "1.1 ... 1.8 with the plane", "planes")
meas("far", "Stone front: depth of the far corner", FAR, "13.9 ... 17.5 with the plane", "stone front")
meas("stone_seen", "Stone front: length seen (picture's edge to the far corner)", FAR - ZS, "scales with the plane", "stone front")
meas("lower_h", "Lower storey: pavement to the lower cornice", C1, "+-0.1", "stone front")
meas("c1_h", "Lower cornice: height of what is seen", C1_TOP - C1, "+-0.05", "stone front")
meas("c1_out", "Lower cornice: stands out", C1_OUT, "+-0.05", "stone front")
meas("upper_h", "Upper storey: lower cornice to the main cornice", C2 - C1, "+-0.1", "stone front")
meas("c2_h", "Main cornice: height of what is seen", C2_TOP - C2, "+-0.05", "stone front")
meas("c2_out", "Main cornice: stands out", C2_OUT, "+-0.05", "stone front")
meas("c2_top", "Main cornice: front top edge above the pavement", C2_TOP, "+-0.1", "stone front")
meas("bay1", "Upper storey: width of bay 1", BAYS[0][1] - BAYS[0][0], "+-0.1", "stone front")
meas("pier1", "Upper storey: width of the pier between the bays", BAYS[1][0] - BAYS[0][1], "+-0.1", "stone front")
meas("bay2", "Upper storey: width of bay 2 (to the side of the far pier)", BAYS[1][1] - BAYS[1][0], "+-0.1; 3.09 to the pier's face", "stone front")
meas("pier2", "Upper storey: width of the far pier's face", FAR - PIER_SIDE, "+-0.1", "stone front")
meas("dove_l", "Dovecote storey: length", DV_FAR - DV_NEAR, "+-0.1", "dovecote")
meas("dove_near", "Dovecote storey: depth of its near end", DV_NEAR, "+-0.1", "dovecote")
meas("dove_seen", "Dovecote storey: seen from this height up", SEEN2, "its foot is hidden", "dovecote")
meas("dove_cut", "Dovecote storey: cut by the picture's top edge at (far end)", top(DV_FAR), "", "dovecote")
proportions = [
    dict(what="Stair: going to rise", a="going", b="rise", near="4 : 3"),
    dict(what="Lower storey to upper storey", a="lower_h", b="upper_h", near="12 : 5"),
    dict(what="Parapet height to landing height", a="parapet_h", b="landing_h", near="6 : 11"),
    dict(what="Bay 2 to bay 1", a="bay2", b="bay1", near="5 : 4 (unequal)"),
    dict(what="Main cornice out to lower cornice out", a="c2_out", b="c1_out", near="3 : 2"),
]

out = dict(
    about="Side view (street elevation) of the left building: its structure. Zr (depth) across, H (height above the pavement) up, in tiles. "
          "plane_X is the plane the part lies in (brick face -2.84, stone front -4.2; a larger X is further out into the street). "
          "seen: all, part or none (not shown by the picture). Structure only: ornament, masonry, people and poles are not measured (see TODO.md).",
    title="Side view of the left building: the structure of its street side, in units of one pavement tile",
    subtitle="From the painting alone, drawn as a person standing in the street sees it: the near end (toward the viewer of the painting) is at the left. Depth Zr and height H as in the floor plan. Camera of Task I; this building's verticals are upright, so no lean is taken out.",
    subtitle2="Structure only: outlines, levels, openings, projections. Dashed: continued by rule. Hatched: not shown by the picture. Ornament, masonry joints, people and poles are left for later (TODO.md).",
    main_title="Street side of the left building, seen square-on from the street: the near end is at the left, depth Zr runs to the right, height H up; blue: lengths in tiles",
    camera=dict(V=[elev.VX, elev.VY], focal_px=elev.D, eye_height=elev.EYE_H, eye_to_row0=elev.Z0, lean=0.0, wall_X=STONE_X, out=OUT), mirror=False, traced=False,
    planes=dict(brick_face=BRICK_X, stone_front=STONE_X, left_edge_on_brick=round(ZB, 2), left_edge_on_stone=round(ZS, 2), stone_hidden_behind_block_to=round(HID, 2),
                wall_seen_again_above_lower_cornice=round(SEEN1, 2), wall_seen_again_above_main_cornice=round(SEEN2, 2)),
    surfaces=surfaces, elements=E, not_seen=not_seen, false_regions=[], silhouette=[], masonry={}, dimensions=dimensions, labels=labels, details=details, sections=sections,
    main=dict(z=[round(FIRST - 1.2, 1), 17.6], h=[-1.4, 26.4], s=58, margin=[60, 16, 60, 44]),
    painting_main=dict(z=[1.8, 17.2], h=[-0.6, 26.4], s=56, title="The painting redrawn as a side view of the left building, seen from the street (near end at the left)",
                       sub="The brick block is taken in its plane (X -2.84), everything else in the plane of the stone front (X -4.2). Yellow: grid of one tile.\n"
                           "Red: measured outlines that lie in those planes. Grey: outside the painted surface. Parts in other planes\n(cornices, people, the dovecote's front) come out displaced or stretched here."),
    sheet_rows=[["stair", "sec:0"], ["upper"]], sheet_left=[["dims", "props"]],
    plane_views=[], overlay_crops=[dict(crop=[31, 17, 640, 1560], scale=1.2, title="upper part"), dict(crop=[31, 1500, 760, 2900], scale=1.0, title="lower part")],
    measures=M, proportions=proportions,
    overlay_legend="red: walls, frames, piers · yellow: openings · green: cornice edges, bands, steps · brown: roof edge",
)
(HERE / "elevation.json").write_text(json.dumps(out, indent=1), encoding="utf-8", newline="\n")
print(len(E), "parts;", len(M), "measures; left edge on brick", round(ZB, 2), "on stone", round(ZS, 2), "; stone hidden to", round(HID, 2),
      "; wall seen again above the cornices from", round(SEEN1, 2), round(SEEN2, 2), "; first riser", round(FIRST, 2))
