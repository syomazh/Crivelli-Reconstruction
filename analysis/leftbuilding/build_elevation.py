"""Task V: assemble elevation.json, the measured parts of the street side of the left building.

The building at the left of the painting: a brick block with an outside stair, a landing and a stone
parapet (plane X -2.84); behind and above it the stone-faced front with two cornices and an upper storey
of piers and sunk bays (X -4.2); on top of that a dovecote storey. Zr (depth) across, H (height above
the pavement) up, in pavement tiles; the side view is drawn as a person in the street sees it, with the
near end at the left.

Reads survey_reports/*.json (stair.json, stone.json, dovecote.json: the zone reports of the three survey
subagents, Prompt 19) and writes elevation.json. Every number is a reading of a survey report, a reading of
the main session that the reports confirm, or a decision between readings. Each decision is written as a
comment here and as an entry of "decisions" in elevation.json (what, options, chosen, why).
analysis/sideview/draw.py draws from elevation.json only:

    python analysis/leftbuilding/build_elevation.py
    python analysis/sideview/draw.py analysis/leftbuilding
"""
import json
import sys
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "sideview"))
import elev  # noqa: E402

R = {p.stem: json.loads(p.read_text(encoding="utf-8")) for p in sorted((HERE / "survey_reports").glob("*.json"))}
EL = {z: {e["id"]: e for e in r["elements"]} for z, r in R.items()}
SE = {z: {s["id"]: s for s in r["series"]} for z, r in R.items()}
SC = {z: {s["id"]: s for s in r["section"]} for z, r in R.items()}
ST, SN, DV = EL["stair"], EL["stone"], EL["dovecote"]
DECISIONS = []


def decide(what, options, chosen, why):
    DECISIONS.append(dict(what=what, options=options, chosen=chosen, why=why))


def f2(v):            # two decimals rounded half up, as draw.fmt prints them
    return str(Decimal(repr(round(float(v), 6))).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


# ------------------------------------------------------------------ planes (tiles)
BRICK_X = -2.84        # street face of the brick stair block. Survey: -2.834 from nine foot points (spread 0.018); the parts are read on -2.84
STONE_X = -4.2         # street face of the stone front: a choice of Task II, kept (decision 1)
SUNK = 0.10            # the field of the upper storey (both bays and the middle pier) is sunk this far behind the outer piers
SUNK_X = STONE_X - SUNK
OUT = 1.0              # toward the street is toward larger X for this building
X_NEAR, X_DEEP = 3.9, 4.57     # the plane of the stone front lies between X -3.9 and -4.57 (decision 1)


def zr_at(z, X):
    """A depth read on the stone front at X -4.2, if that front lies at X -|X| instead."""
    return (z + elev.Z0) * X / abs(STONE_X) - elev.Z0


def zr_range(z):
    return f"{zr_at(z, X_NEAR):.2f}-{zr_at(z, X_DEEP):.2f}"


decide("Plane of the stone front", "anything from X -3.9 (the landing front and the first friar must lie in front of it) to X -4.57 (the stone is seen "
       "at the far corner down to y 2699); nothing in the picture fixes it", "X -4.2, as in Task II",
       "No reading settles it (stone report). Every depth (Zr + 5.95) and height (H - 4.19) on this wall and on the dovecote scales by |X|/4.2: "
       f"the far corner moves from {zr_range(15.46).replace('-', ' to ')} across the range. Ratios of lengths within the wall do not change; ratios that involve "
       "heights measured from the pavement do.")
decide("Plane of the brick face", "X -2.84 (main session, Task II); X -2.834 (survey, nine foot points)", "X -2.84",
       "The two differ by 0.006, under the reading error; the survey's parts are read on -2.84.")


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


def over(h_edge, p, X=STONE_X):
    """Height on the plane X up to which a level ledge at h_edge, standing out p from the stone front, hides it."""
    return elev.EYE_H + (h_edge - elev.EYE_H) * abs(X) / (abs(STONE_X) - p)


def on_plane(z, h, X0, X1):
    """The painted point of (X0, z, h) read on the plane X1."""
    return [float(v) for v in elev.on_wall(*elev.project(X0, z, h, lean=0.0), X0=X1, lean=0.0)]


def clip(poly, f):
    """The part of a polygon where the linear function f(z, h) >= 0 (Sutherland-Hodgman, one edge)."""
    out = []
    for i in range(len(poly)):
        a, b = poly[i], poly[(i + 1) % len(poly)]
        fa, fb = f(*a), f(*b)
        if fa >= 0:
            out.append(a)
        if (fa >= 0) != (fb >= 0):
            t = fa / (fa - fb)
            out.append((a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1])))
    return out


def circle(zc, hc, r, n=16):
    return [(zc + r * np.cos(a), hc + r * np.sin(a)) for a in np.linspace(0, 2 * np.pi, n + 1)[:-1]]


ZB, ZS = edge(BRICK_X), edge(STONE_X)          # 2.52 and 6.58: the picture's left edge on the two planes


def cut(X, h):
    """The nearest depth at which the plane X is painted at height h: the picture's left edge or its top edge, whichever is further."""
    return max(edge(X), top_z(h))

# ------------------------------------------------------------------ brick stair block (stair report)
TREADS = SE["stair"]["tread_tops"]["values"]    # 4.98 (landing) ... 2.31; 1.92 is the foot of slab H
RISERS = SE["stair"]["risers"]["values"]        # 5.13 ... 2.75 (seen); G and H have their risers outside the picture
BACKS = SE["stair"]["slab_backs"]["values"]
LANDING = TREADS[0]                              # 4.98 (main session 5.00)
GOING = float(np.mean(np.diff(RISERS[::-1])))   # 0.476
RISE = float(np.mean(-np.diff(TREADS[:7])))     # 0.372: the seven tread tops of A ... G
BLOCK_FAR = 7.10                                 # survey 7.10 (7.08 above, 7.14-7.17 at the foot); main session 7.12
decide("Landing riser and near end of the parapet box", "Zr 5.20 and 5.15 (main session); 5.13 for both (survey: white riser to grey end at x 209.5 px, "
       "box edge upright at x 209.5-210)", "5.13 for both",
       "Checked on a straightened view of X -2.84: the slab end of the landing and the box both start at 5.13-5.15; riser and box face are one frontal plane.")
decide("Two lower slab ends at the picture's left edge", "not read (main session); slab G (tread top 2.75, end down to 2.31) and slab H (2.31 to its foot 1.92) "
       "seen at x 31-50 px (survey)", "both drawn; their risers (outside the picture) put at 2.27 and 1.79 by the mean going",
       "They are painted; they fix two more tread tops and the slope of the stair down to H 1.92.")
FIRST = EL["stair"]["stair_unseen"]["zh"][-1][0]    # -0.59: the first riser by rule
N_RISERS = 13
decide("Stair below the picture's edge", "13 or 14 risers; the first riser at Zr -0.4 ... -0.9", "13 risers: the six seen, G and H at the mean going 0.476, "
       "then five of 0.384 to the pavement; first riser at Zr -0.59", "By rule (survey), dashed: the picture shows nothing below slab H.")
BOX = (5.13, LANDING, BLOCK_FAR, 7.507)          # parapet box: survey (main session 5.15 ... 7.12, top 7.55)
BOX_BASE, BOX_CAP = 5.27, 7.21                   # joints of its base course and its top course
BOX_T = 0.233                                    # thickness (X -3.073 ... -2.840)
PANEL = (5.72, 5.30, 6.68, 7.20)                 # opening of the sunk marble panel in the box face; marble seen 5.72-6.55, lit reveal 6.55-6.68
COP = SC["stair"]["coping"]["profile"]           # [p, H] from the box face, 7.507 ... 7.693
COP_TOP, COP_P = 7.693, 0.112
COP_FAR = 7.43                                   # the coping's top member runs on to here; the fillet stops at the block's end 7.10 (verification: 7.38, 7.43, 7.47)
decide("Top of the parapet box and of the coping", "7.55 and 7.72 (main session); 7.507 and 7.693 (survey, foot of the fillet and top of the fascia, "
       "level along the street side)", "7.507 and 7.693", "The survey read both at the near end and along the side at two depths; they agree to 0.01.")
decide("Far end of the coping", "Zr 7.8 (7.5 ... 7.9, main session); top member to 7.47, fillet to 7.10 (survey); 7.38 (blind re-measurement); "
       "7.40-7.45 (code check); 7.43 (the end of the lit top strip at x 328.6 px, Prompt 19 check)", "fascia to 7.43 (7.38-7.47), curved member to 7.2, fillet to 7.10, "
       "with the S-shaped end outline of the survey drawn to 7.43", "Four readings on the fascia's plane X -2.728 give 7.38 to 7.47; 7.43 is their middle. "
       "That the top member runs 0.33 past the block's end (0.22 more than a return of its 0.11 overhang) is painted so (an inconsistency, listed).")
WIN = (5.42, 2.87, 6.58, 3.57)                   # small window: stone frame (survey; main session 5.42 ... 6.60, 2.87 ... 3.58)
WIN_O = (5.73, 2.98, 6.33, 3.47)                 # its opening (main session 5.72 ... 6.33, 3.03 ... 3.45)
decide("Foot and head of the small window's opening", "3.03 and 3.45 (main session); 2.98 and 3.47 (survey)", "2.98 and 3.47",
       "3.03 is the inner edge of the sill seen from above, not the edge of the opening in the face (survey).")
UNDER = (3.54, 0.0, 5.19, 1.90)                  # opening under the stair, up to the springing of its head
HEAD = EL["stair"]["under_head_rule"]["zh"]      # segmental head by rule, crown 2.285
CROWN = max(h for z, h in HEAD)
decide("Head of the opening under the stair", "flat head at H 2.1 (main session, from Task II); arched head springing at H 1.90 (survey); its crown hidden by the wing",
       "an arch springing at 1.90, drawn by rule as a segmental arch through both springings with the painted slope (crown 2.29), dashed",
       "Checked on a straightened view: the near jamb turns into a curve at H 1.90-1.95 and the dark soffit inside rises with it; a flat head at 2.1 is not painted. "
       "A semicircle (crown 2.73) rises much faster at the springing than the painted edge.")

# ------------------------------------------------------------------ stone front (stone report; dovecote report as a check)
FAR = 15.46            # far corner: x 346.0 from y 920 to 2697 (stone report); 15.50 between the cornices (dovecote report, x 346.8); main session 15.48
decide("Far corner of the stone front", "15.48 (main session); 15.46 (stone report: one upright line at x 346.0 from y 920 to 2697); 15.50 (dovecote report: x 346.8 between the cornices)",
       "15.46 for the whole height, the dovecote's far corner included", "The longest reading; the three differ by 0.04 (under 1 px).")
SEC1 = SC["stone"]["lower_cornice"]["profile"]   # [p, H], red band 11.44-11.565 then the cornice to its corona top 11.77
SEC2 = SC["stone"]["main_cornice"]["profile"]    # [p, H], frieze 15.93-16.47 then the cornice to 16.89
BAND1 = (11.44, 11.565, 0.045)                   # red band under the lower cornice: bottom, top, projection
C1_SOFFIT, C1_CORONA, C1_TOP, C1_OUT = 11.565, 11.62, 11.77, 0.40
FRIEZE = (15.93, 16.47)
C2_FILLET, C2_CYMA, C2_CORONA, C2_TOP, C2_OUT = 16.47, 16.57, 16.63, 16.89, 0.59
decide("Red band under the lower cornice", "11.50-11.67 (main session, on the wall plane); 11.49-11.64 (dovecote report, wall plane); 11.44-11.565 on its own plane, standing out 0.045 (stone report)",
       "11.44-11.565 on X -4.155", "Read on the wall plane a band that stands out comes out 0.06-0.10 too high; the stone report moved it to its own plane.")
decide("Lower cornice", "springs 11.67, top edge 11.85 (main session); springs 11.555, top 11.77, out 0.40 (stone report, end profile at the far corner); "
       "11.55, top 11.75, out 0.40-0.41 (dovecote report)", "the stone report's section: fillet, ogee soffit and corona 11.62-11.77, out 0.40",
       "The two reports agree within 0.02. Their top edge also predicts where the wall is seen again (12.57), which the painting shows; 11.85 does not.")
decide("Main cornice and the red frieze", "frieze 15.98-16.55, springs 16.55 (main session); frieze 15.93-16.47, two fillets, ogee, corona 16.63-16.89, out 0.59 (stone report); "
       "springs 16.46, corona 16.66-16.90 (dovecote report)", "the stone report's section", "The two reports agree within 0.03; 16.55 is the bottom of the second member, not the springing.")
SEEN1, SEEN1S = 12.57, 12.77                     # the wall is seen again above the lower cornice from here (on X -4.2; on the sunk field X -4.30)
SEEN2 = 19.0                                     # ... and above the main cornice (18.97 by the stone report, 19.0 by the dovecote report)
UP = SE["stone"]["upper_storey_rhythm"]["values"]    # 6.89 | 9.325 | 10.90 | 13.58 | 15.46 on the sunk field
BAY1, PIER1, BAY2 = (UP[0], UP[1]), (UP[1], UP[2]), (UP[2], UP[3])
OPEN1, OPEN2 = (7.81, 8.74, 15.23), (11.67, 12.85, 15.20)    # openings in the bays: near jamb, far jamb (= far reveal), head
FIELD_TOP, PIER_TOP = 15.90, 15.93
decide("Bays of the upper storey", "bay 1 6.87-8.98 and bay 2 10.54-13.17 on the wall plane, sunk about 0.1 (main session); bay 1, middle pier and bay 2 all in one field "
       "sunk 0.10 behind the outer piers, bays 6.89-9.325 and 10.90-13.58 on that plane (stone report)", "the stone report's sunk field X -4.30",
       "Two independent readings give the sinking (the lit side face of the far pier and the underside band over the bays, s 0.094-0.112), and no side face shows "
       "at the middle pier, so it is sunk with the bays. Read on its own plane the field gives nearly equal bays (2.44 and 2.68).")
decide("The lighter salmon panels in the bays", "panels on the wall (main session); the far reveals of two tall openings at least 0.29 deep (stone report)",
       "far reveals of openings; the dark triangles above them are the undersides of the heads", "The top edge of each panel passes through the eye point, "
       "as only a face square to the wall can; with the head heights it predicts the edges at the near jambs to 0.05.")

# ------------------------------------------------------------------ dovecote storey (dovecote report)
DV_NEAR, DV_FAR = 11.82, FAR
EAVES_N, EAVES_F = 21.84, 21.78
RIDGE_Z, RIDGE_H = 14.13, 24.20                   # apex of the gable on the wall plane: painted, 13 px below the picture's top edge (Prompt 22)
SLOPE = (RIDGE_H - EAVES_F) / (DV_FAR - RIDGE_Z)  # 1.82 (61 degrees), the far rake
SLOPE_N = (RIDGE_H - EAVES_N) / (RIDGE_Z - DV_NEAR)     # 1.02 (46 degrees), the near rake
decide("Plane of the dovecote storey", "any X along the sight lines (its own edges cannot tell); flush with the stone front X -4.2; set forward to the cornice's edge X -3.61 "
       "(then Zr 9.33-12.45, eaves 19.4)", "flush, X -4.2: Zr 11.82-15.46", "Its far corner is the same pixel column (x 346) as the stone front's far corner; "
       "with any other plane the two would part. It moves with the stone front if that plane is changed.")
decide("Roof of the dovecote", "edge of the roof stopping at (15.42, 22.14) (main session); far rake painted, near rake and a ridge at (13.64, 25.09) by symmetry, "
       "above the picture's top edge (dovecote report, first drawing); both rakes painted, apex just inside the picture (Prompt 22)",
       f"the gable as painted: near rake from (11.82, 21.84) to the apex ({RIDGE_Z}, {RIDGE_H:.2f}), slope {SLOPE_N:.2f}; far rake down to (15.46, 21.78), slope {SLOPE:.2f}",
       "The lower edge of the brown band is level over the white front face and bends exactly at the near corner (x 255 px); from there it runs dead straight (rms 0.2 px) over the "
       "grey side wall and meets the far rake at x 316.8 px. On the wall plane that is a near slope that ends on the far rake: (14.13, 24.20) lies on both. The brick tower "
       "behind shows the same roof whole: scalloped tile ends over its front, a tiled near slope narrowing to the ridge, an ochre underside on the far slope only. "
       "A symmetrical gable would put the apex at Zr 13.64, H 25.1 (y -130 px), 147 px above the edge of the painted surface; nothing of it is painted.")
decide("Chain-patterned brown band along the top edge over the dovecote", "a painted border (dovecote report, first drawing); an eaves band on the front (verification); "
       "the tiled near slope of the roof (Prompt 22)", "the near slope: the chain is the row of tile ends over the front face, the part over the side wall is the edge of the tiles "
       "(verge) with their joints; drawn 0.14 thick over the near rake, its top cut by the picture's edge (dashed)",
       "It stops at the dovecote's outline at both ends, shows curved tile joints, and has the same form as the roof of the brick tower behind.")
decide("Brick tower beyond the far corner", "part of the left building; another building", "another building, not drawn",
       "The coping of the terrace over the gate (Zr 31.8) runs unbroken in front of its base (dovecote report).")

HID = behind(BLOCK_FAR, BRICK_X, STONE_X)      # 13.35: in the painting the stone front is hidden by the block nearer than this

E = []
ALL = ("main", "stair", "window", "parapet", "upper", "dovecote", "small")
RED, BRICK, STONE, MARBLE, SLAB = [205, 120, 80, 120], [205, 110, 80, 40], [236, 232, 222], [150, 165, 95, 120], [200, 200, 196, 150]
FIELD, PIERC, PLASTER = [215, 135, 95, 70], [170, 160, 120, 40], [205, 205, 208, 90]
SRC = {"stair": "stair report", "stone": "stone report", "dovecote": "dovecote report"}


def part(id, name, kind, shape, zh, X, seen="all", conf="medium", note="", layers=ALL, src="", **kw):
    E.append(dict(id=id, name=name, kind=kind, shape=shape, zh=[[round(float(a), 3), round(float(b), 3)] for a, b in zh],
                  plane_X=round(float(X), 3), seen=seen, confidence=conf, note=note, source=src, layers=list(layers), **kw))


def rect(id, name, kind, r, X, **kw):
    part(id, name, kind, "rect", [(r[0], r[1]), (r[2], r[3])], X, **kw)


def from_report(zone, eid, id=None, **kw):
    """A part as the report gives it (outline, plane, how much is seen, confidence, note); kw overrides."""
    e = EL[zone][eid]
    d = dict(name=e["name"], kind=e["kind"], shape=e["shape"], zh=e["zh"], X=e["plane_X"], seen=e["seen"], conf=e["confidence"], note=e["note"],
             src=f"{SRC[zone]} {eid}")
    d.update(kw)
    part(id or eid, d.pop("name"), d.pop("kind"), d.pop("shape"), d.pop("zh"), d.pop("X"), **d)


UPPER = ("main", "upper", "small")


def member(id, name, kind, X, h0, h1, fill, src, note="", conf="medium", layers=("main", "upper"), width=None, **kw):
    """A level member of the stone front on its own plane X, from where the picture cuts it to the far corner. Its near end is not an end of
    the member: it is left open, the cut is dashed, and the two long edges are continued 1 tile by rule, dashed (verification, completeness F07)."""
    z0, z1 = cut(X, h0), cut(X, h1)
    extra = {"width": width} if width else {}
    part(id, name, kind, "polygon", [(z1, h1), (FAR, h1), (FAR, h0), (z0, h0)], X, seen="part", conf=conf, fill=fill, open=1, src=src, note=note, layers=layers,
         **extra, **kw)
    part(id + "_cut", name + ": cut by the picture's edge (not an end)", "hidden", "line", [(z0, h0), (z1, h1)], X, seen="none", no_overlay=1, layers=layers)
    zc = min(z0, z1) - 1.0
    part(id + "_on", name + ": continued by rule beyond the picture's edge", "hidden", "line", [(z0, h0), (zc, h0)], X, seen="none", no_overlay=1, layers=layers)
    part(id + "_on2", name + ": continued by rule beyond the picture's edge", "hidden", "line", [(z1, h1), (zc, h1)], X, seen="none", no_overlay=1, layers=layers)
DOVE = ("main", "dovecote", "small")
LOW = ("main", "stair", "window", "parapet", "small")

# ---- stone front, back to front: wall, lower storey, lower cornice, upper storey, main cornice
part("stone_corner", "Stone front: far corner", "wall", "line", [(FAR, 0.36), (FAR, PIER_TOP)], STONE_X, conf="high", src="stone report far_corner", width=3,
     note="X -4.2 is a choice (-3.9 ... -4.57). The far corner is one upright line at x 346.0 from y 920 to 2697 (H 0.36); below, the wing hides it.", layers=("main", "upper", "small"))
part("stone_foot", "Stone front: foot and lowest part of the far corner (hidden by the block and the wing)", "wall", "line", [(ZS, 0), (FAR, 0), (FAR, 0.36)], STONE_X, seen="none",
     conf="medium", src="stone report hidden_wing", no_overlay=1, layers=("main", "small"))
part("stone_edge", "Stone front at the picture's left edge", "wall", "line", [(ZS, 7.693), (ZS, top(ZS))], STONE_X, seen="none", no_overlay=1, layers=("main", "upper"),
     note="Not an end of the building: the picture stops here (Zr 6.58 on X -4.2).")
CRACK_PX = [(332.1, 2320.4), (329.6, 2327.1), (327.4, 2335.7), (326.4, 2339.3), (322.4, 2343.9), (316.4, 2347.5), (315.3, 2353.6), (312.8, 2360.0), (309.2, 2369.3)]
from_report("stone", "crack_lower", layers=("main",), zh=[elev.on_wall(x, y, X0=STONE_X, lean=0.0) for x, y in CRACK_PX],
            src="Prompt 22 (traced at 14 times; stone report crack_lower)")
part("wall_marks", "Stone front: round pits or studs (one mark each)", "band", "points",
     [(14.19, 1.08), (14.15, 2.38), (14.71, 4.09), (14.58, 5.69), (14.49, 6.68), (14.49, 7.61), (13.94, 7.88), (8.46, 11.03), (8.98, 10.71)], STONE_X, conf="medium",
     src="stone report small_boss; verification F03", layers=("main",), no_overlay=1,
     note="About 0.05 across, light on one side and dark on the other; the stone also carries short slanting tool marks everywhere. The last two are chipped joints. The clearest ones only.")
member("band1", "Red band under the lower cornice", "band", STONE_X + BAND1[2], BAND1[0], BAND1[1], RED, "stone report red_band_lower", conf="medium",
       note="0.125 high, standing out 0.045 (0.034-0.047). On the wall plane it reads 11.50-11.65. The picture's left edge cuts it at 6.45.")
member("c1_soffit", "Lower cornice: fillet and ogee soffit (seen from below)", "moulding", STONE_X + 0.2, C1_SOFFIT, C1_CORONA, STONE, "stone report lower_cornice_fillet, lower_cornice_soffit",
       width=1, no_overlay=1, note="From p 0.08 at 11.555 to p 0.40 at 11.645; seen from below, in square-on view it fills 11.565-11.62. Drawn on X -4.0 (0.20 out, the middle of the soffit). See section G.")
member("c1_corona", "Lower cornice: corona front", "moulding", STONE_X + C1_OUT, C1_CORONA, C1_TOP, STONE, "stone report lower_cornice_corona", conf="high",
       note="Stands out 0.40 (0.38-0.42), 0.15 high; level from Zr 7 to 16.5. Its top is never seen. The picture's left edge cuts it at 5.39.")
# upper storey: the near and far piers in the wall plane, the field between them sunk 0.10 (bays and middle pier)
rect("pier0", "Upper storey: near pier (only its far part, at the picture's edge)", "pier", (ZS, C1_TOP, UP[0], PIER_TOP), STONE_X, fill=PIERC, seen="part", conf="high", src="stone report pier_0",
     layers=UPPER, note="Its near part is outside the picture.")
rect("field", "Upper storey: field sunk 0.10 behind the piers", "wall", (UP[0], C1_TOP, UP[3], FIELD_TOP), SUNK_X, nofill=1, width=2, seen="part", conf="medium", src="stone report sunk_field",
     layers=UPPER, note="Bays and middle pier in one plane set back 0.10 (0.094-0.112). Its foot is hidden behind the lower cornice (seen from 12.77).", no_overlay=1)
rect("soffit_field", "Underside of the frieze over the sunk field", "band", (UP[0], FIELD_TOP, UP[3], PIER_TOP), SUNK_X, conf="medium", src="stone report soffit_over_sunk_field",
     layers=UPPER, fill=[110, 63, 43, 160], no_overlay=1)
for i, ((a, b), (o0, o1, oh)) in enumerate(zip((BAY1, BAY2), (OPEN1, OPEN2))):
    n = i + 1
    rect(f"bay{n}", f"Upper storey: red field of bay {n}", "frame", (a, C1_TOP, b, FIELD_TOP), SUNK_X, fill=FIELD, seen="part", conf="medium", src=f"stone report bay_{n}", layers=UPPER,
         note=f"{b - a:.2f} wide on the sunk plane. Its foot is hidden behind the lower cornice.")
    rect(f"open{n}", f"Bay {n}: tall opening (window or deep niche)", "opening", (o0, SEEN1S, o1, oh), SUNK_X, seen="part", conf="medium", src=f"stone report bay_{n}_opening" if n == 1 else "stone report bay_2_opening",
         layers=UPPER, note=f"{o1 - o0:.2f} wide, head {oh}; at least 0.29 deep behind the bay face; foot hidden (below 12.77); its back is never seen.")
    part(f"open{n}_hidden", f"Bay {n}: opening, foot hidden behind the lower cornice", "opening", "polygon", [(o0, SEEN1S), (o0, C1_TOP), (o1, C1_TOP), (o1, SEEN1S)], SUNK_X,
         seen="none", conf="low", open=1, nofill=1, no_overlay=1, layers=UPPER)
    part(f"reveal{n}", f"Bay {n}: far reveal of the opening, edge-on (lit salmon panel in the painting)", "frame", "line", [(o1, SEEN1S), (o1, oh)], SUNK_X, conf="medium",
         src=f"stone report bay_{n}_far_reveal" if n == 1 else "stone report bay_2_opening", layers=UPPER, no_overlay=1,
         note="A face square to the wall at Zr " + f"{o1}" + ", from X -4.30 to at least -4.59.")
    part(f"head{n}", f"Bay {n}: head of the opening", "frame", "line", [(o0, oh), (o1, oh)], SUNK_X, conf="medium", width=1, src="stone report bay heads", layers=UPPER)
rect("pier1", "Middle pier (sunk with the bays)", "pier", (PIER1[0], C1_TOP, PIER1[1], FIELD_TOP), SUNK_X, fill=PIERC, seen="part", conf="medium", src="stone report pier_1", layers=UPPER,
     note="1.58 wide. Its painted courses lie on the same lines to V as the outer piers' courses, so on the sunk plane they come out 0.25 higher (an inconsistency). The near pier's courses do not quite run to V.")
part("pier2_side", "Far pier: its near side face (lit return of the sinking), edge-on", "pier", "line", [(UP[3], SEEN1), (UP[3], PIER_TOP)], STONE_X, conf="medium",
     src="stone report far_pier_side_face", layers=UPPER, note="Frontal face at Zr 13.58 from X -4.2 to -4.30; its painted near edge leans, 13.53 at H 13 to 13.65 at 15.5.")
rect("pier2", "Upper storey: far (corner) pier", "pier", (UP[3], C1_TOP, FAR, PIER_TOP), STONE_X, fill=PIERC, seen="part", conf="high", src="stone report far_pier", layers=UPPER,
     note="1.88 wide; bed joints 12.93, 13.42, 13.90, 14.62, 15.18.")
member("frieze", "Red frieze under the main cornice", "band", STONE_X, FRIEZE[0], FRIEZE[1], RED, "stone report frieze_red; dovecote report band2_end", conf="high",
       note="Flush with the pier faces, 0.54 high, plain.")
member("c2_fillets", "Main cornice: two fillets", "moulding", STONE_X + 0.13, C2_FILLET, C2_CYMA, STONE, "stone report main_cornice_fillets", width=1, no_overlay=1,
       note="p 0.05 at 16.50 to 0.21 at 16.57; drawn on X -4.07 (0.13 out, the middle of the fillets); see section H.")
member("c2_cyma", "Main cornice: ogee soffit (seen from below)", "moulding", STONE_X + 0.35, C2_CYMA, C2_CORONA, STONE, "stone report main_cornice_cyma", width=1, no_overlay=1,
       note="p 0.21 at 16.57 to 0.50 at 16.675 (the drip); drawn on X -3.85 (0.35 out, the middle of the ogee); see section H.")
member("c2_corona", "Main cornice: corona front", "moulding", STONE_X + C2_OUT, C2_CORONA, C2_TOP, STONE, "stone report main_cornice_corona", conf="high",
       note="Stands out 0.59 (0.56-0.60), 0.26 high; level from Zr 9.5 to 17.8. The picture's top edge cuts its lower arris at 6.46, its top arris at 6.72. Its top is never seen.")
# hidden parts of the stone front in the painting (outlines on the wall plane; masonry continued by rule there)
# (stone report: the block hides from Zr 9.17 on, the landing's front below H 5.1-5.3 nearer than that; the rest is covered by the people, below)
HID_BLOCK = [(ZS, 0.0), (ZS, 5.1), (9.17, 5.3), (9.17, 9.0), (11.2, 9.55), (14.55, 9.55), (14.55, 9.3), (HID, 9.3), (HID, 0.0)]
part("hid_block", "Stone front hidden in the painting by the stair block and its coping", "hidden", "polygon", HID_BLOCK, STONE_X, seen="none", conf="medium", nofill=1,
     src="stone report hidden_stair_block", no_overlay=1, layers=(), note="In the side view this wall is not behind the block; the painting shows the block here. Courses continued by rule.")
from_report("stone", "hidden_wing", id="hid_wing_stone", nofill=1, no_overlay=1, layers=("main",))

# ---- dovecote storey (X -4.2)
part("dv_wall", "Dovecote storey: side face with its gable, as painted", "wall", "polygon",
     [(DV_NEAR, SEEN2), (DV_NEAR, EAVES_N), (RIDGE_Z, RIDGE_H), (DV_FAR, EAVES_F), (DV_FAR, SEEN2)], STONE_X,
     conf="high", open=1, fill=PLASTER, src="dovecote report dv_side_seen; gable: Prompt 22", layers=DOVE,
     note="Grey plaster, drawn flush with the stone front (its far corner is on the stone front's far corner line). Seen from 19.0 up to both rakes.")
part("dv_foot", "Dovecote storey: foot hidden behind the main cornice", "wall", "polygon", [(DV_NEAR, SEEN2), (DV_NEAR, C2_TOP), (DV_FAR, C2_TOP), (DV_FAR, SEEN2)], STONE_X,
     seen="none", conf="medium", open=1, nofill=1, no_overlay=1, src="dovecote report dv_side_foot", layers=DOVE,
     note="Taken to stand on the main cornice, foot at about 16.9; its top surface is never seen.")
TILES = 0.14                                       # height of the tile layer seen over the near rake (0.16 at the corner, 0.12 at the apex: the picture ends there)
part("dv_tiles", "Dovecote roof: tiled near slope, edge of the tiles", "roof", "polygon",
     [(DV_NEAR - 0.1, EAVES_N - 0.1 * SLOPE_N), (RIDGE_Z, RIDGE_H), (RIDGE_Z, RIDGE_H + TILES), (DV_NEAR - 0.1, EAVES_N - 0.1 * SLOPE_N + TILES)], STONE_X, seen="part", conf="medium",
     src="Prompt 22", layers=DOVE, no_overlay=1, dash=1, fill=[165, 100, 70, 150],
     note="Its lower edge is painted; its top is cut by the picture's top edge, so the layer may be thicker. The overhang of the tile ends beyond the front face (0.1) is assumed.")
part("dv_rake_near", "Dovecote roof: near rake (the tiles meet the side wall)", "roof", "line", [(DV_NEAR, EAVES_N), (RIDGE_Z, RIDGE_H)], STONE_X, conf="high",
     src="Prompt 22", layers=DOVE, width=3, note=f"Slope {SLOPE_N:.2f} (46 degrees); straight to 0.2 px in the painting.")
part("dv_rake", "Dovecote roof: far rake (underside of the far slope meets the side wall)", "roof", "line", [(DV_FAR, EAVES_F), (RIDGE_Z, RIDGE_H)], STONE_X, conf="medium",
     src="dovecote report dv_roof_far_rake", layers=DOVE, width=3, note=f"Slope {SLOPE:.2f} (61-63 degrees), from the far eaves corner to the apex.")
# verge board: stands 0.26-0.37 out toward the street; its height is not seen: drawn as thick as the tiles of the near slope, dashed
VB = TILES
part("dv_verge", "Dovecote roof: verge board over the far rake (0.26-0.37 out)", "roof", "polygon",
     [(DV_FAR, EAVES_F), (RIDGE_Z, RIDGE_H), (RIDGE_Z, RIDGE_H + VB), (DV_FAR, EAVES_F + VB)], -3.9, seen="part", conf="low", dash=1,
     src="dovecote report dv_verge", layers=DOVE, no_overlay=1, note="Ochre underside and a reddish edge about 0.1 thick, standing out 0.26 at the eaves, 0.37 at the top. Its height above the rake is not seen.")
for k, (z, h) in enumerate(SE["dovecote"]["purlin_ends"]["values"]):
    rect(f"dv_block{k + 1}", "Dovecote roof: block end under the far slope", "roof", (z - 0.075, h - 0.05, z + 0.075, h + 0.05), STONE_X, width=1, conf="medium", fill=[190, 140, 60],
         src="dovecote report dv_purlin_ends", layers=DOVE, note="One of eight, about 0.1 high and 0.12-0.2 long, as they appear on the wall plane; spacing 0.50 at the top to 0.22 at the foot.")
for i in range(1, 6):
    from_report("dovecote", f"dv_hole{i}", layers=DOVE, fill=[70, 70, 75])
from_report("dovecote", "dv_hole_upper", layers=DOVE, fill=[70, 70, 75])
from_report("dovecote", "dv_window_frame", layers=DOVE, fill=STONE)
part("dv_sill_joint", "Framed opening: joint over the sill strip", "frame", "line", [(13.13, 19.655), (14.26, 19.655)], STONE_X, width=1, conf="medium",
     src="dovecote report dv_window_frame", layers=DOVE, no_overlay=1)
from_report("dovecote", "dv_window_opening", layers=DOVE, fill=[70, 70, 75])
part("dv_far_corner", "Dovecote: far corner", "wall", "line", [(DV_FAR, SEEN2), (DV_FAR, EAVES_F)], STONE_X, conf="high", src="dovecote report dv_far_corner", layers=DOVE)
part("dv_near_corner", "Dovecote: near corner (its front face is edge-on here)", "wall", "line", [(DV_NEAR, SEEN2), (DV_NEAR, EAVES_N)], STONE_X, conf="high", width=3,
     src="dovecote report dv_near_corner, dv_front_face", layers=DOVE,
     note="The front face (white, lit, at least 0.81 wide) carries the eaves band and one square hole with a dove; edge-on in the side view.")
# the poles, seen end-on from the street
POLES = SE["dovecote"]["pole_fixings"]["values"]
for i, (z, h, xt) in enumerate(POLES):
    n = i + 1
    rad = {1: 0.105, 2: 0.109, 3: 0.113}[n] / 2
    part(f"pole{n}", f"Pole {n}, seen end-on: runs {xt - STONE_X:.2f} out toward the street", "pole", "polygon", circle(z, h, rad, 12), STONE_X, conf="high" if n > 1 else "medium",
         src=f"dovecote report pole{n}", layers=DOVE, no_overlay=1,
         note=f"Fixed in the side face at (Zr {z}, H {h}); its tip at X {xt}: length {xt - STONE_X:.2f}. Thickness {2 * rad:.2f} at the wall, tapering to 0.04. "
              + {1: "One dove on it.", 2: "Three doves on it.", 3: "Three doves on it."}[n])
    part(f"pole{n}_root", f"Pole {n}: fixing point", "pole", "points", [(z, h)], STONE_X, conf="high", src=f"dovecote report pole{n}", layers=("main",))

# the doves on the poles: painted from the front; from the street only their heights are known
def dove(z, h0, h1, L=0.72):
    """A sitting bird in profile, L long, from h0 (feet on the pole) to h1 (top of the head): a schematic outline."""
    s = [(-.36, .02), (-.28, .16), (-.12, .34), (.04, .62), (.10, .86), (.17, 1.0), (.26, .97), (.30, .88), (.36, .84), (.29, .78), (.30, .55), (.24, .28), (.12, .08), (.02, .0), (-.12, .05)]
    return [(z + a * L / 0.72, h0 + b * (h1 - h0)) for a, b in s]


for n, (z, h, xt) in enumerate(POLES, 1):
    h1, what = {1: (24.14, "one dove, H 23.55-24.14"), 2: (20.91, "three doves, H 20.2-20.9, the outermost with raised wings to 21.27"), 3: (20.76, "three doves, H 20.1-20.76")}[n]
    part(f"doves{n}", f"Doves on pole {n}: {what}", "hidden", "polygon", dove(z, h + 0.05, h1), xt - 0.6, seen="part", conf="low", dash=1, fill=[225, 225, 215, 170],
         no_overlay=1, src=f"dovecote report doves_pole{n}", layers=DOVE,
         note="Height as painted; the outline in the side view is schematic (the painting shows the birds across the pole, not from the street). Birds on one pole stand behind one another here.")

# ---- brick stair block, in front (X -2.84)
BLOCK = [tuple(p) for p in ST["block_outline"]["zh"]]
part("block", "Brick stair block: outline of its street face", "wall", "polygon", BLOCK[:3] + [(BLOCK_FAR, BOX[3]), (BOX[0], BOX[3])] + BLOCK[4:], BRICK_X, conf="high",
     fill=BRICK, src="stair report block_outline, block_far_end", open=1,
     note="Face X -2.84 (-2.834 from nine foot points). Cut by the picture's left edge at Zr 2.52; its far end (7.10) is a silhouette edge, the end face is not seen.")
part("block_far", "Far end of the brick block and of the parapet box", "wall", "line", [(BLOCK_FAR, 0), (BLOCK_FAR, BOX[3])], BRICK_X, conf="high", src="stair report block_far_end",
     width=3, note="7.08 above, 7.14-7.17 at the foot.")
part("block_edge", "Brick block at the picture's left edge", "wall", "line", [(ZB, 0), (ZB, 2.75)], BRICK_X, seen="none", no_overlay=1, src="stair report picture_edge",
     layers=("main", "stair"), note="Not an end of the block: the picture stops here.")
from_report("stair", "pavement_foot", id="pavement", name="Pavement of the street (H 0)", kind="ground", zh=[(FIRST - 0.9, 0), (FAR + 1.6, 0)], no_overlay=1)
for k, c in enumerate("ABCDEFGH"):
    from_report("stair", f"slab_{c}", fill=SLAB, layers=LOW)
from_report("stair", "stair_outline", layers=LOW, width=2)
from_report("stair", "stair_unseen", no_overlay=1, layers=("main", "stair"))
part("landing", "Landing (top of slab A), seen at its front edge", "step", "line", [(BOX[0], LANDING), (BLOCK_FAR, LANDING)], BRICK_X, conf="high", src="stair report landing",
     layers=LOW, no_overlay=1, note="H 4.98; at least 0.87 wide (riser A is seen to X -3.71); what closes it at the far end is hidden below the parapet.")
# opening under the stair
rect("under", "Opening under the stair: jambs up to the springing", "opening", UNDER, BRICK_X, conf="high", src="stair report under_open", layers=LOW,
     note="Span 1.65; at least 0.48 deep (its far reveal is seen square-on to X -3.32); niche or passage not settled.")
part("under_head", "Opening under the stair: segmental head by rule", "opening", "polygon", HEAD, BRICK_X, seen="none", conf="low", fill=[150, 150, 155, 90],
     src="stair report under_head_rule", layers=LOW, no_overlay=1, note=f"Through the springings with the painted slope: radius 1.08, crown {CROWN:.2f}. A semicircle would give 2.73.")
from_report("stair", "under_intrados", layers=LOW, width=3)
from_report("stair", "under_extrados", layers=LOW, dash=1)
# small window
from_report("stair", "win_frame", fill=STONE, layers=LOW)
part("win_head_joint", "Small window: joint under the head piece", "frame", "line", [(WIN[0], WIN_O[3]), (WIN[2], WIN_O[3])], BRICK_X, width=1, conf="high", src="stair report win_head",
     layers=LOW, no_overlay=1)
part("win_sill_joint", "Small window: joint over the sill piece", "frame", "line", [(WIN[0], WIN_O[1]), (WIN[2], WIN_O[1])], BRICK_X, width=1, conf="high", src="stair report win_sill",
     layers=LOW, no_overlay=1)
from_report("stair", "win_open", layers=LOW)
for k in (1, 2, 3):
    from_report("stair", f"win_spike{k}", layers=("main", "stair", "window"), width=3)
    z0, h0 = EL["stair"][f"win_spike{k}"]["zh"][1]
    part(f"win_tip{k}", "Small window: tip of the spike", "bar", "points", [(z0, h0)], BRICK_X, conf="medium", src="stair report", layers=("window",), no_overlay=1)
# parapet box, panel and coping
rect("box", "Parapet: stone box on the landing (street face)", "pier", BOX, BRICK_X, fill=[205, 205, 200, 70], conf="high", src="stair report box", layers=LOW,
     note=f"Flush with the brick face below, {BOX_T} thick (X -3.073 ... -2.840).")
part("box_base", "Parapet box: joint over its base course", "band", "line", [(BOX[0], BOX_BASE), (BOX[2], BOX_BASE)], BRICK_X, conf="high", src="stair report box_base", layers=LOW)
part("box_cap", "Parapet box: joint under its top course", "band", "line", [(BOX[0], BOX_CAP), (BOX[2], BOX_CAP)], BRICK_X, conf="high", src="stair report box_top", layers=LOW)
rect("panel", "Parapet box: sunk marble panel (no frame moulding)", "relief", PANEL, BRICK_X, fill=MARBLE, conf="high", src="stair report box_panel", layers=LOW,
     note="Opening in the face 0.96 x 1.90; sunk about 0.03 (the lit strip that the painting shows at 6.55-6.68 on this plane is its far reveal, edge-on in a square view). Stiles 0.59 and 0.42: not centred.")
rect("cop_fillet", "Coping: bottom fillet", "moulding", (BOX[0], 7.507, BLOCK_FAR, 7.528), -2.826, fill=STONE, width=1, conf="medium", src="stair report coping_fillet", layers=LOW)
rect("cop_cyma", "Coping: curved member", "moulding", (BOX[0], 7.528, 7.2, 7.627), -2.79, fill=STONE, width=1, conf="medium", src="stair report coping_cyma", layers=LOW)
rect("cop_fascia", "Coping: top member (fascia)", "moulding", (BOX[0], 7.627, COP_FAR, COP_TOP), -2.728, fill=STONE, conf="medium", src="stair report coping_fascia", layers=LOW,
     note="Stands out 0.112; runs on 0.33 past the block's end (7.43; readings 7.38-7.47) while the fillet stops at it (painted so).")
from_report("stair", "coping_far_end", layers=("main", "stair", "parapet"), no_overlay=1,
            zh=[(7.1, 7.505), (7.2, 7.54), (7.3, 7.58), (7.37, 7.62), (7.41, 7.63), (COP_FAR, 7.693)])
# angel's wing in front of the block: hidden in the painting (brickwork continued by rule there)
from_report("stair", "wing", id="hid_wing", nofill=1, no_overlay=1, layers=("main", "stair"))

# ---- the people on the landing: outlines at the depths the stair report gives (widths in Zr assumed)
def moved(poly, z_old, z_new, foot=LANDING):
    """An outline given at depth z_old, taken to z_new: the painted heights above the eye's level scale with the distance; the feet stay on the landing."""
    k = (z_new + elev.Z0) / (z_old + elev.Z0)
    return [(z - z_old + z_new, h if abs(h - foot) < 1e-6 else elev.EYE_H + (h - elev.EYE_H) * k) for z, h in poly]


def z_from_eye(y_eye, eye=4.2):
    """Depth at which an eye painted at y_eye is `eye` above the landing."""
    return elev.D * (LANDING + eye - elev.EYE_H) / (elev.VY - y_eye) - elev.Z0


F1_Z, MAN_Z = z_from_eye(1344.5), z_from_eye(1381)     # 6.01, 6.49
# friar 2: the same rule gives 6.30, but the shoulder of the man in red (and friar 1) is painted over him, so he stands behind both; 6.7 is chosen
# between the man in red (6.49) and the end of the landing (7.10) (Prompt 24). His eyes are then 4.36 above the landing.
F2_Z = 6.70
# the child: shoes behind the landing's edge, body behind the box's inner edge (the box cuts the apron at x 163 px), head and hand in front of the box's near face
CHILD = [(5.16, 4.98), (5.2, 5.41), (5.13, 5.42), (5.17, 5.85), (5.06, 6.0), (4.98, 6.04), (4.98, 6.12), (5.08, 6.15), (5.1, 6.27), (5.02, 6.37), (4.93, 6.42), (4.89, 6.58), (4.95, 6.70),
         (5.09, 6.755), (5.23, 6.70), (5.29, 6.58), (5.25, 6.42), (5.3, 6.33), (5.5, 6.26), (5.55, 5.85), (5.66, 5.41), (5.48, 5.41), (5.46, 4.98)]
PEOPLE = [("child", "Child", [215, 160, 140, 110], CHILD, lambda z, h: BOX[0] - z, -3.05),
          ("friar1", "Friar 1", [190, 185, 170, 130], moved(ST["friar1"]["zh"], 6.06, F1_Z), lambda z, h: h - COP_TOP, -3.65),
          ("friar2", "Friar 2", [170, 165, 150, 130], [(F2_Z + (z - F2_Z) * 0.69, h) for z, h in moved(ST["friar2"]["zh"], 6.35, F2_Z)], lambda z, h: h - COP_TOP, -3.55),
          ("man_red", "Man in red", [215, 80, 60, 120], moved(ST["man_red"]["zh"], 6.50, MAN_Z), lambda z, h: h - COP_TOP, -3.13)]
NOTE = {"child": "Peeps round the box: the shoes meet the landing's edge from behind (Zr 5.13 or more) and the box cuts off the apron, but head and hand are painted over the box's near face, "
                 "so they are nearer than 5.13. Top of the bonnet H 6.75 (y 1764 px at Zr 5.09), 1.77 above the landing. The outline is schematic.",
        "friar1": f"Depth {F1_Z:.2f} from the assumption that his eyes are 4.2 above the landing. Heights as painted; he faces the street, so the outline is a front view with the painted breadth, schematic.",
        "friar2": f"Depth {F2_Z:.2f}, chosen: the man in red's shoulder is painted over him, so he stands behind the man in red (6.49) and before the landing's end (7.10). The eye-height rule gives 6.30, which the overlap excludes. Only his hooded face is painted, turned toward the viewer; the outline is schematic, a side view.",
        "man_red": f"Depth {MAN_Z:.2f} from the same assumption; there his left shoulder is at X -2.71, 0.13 out over the street face. Outline schematic."}
for pid, pname, tint, poly, seen_f, px_ in PEOPLE:
    part(pid + "_hidden", pname + ": hidden in the side view by the parapet", "person", "polygon", poly, px_, seen="none", conf="low", nofill=1, no_overlay=1,
         src=f"stair report {pid}", layers=("stair",))
    part(pid, pname + " on the landing (schematic outline at the measured height; depth from an assumed eye height)", "person", "polygon", clip(poly, seen_f), px_, seen="part", conf="low",
         fill=tint, width=2, dash=1, no_overlay=1, src=f"stair report {pid}", layers=("main", "stair"), note=NOTE[pid])

# ------------------------------------------------------------------ what the picture does not show (hatched)
STAIR_UP = [tuple(p) for p in ST["stair_outline"]["zh"]][::-1]      # (2.52, 2.75) ... (7.1, 4.98)
H1 = 25.6
EC, EB = edge(STONE_X + C1_OUT), edge(STONE_X + BAND1[2])      # 5.39 and 6.45: where the picture's left edge cuts the lower corona and the red band
not_seen = [
    dict(zh=[[FIRST - 0.9, -0.5], [ZB, -0.5]] + [list(p) for p in STAIR_UP[:-1]] + [[BOX[0], COP_TOP], [ZS, COP_TOP], [ZS, BAND1[0]], [EB, BAND1[0]], [EB, C1_CORONA], [EC, C1_CORONA],
         [EC, C1_TOP], [ZS, C1_TOP], [ZS, H1], [FIRST - 0.9, H1]], step=11, label="left of the picture's edge:\nnot painted", label_at=[0.9, 13.5]),
    dict(zh=[[ZS, top(ZS)], [FAR, top(FAR)], [FAR, H1], [ZS, H1]], step=11, label="above the top edge\nof the picture", label_at=[9.0, 24.2]),
    dict(zh=[[ZS, C1_TOP], [FAR, C1_TOP], [FAR, SEEN1], [UP[3], SEEN1], [UP[3], SEEN1S], [UP[0], SEEN1S], [UP[0], SEEN1], [ZS, SEEN1]], step=5),
    dict(zh=[[top_z(C2_TOP), C2_TOP], [FAR, C2_TOP], [FAR, SEEN2], [top_z(SEEN2), SEEN2]], step=6,
         label="hidden behind the main cornice", label_at=[9.9, 17.6]),
]

# ------------------------------------------------------------------ faces for the straightened painting, each in its own plane
surfaces = [
    dict(name="stone front", plane_X=STONE_X, poly=[[ZS - 2, -1], [FAR + 3, -1], [FAR + 3, 30], [ZS - 2, 30]]),
    dict(name="sunk field of the upper storey", plane_X=SUNK_X, poly=[[UP[0], SEEN1], [UP[3], SEEN1], [UP[3], FIELD_TOP], [UP[0], FIELD_TOP]]),
    dict(name="red band under the lower cornice", plane_X=STONE_X + BAND1[2], poly=[[5.0, BAND1[0]], [FAR, BAND1[0]], [FAR, BAND1[1]], [5.0, BAND1[1]]]),
    dict(name="lower cornice soffit", plane_X=STONE_X + 0.2, poly=[[5.0, BAND1[1]], [FAR, BAND1[1]], [FAR, C1_CORONA], [5.0, C1_CORONA]]),
    dict(name="lower cornice corona", plane_X=STONE_X + C1_OUT, poly=[[5.0, C1_CORONA], [FAR, C1_CORONA], [FAR, C1_TOP], [5.0, C1_TOP]]),
    dict(name="main cornice fillets", plane_X=STONE_X + 0.13, poly=[[5.0, C2_FILLET], [FAR, C2_FILLET], [FAR, C2_CYMA], [5.0, C2_CYMA]]),
    dict(name="main cornice ogee", plane_X=STONE_X + 0.35, poly=[[5.0, C2_CYMA], [FAR, C2_CYMA], [FAR, C2_CORONA], [5.0, C2_CORONA]]),
    dict(name="main cornice corona", plane_X=STONE_X + C2_OUT, poly=[[5.0, C2_CORONA], [FAR, C2_CORONA], [FAR, C2_TOP], [5.0, C2_TOP]]),
    dict(name="brick block and parapet box", plane_X=BRICK_X, poly=[list(p) for p in BLOCK[:3]] + [[BLOCK_FAR, BOX[3]], [BOX[0], BOX[3]]] + [list(p) for p in BLOCK[4:]]),
    dict(name="coping fillet", plane_X=-2.826, poly=[[BOX[0], 7.507], [BLOCK_FAR, 7.507], [BLOCK_FAR, 7.528], [BOX[0], 7.528]]),
    dict(name="coping curved member", plane_X=-2.79, poly=[[BOX[0], 7.528], [7.2, 7.528], [7.2, 7.627], [BOX[0], 7.627]]),
    dict(name="coping fascia", plane_X=-2.728, poly=[[BOX[0], 7.627], [COP_FAR, 7.627], [COP_FAR, COP_TOP], [BOX[0], COP_TOP]]),
]

# outline of the building in the side view: the straightened painting is kept inside it
silhouette = [[ZB, 0], [FAR, 0], [FAR, EAVES_F], [RIDGE_Z, RIDGE_H], [DV_NEAR, EAVES_N], [DV_NEAR, C2_TOP], [top_z(C2_TOP), C2_TOP], [ZS, top(ZS)], [ZS, C1_TOP], [EC, C1_TOP],
              [EC, C1_CORONA], [EB, C1_CORONA], [EB, BAND1[0]], [ZS, BAND1[0]], [ZS, COP_TOP], [BOX[0], COP_TOP]] + [list(p) for p in STAIR_UP[::-1][1:]] + [[ZB, 2.75]]


def streak(z, h, x_tip, half=0.09):
    """Where a pole fixed in the side face at (z, h) and running out to X x_tip falls when the painting is straightened on the wall plane:
    a band along its picture, as far as the far corner."""
    pts = []
    for X in np.linspace(STONE_X, x_tip, 200):
        zz, hh = on_plane(z, h, X, STONE_X)
        if zz > FAR + 0.05:
            break
        pts.append((zz, hh))
    a, b = pts[0], pts[-1]
    return [[round(a[0], 3), round(a[1] - half, 3)], [round(b[0], 3), round(b[1] - half, 3)], [round(b[0], 3), round(b[1] + half, 3)], [round(a[0], 3), round(a[1] + half, 3)]]


def grown(poly, d):
    """An outline moved outward by about d, away from its middle, so that the painted edge of the figure falls inside it."""
    c = np.mean(np.array(poly, float), axis=0)
    out = []
    for p in np.array(poly, float):
        v = p - c
        out.append(tuple(p + v / np.hypot(*v) * d))
    return [(max(z, ZS), min(h, BAND1[0])) for z, h in out]


NEAR_HIDES = behind(UP[0], STONE_X, SUNK_X)        # 7.20: the near pier hides the sunk field nearer than this
# places where the straightened painting shows something that is not the surface there
false_regions = [
    dict(poly=[list(p) for p in ST["wing"]["zh"]], why="the angel's wing is in front of the brick face", fill="brick"),
    dict(poly=[[BLOCK_FAR, 0], [HID, 0], [HID, 9.05], [14.75, 9.05], [14.75, 9.7], [ZS, 9.7], [ZS, COP_TOP], [BLOCK_FAR, COP_TOP]],
         why="the stair block, its coping and the people are in front of the stone front", fill="lower"),
] + [dict(poly=poly, why="a person is in front of the stone front", fill="lower")
     for eid in ("hidden_monk_1", "hidden_monk_2", "hidden_man_in_red", "hidden_child")
     for poly in (clip(grown(SN[eid]["zh"], 0.22), lambda z, h: h - COP_TOP), clip(clip(grown(SN[eid]["zh"], 0.22), lambda z, h: z - BLOCK_FAR), lambda z, h: COP_TOP - h)) if poly] + [
    dict(poly=[[ZS, 9.6], [ZS, 10.6], [9.7, 10.62], [10.0, BAND1[0]], [12.8, BAND1[0]], [13.85, 11.2], [13.85, 9.6]],
         why="hoods, hat and shoulders are in front of the stone front (their painted outlines, with a margin)", fill="lower"),
    dict(poly=[[UP[0], SEEN1], [NEAR_HIDES + 0.1, SEEN1], [NEAR_HIDES + 0.1, PIER_TOP], [UP[0], PIER_TOP]], why="the near pier hides the first part of the sunk field"),
    dict(poly=SN["hidden_wing"]["zh"], why="the angel's wing is in front of the foot of the stone front", fill="lower"),
    dict(poly=[[ZS - 1, C1_TOP], [FAR, C1_TOP], [FAR, SEEN1], [UP[3], SEEN1], [UP[3], SEEN1S], [UP[0], SEEN1S], [UP[0], SEEN1], [ZS - 1, SEEN1]],
         why="the soffit of the lower cornice, seen from below, falls here on the wall plane"),
    dict(poly=[[5.0, C2_TOP], [FAR, C2_TOP], [FAR, SEEN2], [5.0, SEEN2]], why="the soffit and corona of the main cornice, seen from below, fall here on the wall plane"),
    dict(poly=[[DV_NEAR - 0.1, top(DV_NEAR - 0.1) - 0.2], [FAR + 0.2, top(FAR + 0.2) - 0.2], [FAR + 0.2, top(FAR + 0.2) + 0.1], [DV_NEAR - 0.1, top(DV_NEAR - 0.1) + 0.1]],
         why="the brown tiles of the near slope, drawn as a part"),
    dict(poly=[[6.5, PANEL[1]], [PANEL[2], PANEL[1]], [PANEL[2], PANEL[3]], [6.5, PANEL[3]]], why="the lit far reveal of the marble panel, edge-on in a square view"),
] + [dict(poly=streak(z, h, xt), why=f"displaced picture of pole {i + 1}") for i, (z, h, xt) in enumerate(POLES)]

# masonry continued by rule where the painting does not show the wall
masonry = {
    "brick": {"joints_H": SE["stair"]["bed_joints"]["values"], "top": LANDING,
              "perpends": [round(ZB + 0.21 + 0.42 * k, 3) for k in range(12)],
              "note": "Bed joints as measured (47 courses). Upright joints schematic: bricks 0.42 long (0.38-0.48) in half bond."},
    "lower": {"joints_H": [0.0, 0.44] + SE["stone"]["bed_joints_lower"]["values"], "top": BAND1[0],
              "perpends": [6.95, 7.95, 9.0, 10.1, 11.25, 12.45, 13.75, 15.1],
              "note": "Bed joints as measured (28 courses beside the block); the wing hides the wall below 0.875, two courses put there by rule. Upright joints schematic, fitted to the joints read in the top three courses "
                      "(7.05-9.44 and 12.77-14.63); the alternate courses half a block on."},
}

# ------------------------------------------------------------------ dimensions drawn on the sheets
dimensions = {
    "main": [
        dict(t="hchain", z=[ZB, UNDER[0], UNDER[2], BLOCK_FAR], at_h=0, off=30, above=False),
        dict(t="hchain", z=[FIRST, ZB, BLOCK_FAR, FAR], at_h=0, off=64, above=False),
        dict(t="hchain", z=[UP[0], UP[1], UP[2], UP[3], FAR], at_h=12.25),
        dict(t="hchain", z=[DV_NEAR, DV_FAR], at_h=SEEN2, off=36, above=False),
        dict(t="vchain", h=[0, BAND1[0], C1_TOP, FRIEZE[0], C2_TOP, EAVES_F], at_z=FAR, off=26),
        dict(t="v", h=[0, RIDGE_H], at_z=FAR, off=136, text=f"{f2(RIDGE_H)} to the apex\nof the gable"),
        dict(t="vchain", h=[0, LANDING, COP_TOP], at_z=ZB, off=-40, left=True),
    ],
    "stair": [
        dict(t="hchain", z=RISERS[::-1], at_h=7.25),
        dict(t="hchain", z=[BOX[0], BLOCK_FAR], at_h=4.35),
        dict(t="vchain", h=TREADS[::-1], at_z=ZB, off=-62, left=True),
        dict(t="vchain", h=[LANDING, BOX[3], COP_TOP], at_z=BLOCK_FAR, off=34),
        dict(t="hchain", z=[UNDER[0], UNDER[2]], at_h=0, off=22, above=False),
        dict(t="hchain", z=[ZB, UNDER[0]], at_h=0, off=22, above=False),
        dict(t="vchain", h=[0, UNDER[3], CROWN], at_z=UNDER[0] + 0.18),
        dict(t="hchain", z=[WIN[0], WIN[2]], at_h=WIN[1], off=16, above=False),
        dict(t="vchain", h=[0, WIN[1], WIN[3]], at_z=7.02, left=True),
    ],
    "window": [
        dict(t="hchain", z=[WIN[0], WIN_O[0], WIN_O[2], WIN[2]], at_h=WIN[1], off=22, above=False),
        dict(t="vchain", h=[WIN[1], WIN_O[1], WIN_O[3], WIN[3]], at_z=WIN[2], off=30),
        dict(t="vchain", h=[WIN_O[1], 3.13, 3.27, 3.40, WIN_O[3]], at_z=WIN_O[0], off=-30, left=True),
    ],
    "parapet": [
        dict(t="hchain", z=[BOX[0], PANEL[0], PANEL[2], BOX[2]], at_h=LANDING, off=24, above=False),
        dict(t="hchain", z=[BOX[0], BOX[2], COP_FAR], at_h=COP_TOP, off=-40),
        dict(t="vchain", h=[LANDING, BOX_BASE, BOX_CAP, BOX[3], COP_TOP], at_z=COP_FAR, off=78),
    ],
    "upper": [
        dict(t="hchain", z=[ZS, UP[0], OPEN1[0], OPEN1[1], UP[1], UP[2], OPEN2[0], OPEN2[1], UP[3], FAR], at_h=12.3, off=0),
        dict(t="vchain", h=[BAND1[0], BAND1[1], C1_TOP, PIER_TOP, FRIEZE[1], C2_TOP], at_z=FAR, off=30),
        dict(t="v", h=[SEEN1S, OPEN2[2]], at_z=OPEN2[1], off=0, text=f"{f2(OPEN2[2] - SEEN1S)} seen"),
        dict(t="v", h=[OPEN2[2], FIELD_TOP], at_z=OPEN2[1], off=0),
    ],
    "dovecote": [
        dict(t="hchain", z=[DV_NEAR, DV_FAR], at_h=SEEN2, off=56, above=False),
        dict(t="hchain", z=[13.13, 14.26], at_h=19.34, off=20, above=False),
        dict(t="vchain", h=[C2_TOP, SEEN2, 19.34, 20.66, 21.09, 21.46, EAVES_F, RIDGE_H], at_z=DV_FAR, off=124),
        dict(t="v", h=[22.5, 23.14], at_z=13.6, off=-8, left=True),
    ],
}

labels = {
    "main": [
        dict(at=[4.9, 0.6], text="opening under the stair (arched head by rule)", leader=[200, 16], anchor="lm"),
        dict(at=[6.0, 3.2], text="small window,\nthree iron spikes", leader=[84, 40], anchor="lm"),
        dict(at=[5.7, 2.2], text="angel's wing in front\n(hidden; brick by rule)", leader=[130, 40], anchor="lm", colour=[120, 120, 120]),
        dict(at=[0.7, 1.0], text="stair continued by rule:\n13 risers, first at Zr -0.59", leader=[-10, 70], anchor="ma"),
        dict(at=[6.1, 6.2], text="parapet box\nwith marble panel", leader=[120, -10], anchor="lm"),
        dict(at=[10.2, 5.0], text="stone front, X -4.2 (a choice):\nhidden in the painting by the stair\nblock; courses continued by rule", anchor="mm", colour=[110, 110, 110]),
        dict(at=[14.4, 6.0], text="stone front,\nashlar seen", anchor="mm"),
        dict(at=[12.0, 11.7], text="lower cornice, 0.40 out", leader=[-20, 34], anchor="ma"),
        dict(at=[8.1, 15.56], text="bay 1", anchor="mm", bare=1),
        dict(at=[12.26, 15.56], text="bay 2", anchor="mm", bare=1),
        dict(at=[9.0, C2_TOP], text="main cornice, 0.59 out", leader=[40, 40], anchor="lm"),
        dict(at=[12.4, 20.0], text="dovecote storey,\nflush with the stone front", leader=[-110, 30], anchor="rm"),
        dict(at=[12.61, 20.38], text="three poles, end-on, with doves:\n2.08, 2.85, 2.83 long", leader=[-120, -36], anchor="rm"),
        dict(at=[6.5, 9.4], text="man in red: fits on the\nlanding only by leaning\nover the parapet", leader=[150, -26], anchor="lm", colour=[160, 50, 40]),
        dict(at=[5.0, 6.6], text="child", leader=[-60, -10], anchor="rm", colour=[150, 70, 60]),
        dict(at=[5.65, 9.2], text="friars", leader=[-80, -20], anchor="rm", colour=[150, 70, 60]),
    ],
    "stair": [
        dict(at=[4.5, 0.9], text="opening\nunder the stair", anchor="mm", colour=[255, 255, 255], bare=1),
        dict(at=[4.9, 2.13], text="head by rule", leader=[60, 12], anchor="lm"),
        dict(at=[3.3, 2.17], text="pale joint:\narch ring?", leader=[45, -45], anchor="lm"),
        dict(at=[5.92, 1.62], text="angel's wing in front:\nbrick by rule", anchor="mm", colour=[90, 90, 90]),
        dict(at=[6.0, 6.25], text="marble\npanel", anchor="mm", bare=1),
        dict(at=[5.0, 6.6], text="child", leader=[-50, -30], anchor="rm", colour=[150, 70, 60]),
        dict(at=[6.01, 9.0], text="friar 1", leader=[-70, -10], anchor="rm", colour=[150, 70, 60]),
        dict(at=[6.62, 9.58], text="friar 2", leader=[-80, -12], anchor="rm", colour=[150, 70, 60]),
        dict(at=[6.8, 8.9], text="man in red", leader=[50, -50], anchor="lm", colour=[150, 70, 60]),
    ],
    "window": [
        dict(at=[5.9, 3.40], text="three iron spikes from the near jamb, 0.27 long", leader=[0, -72], anchor="md"),
        dict(at=[6.03, 3.05], text="opening", anchor="mm", bare=1, colour=[255, 255, 255]),
    ],
    "parapet": [
        dict(at=[6.135, 6.25], text="sunk marble\npanel, no frame", anchor="mm", bare=1),
        dict(at=[7.38, 7.63], text="top member runs\non to 7.43", leader=[14, 60], anchor="ma"),
    ],
    "upper": [
        dict(at=[8.27, 14.1], text="opening", anchor="mm", bare=1, colour=[255, 255, 255]),
        dict(at=[12.26, 14.1], text="opening", anchor="mm", bare=1, colour=[255, 255, 255]),
        dict(at=[10.11, 15.3], text="middle\npier", anchor="mm"),
        dict(at=[14.6, 12.95], text="far pier", anchor="mm"),
        dict(at=[UP[3], 13.3], text="side face of the\nfar pier: field\nsunk 0.10", leader=[14, -60], anchor="ld"),
        dict(at=[OPEN1[1], 13.6], text="far reveal,\nedge-on", leader=[40, 0], anchor="lm"),
        dict(at=[7.5, 11.5], text="red band, 0.045 out", leader=[30, 40], anchor="la"),
        dict(at=[11.0, C1_CORONA], text="lower cornice, 0.40 out", leader=[0, 40], anchor="ma"),
        dict(at=[11.0, C2_TOP], text="main cornice, 0.59 out", leader=[0, -22], anchor="md"),
        dict(at=[11.0, 16.2], text="red frieze", anchor="mm", bare=1),
    ],
    "dovecote": [
        dict(at=[12.25, 21.4], text="5 pigeon\nholes", leader=[-56, -44], anchor="rm"),
        dict(at=[13.9, 22.7], text="upper\nhole", leader=[136, 0], anchor="lm"),
        dict(at=[12.5, 22.62], text="tiled near slope\n(top cut by the\npicture's edge)", leader=[-34, -34], anchor="rm"),
        dict(at=[14.26, 19.8], text="framed\nopening", leader=[20, 44], anchor="lm"),
        dict(at=[12.61, 20.38], text="pole 2,\n2.85 out", leader=[-76, 30], anchor="rm"),
        dict(at=[12.4, 20.75], text="doves (outline\nschematic)", leader=[-60, -6], anchor="rm", colour=[110, 110, 110]),
        dict(at=[14.86, 20.31], text="pole 3, 2.83 out", leader=[60, -12], anchor="lm"),
        dict(at=[13.98, 23.62], text="pole 1,\n2.08 out", leader=[-130, -52], anchor="rm"),
        dict(at=[14.8, 23.1], text="verge board,\n0.26-0.37 out", leader=[40, -30], anchor="ld"),
    ],
}
details = [
    dict(layer="stair", title="A. Stair block: stair, landing, parapet, people", z=[1.3, 8.4], h=[-0.6, 9.9], s=92, tick=0.5, tick_label=1.0,
         sub="8 slab ends seen (G and H at the picture's edge); rise 0.37, going 0.48; people: heights measured,\ndepths assumed, outlines schematic; the friars and the man in red stand behind the parapet"),
    dict(layer="window", title="B. Small window", z=[5.2, 6.85], h=[2.72, 3.88], s=300, tick=0.1, tick_label=0.5, sub="flush stone frame 1.16 x 0.70; opening 0.60 x 0.49"),
    dict(layer="parapet", title="C. Parapet box and coping", z=[4.95, 8.25], h=[4.6, 8.1], s=170, tick=0.5, tick_label=0.5, sub="box 1.97 x 2.53, 0.23 thick; coping 0.19 high, 0.11 out"),
    dict(layer="upper", title="D. Upper storey between the cornices", z=[5.2, 16.4], h=[10.55, 17.5], s=74, tick=0.5, tick_label=1.0,
         sub="near and far piers in the wall plane; bays and middle pier sunk 0.10; openings at least 0.29 deep"),
    dict(layer="dovecote", title="E. Dovecote storey", z=[9.3, 18.0], h=[16.6, 25.3], s=72, tick=0.5, tick_label=1.0, sub="both slopes of the gable are painted, the apex is just inside the picture; poles seen end-on"),
]
P_BLOCK = BRICK_X - STONE_X        # 1.36: the brick face stands this far in front of the stone front
across = ([[P_BLOCK, 0], [P_BLOCK, 7.507]] + [[P_BLOCK + p, h] for p, h in COP[1:-1]] + [[P_BLOCK - BOX_T, COP_TOP], [P_BLOCK - BOX_T, LANDING], [0, LANDING]]
          + [[p, h] for p, h in SEC1 if h > 11.0] + [[0, C1_TOP], [0, FRIEZE[0]]] + [[p, h] for p, h in SEC2 if h > 16.0] + [[0, C2_TOP], [0, EAVES_F], [0.26, EAVES_F],
          [0.37, RIDGE_H]])
sections = [
    dict(title="F. Coping", sub="from its near end, seen square-on;\nblue: how far out from the box face", h=[7.44, 7.76], s=520, profile=COP, back=BOX_T, zero="box face",
         marks=[[7.52, 0.014], [7.62, 0.069], [7.66, COP_P]]),
    dict(title="G. Lower cornice", sub="from its cut end at the far corner;\nblue: how far out from the wall", h=[11.36, 11.86], s=400, profile=SEC1,
         marks=[[11.5, BAND1[2]], [11.645, 0.335], [11.7, C1_OUT]]),
    dict(title="H. Main cornice", sub="from its cut end at the far corner;\nblue: how far out from the wall", h=[15.85, 16.97], s=250, profile=SEC2,
         marks=[[16.57, 0.21], [16.675, 0.50], [16.8, C2_OUT]]),
    dict(title="I. Across", sub="street at the right;\nblue: out from\nthe stone front.\nTops not seen:\ndrawn square.\nHatched: landing\nand block not seen\nthat far in", h=[-0.6, 25.0], s=33, tick=1.0, zero="wall", profile=across,
         unknown=[[[0, 0], [P_BLOCK - 0.87, 0], [P_BLOCK - 0.87, LANDING], [0, LANDING]]],
         marks=[[3.0, P_BLOCK], [C1_TOP, C1_OUT], [C2_TOP, C2_OUT]]),
]
plane_views = [
    dict(title="Coping fascia: plane 0.11 in front of the box face", X=-2.728, z=[4.9, 7.9], h=[7.3, 7.95], s=150, grid=0.5),
    dict(title="Corona of the lower cornice: plane 0.40 in front of the wall", X=STONE_X + C1_OUT, z=[5.2, 16.0], h=[11.2, 12.0], s=62, grid=1.0),
    dict(title="Sunk field of the upper storey: plane 0.10 behind the wall", X=SUNK_X, z=[6.6, 16.0], h=[12.4, 16.2], s=62, grid=1.0),
    dict(title="Corona of the main cornice: plane 0.59 in front of the wall", X=STONE_X + C2_OUT, z=[6.3, 16.0], h=[16.2, 17.2], s=62, grid=1.0),
    dict(title="Stair block and parapet: the brick face, enlarged", X=BRICK_X, z=[2.4, 7.6], h=[0.0, 7.8], s=118, grid=1.0),
    dict(title="Dovecote storey: the side face, enlarged", X=STONE_X, z=[11.4, 16.0], h=[18.8, 24.6], s=135, grid=1.0),
]
plane_rows = [[1, 3, 2, 0], [4, 5]]      # columns of the painting sheet beside the main view
painting_masks = [dict(poly=[[BLOCK_FAR, 0], [BLOCK_FAR, 5.14]] + [list(p) for p in HID_BLOCK[2:]], label="here the painting shows the stair block,\nwhich stands in front of this wall:\nmasked", label_at=[10.6, 4.2])]
overlay_crops = [dict(crop=[31, 17, 440, 1560], scale=1.5, title="upper part"), dict(crop=[31, 1480, 400, 3440], scale=1.18, title="lower part"),
                 dict(crop=[180, 17, 440, 640], scale=3.7, title="dovecote, enlarged")]
overlay_rows = [[0, 1, 2], [3, 4]]
overlay_crops += [dict(crop=[31, 1250, 400, 2170], scale=2.5, title="parapet and people, enlarged"), dict(crop=[31, 2080, 360, 3000], scale=2.5, title="stair and window, enlarged")]
front_crop = dict(crop=[240, 860, 470, 1060], scale=2.2, title="J. Cut end of the main cornice",
                  sub="As painted: the end of the main cornice at the far corner,\nseen square-on against the brick tower beyond.",
                  sheet_title="J. Cut end of the main cornice at the far corner, as painted",
                  sheet_sub="seen square-on: the section H is read from it\n(about 106 px to a tile there); the red frieze below")

# ------------------------------------------------------------------ dimensions and proportions for the tables
M = []


def meas(key, what, value, sure="", group="", **kw):
    M.append(dict(key=key, what=what, value=round(float(value), 3), sure=sure, group=group, **kw))


meas("ahead", "Brick face in front of the stone front", P_BLOCK, f"{X_NEAR + BRICK_X:.2f}-{X_DEEP + BRICK_X:.2f} (plane)", "planes")
meas("block_seen", "Brick block: length seen (picture's edge to its far end)", BLOCK_FAR - ZB, "+-0.04", "stair block")
meas("block_far", "Brick block: depth of its far end", BLOCK_FAR, "7.08-7.17", "stair block")
meas("landing_h", "Landing: height above the pavement", LANDING, "+-0.02", "stair block")
meas("landing_l", "Landing: length (top riser to the block's end)", BLOCK_FAR - BOX[0], "+-0.04", "stair block")
meas("rise", "Stair: rise of one step (A to G)", RISE, "0.35-0.40 (G-H 0.44)", "stair block")
meas("going", "Stair: going of one step", GOING, "0.44-0.50", "stair block")
meas("risers", "Stair: risers from the pavement to the landing (6 seen)", N_RISERS, "13 or 14", "stair block", nd=0)
meas("first", "Stair: depth of the first riser (outside the picture)", FIRST, "-0.4 ... -0.9", "stair block")
meas("slab", "Stair: end of a step slab, length (A to F)", float(np.mean(np.array(BACKS[:6]) - np.array(RISERS))), "0.53 (A) to 0.70 (F)", "stair block")
meas("course_b", "Brickwork: mean course (47 courses to the landing)", LANDING / 47, "0.089-0.127", "stair block")
meas("brick_l", "Brickwork: length of a brick", 0.42, "0.38-0.48", "stair block")
meas("box_h", "Parapet box: height above the landing", BOX[3] - LANDING, "+-0.02", "stair block")
meas("parapet_h", "Parapet: height above the landing, with the coping", COP_TOP - LANDING, "+-0.02", "stair block")
meas("parapet_top", "Parapet: top of the coping above the pavement", COP_TOP, "+-0.01", "stair block")
meas("parapet_l", "Parapet box: length", BOX[2] - BOX[0], "+-0.04", "stair block")
meas("parapet_t", "Parapet box: thickness", BOX_T, "+-0.02", "stair block")
meas("coping_h", "Coping: height", COP_TOP - BOX[3], "+-0.01", "stair block")
meas("coping_p", "Coping: stands out from the box face", COP_P, "+-0.01", "stair block")
meas("panel_w", "Marble panel: width of its opening in the box face", PANEL[2] - PANEL[0], "+-0.02", "stair block")
meas("panel_h", "Marble panel: height", PANEL[3] - PANEL[1], "+-0.02", "stair block")
meas("win_w", "Small window: frame, width", WIN[2] - WIN[0], "+-0.02", "stair block")
meas("win_h", "Small window: frame, height", WIN[3] - WIN[1], "+-0.01", "stair block")
meas("win_ow", "Small window: opening, width", WIN_O[2] - WIN_O[0], "+-0.02", "stair block")
meas("win_oh", "Small window: opening, height", WIN_O[3] - WIN_O[1], "+-0.02", "stair block")
meas("win_sill", "Small window: foot of the frame above the pavement", WIN[1], "+-0.01", "stair block")
meas("under_w", "Opening under the stair: span", UNDER[2] - UNDER[0], "1.62-1.67", "stair block")
meas("under_s", "Opening under the stair: springing of the head", UNDER[3], "+-0.03", "stair block")
meas("under_c", "Opening under the stair: crown (segmental, by rule)", CROWN, "1.90 (flat) to 2.73 (round)", "stair block")
meas("far", "Stone front: depth of the far corner", FAR, zr_range(FAR) + " (plane)", "stone front")
meas("stone_seen", "Stone front: length seen (picture's edge to the far corner)", FAR - ZS, "+-0.05 (plane)", "stone front")
meas("lower_h", "Lower storey: pavement to the top of the lower cornice", C1_TOP, "+-0.03", "stone front")
meas("band1", "Red band under the lower cornice: height", BAND1[1] - BAND1[0], "+-0.02", "stone front")
meas("c1_h", "Lower cornice: height (band to corona top)", C1_TOP - BAND1[0], "+-0.03", "stone front")
meas("c1_out", "Lower cornice: stands out", C1_OUT, "0.38-0.42", "stone front")
meas("upper_h", "Upper storey: lower cornice top to main cornice top", C2_TOP - C1_TOP, "+-0.04", "stone front")
meas("bay1", "Upper storey: bay 1, width (sunk plane)", BAY1[1] - BAY1[0], "+-0.1", "stone front")
meas("pier1", "Upper storey: middle pier, width", PIER1[1] - PIER1[0], "+-0.05", "stone front")
meas("bay2", "Upper storey: bay 2, width (sunk plane)", BAY2[1] - BAY2[0], "+-0.1", "stone front")
meas("pier2", "Upper storey: far pier, width", FAR - UP[3], "+-0.05", "stone front")
meas("sunk", "Upper storey: field sunk behind the piers", SUNK, "0.094-0.112", "stone front")
meas("open1", "Bay 1: opening, width", OPEN1[1] - OPEN1[0], "+-0.04", "stone front")
meas("open2", "Bay 2: opening, width", OPEN2[1] - OPEN2[0], "+-0.04", "stone front")
meas("open_head", "Bay openings: head above the pavement", (OPEN1[2] + OPEN2[2]) / 2, "15.20-15.23", "stone front")
meas("frieze", "Red frieze under the main cornice: height", FRIEZE[1] - FRIEZE[0], "+-0.03", "stone front")
meas("c2_h", "Main cornice: height (frieze top to corona top)", C2_TOP - FRIEZE[1], "+-0.03", "stone front")
meas("c2_out", "Main cornice: stands out", C2_OUT, "0.56-0.60", "stone front")
meas("c2_top", "Main cornice: top front edge above the pavement", C2_TOP, "+-0.02", "stone front")
meas("dv_l", "Dovecote storey: length", DV_FAR - DV_NEAR, "+-0.05 (plane)", "dovecote")
meas("dv_near", "Dovecote storey: depth of its near end", DV_NEAR, zr_range(DV_NEAR) + " (plane)", "dovecote")
meas("dv_h", "Dovecote storey: main cornice top to the far eaves", EAVES_F - C2_TOP, "+-0.05", "dovecote")
meas("eaves", "Dovecote storey: far eaves above the pavement (near 21.84)", EAVES_F, "+-0.03", "dovecote")
meas("ridge", "Dovecote storey: apex of the gable above the pavement", RIDGE_H, "24.15-24.30", "dovecote")
meas("ridge_z", "Dovecote storey: near corner to the apex", RIDGE_Z - DV_NEAR, "2.26-2.41", "dovecote")
meas("dv_frame_w", "Dovecote: framed opening, frame width", 14.26 - 13.13, "+-0.03", "dovecote")
meas("dv_frame_h", "Dovecote: framed opening, frame height", 20.66 - 19.34, "+-0.03", "dovecote")
meas("dv_hole_row", "Dovecote: row of five holes, height of a hole", 21.46 - 21.09, "+-0.02", "dovecote")
meas("pole2", "Pole 2 (middle), length out from the wall", POLES[1][2] - STONE_X, "+-0.1", "dovecote")
meas("pole1", "Pole 1 (upper), length out from the wall", POLES[0][2] - STONE_X, "+-0.1", "dovecote")
meas("pole_h", "Poles 2 and 3: height above the pavement", (POLES[1][1] + POLES[2][1]) / 2, "20.31-20.38", "dovecote")
meas("people_child", "Child: top of the bonnet above the landing", 6.755 - LANDING, "+-0.04", "people")
meas("people_friar", "Friar 1: top of the head above the landing (depth assumed)", max(h for z, h in PEOPLE[1][3]) - LANDING, "depends on the depth", "people")
for m_ in M:         # every length and height on the stone front and the dovecote scales with the choice of their plane
    if m_["group"] in ("stone front", "dovecote") and "(plane)" not in m_["sure"]:
        m_["sure"] += " (plane)"
proportions = [
    dict(what="Stair: going : rise", a="going", b="rise", near=""),
    dict(what="Lower storey : upper storey (cornice tops)", a="lower_h", b="upper_h", near="7 : 3"),
    dict(what="Parapet with coping : landing height", a="parapet_h", b="landing_h", near="6 : 11"),
    dict(what="Landing length : parapet height", a="landing_l", b="parapet_h", near=""),
    dict(what="Marble panel, height : width", a="panel_h", b="panel_w", near="2 : 1"),
    dict(what="Small window frame, width : height", a="win_w", b="win_h", near="5 : 3"),
    dict(what="Small window opening, width : height", a="win_ow", b="win_oh", near=""),
    dict(what="Opening under the stair, span : springing", a="under_w", b="under_s", near=""),
    dict(what="Bay 2 : bay 1, width", a="bay2", b="bay1", near=""),
    dict(what="Bay 2 opening : bay 1 opening, width", a="open2", b="open1", near="5 : 4"),
    dict(what="Main cornice out : lower cornice out", a="c2_out", b="c1_out", near="3 : 2"),
    dict(what="Main cornice, height : projection", a="c2_h", b="c2_out", near=""),
    dict(what="Dovecote storey, length : height to the eaves", a="dv_l", b="dv_h", near="3 : 4"),
    dict(what="Gable: near corner to apex : length (0.50 if symmetric)", a="ridge_z", b="dv_l", near=""),
    dict(what="Stone front seen : height to the main cornice top", a="stone_seen", b="c2_top", near=""),
]
_val = {d["key"]: d["value"] for d in M}
for p_ in proportions:          # each stated "close to" must hold within 2 per cent, or it is dropped
    if p_["near"]:
        a_, b_ = (float(t) for t in p_["near"].split(":"))
        if abs(_val[p_["a"]] / _val[p_["b"]] / (a_ / b_) - 1) > 0.02:
            print("  dropped 'close to'", p_["near"], "for", p_["what"], round(_val[p_["a"]] / _val[p_["b"]], 3))
            p_["near"] = ""
decide("Hidden parts continued by rule", "leave blank; continue the masonry", "continued by rule in light grey: the brick courses under the angel's wing (measured bed joints, "
       "bricks 0.42 in half bond), the stone courses where the stair block, the coping, the people and the wing hide the stone front in the painting (measured bed joints, "
       "upright joints fitted to the top three courses); the stair below the picture's edge; the head of the opening under the stair; the cornices beyond the picture's edge",
       "So the side view shows a whole wall; the lighter line and the dashes mark what is not painted.")
decide("Where the people stand", "their feet are hidden by the landing's edge (the eye is 0.8 below the landing)", f"child: feet at 5.16 or more, head and hand in front of 5.13; "
       f"friar 1 {F1_Z:.2f}, man in red {MAN_Z:.2f}, from the assumption that adult eyes are 4.2 above the landing; friar 2 {F2_Z:.2f}, behind both because both are painted over him; schematic outlines at the measured heights, dashed",
       "Head sizes would give 6.06 for friar 1 and 7.9 for the man in red instead (stair report). The parapet hides them below 7.69 in the side view.")
decide("The man in red", "on the landing at 6.5 (eye height), 7.9 (head size), 8.2 or more (if his whole body stays inside the parapet)", "6.49, with the remark that he fits "
       "on the landing only by leaning over the parapet", "At 6.49 his left shoulder is at X -2.71, 0.13 beyond the parapet's street face; at 8.2 he would stand past the "
       "landing's end (7.10).")
decide("Tops of the cornices, the coping, the foot of the dovecote", "not seen from the low eye", "drawn square in the sections; the hidden bands hatched",
       "The eye (H 4.19) is below every one of them.")

out = dict(
    about="Side view (street elevation) of the left building: the measured parts. Zr (depth) across, H (height above the pavement) up, in tiles. "
          "plane_X is the plane the part lies in (brick face -2.84, stone front -4.2, sunk field -4.30; a larger X is further out into the street). "
          "seen: all, part or none (not shown by the picture). source names the survey report and the element it comes from.",
    title="Side view of the left building: the street side, in units of one pavement tile",
    subtitle="From the painting alone, drawn as a person standing in the street sees it: the near end (toward the viewer of the painting) is at the left, depth Zr runs to the right. "
             "Depth and height as in the floor plan. Camera of Task I; this building's verticals are upright, so no lean is taken out.",
    subtitle2="Black: measured outlines. Grey line work: joints and ornament traced from the painting after straightening, each face in its own plane. Light grey joints: "
              "continued by rule where the painting hides the wall. Hatched or dashed: not shown by the picture, or schematic. (plane): scales with the chosen plane of the stone front.",
    main_title="Street side of the left building, seen square-on from the street: the near end is at the left, depth Zr runs to the right, height H up; blue: lengths in tiles",
    camera=dict(V=[elev.VX, elev.VY], focal_px=elev.D, eye_height=elev.EYE_H, eye_to_row0=elev.Z0, lean=0.0, wall_X=STONE_X, out=OUT), mirror=False, traced=True,
    planes=dict(brick_face=BRICK_X, stone_front=STONE_X, sunk_field=SUNK_X, dovecote=STONE_X, left_edge_on_brick=round(ZB, 2), left_edge_on_stone=round(ZS, 2),
                stone_hidden_behind_block_to=round(HID, 2), wall_seen_again_above_lower_cornice=SEEN1, wall_seen_again_above_main_cornice=SEEN2),
    far_corner=FAR, surfaces=surfaces, silhouette=[[round(float(a), 3), round(float(b), 3)] for a, b in silhouette], masonry=masonry, elements=E,
    not_seen=not_seen, false_regions=false_regions, dimensions=dimensions, labels=labels, details=details, sections=sections,
    main=dict(z=[-1.4, 17.6], h=[-1.5, H1], s=60, margin=[60, 16, 240, 44]),
    painting_main=dict(z=[1.8, 17.0], h=[-0.6, 25.0], s=56, title="The painting redrawn as a side view of the left building, seen from the street (near end at the left)",
                       sub="Each face is straightened in its own plane: brick block X -2.84, stone front and dovecote X -4.2, sunk field -4.30, cornice members and coping each in theirs.\n"
                           "Yellow: grid of one tile. Red: measured outlines that lie in those planes. Grey: outside the painted surface. People, poles and the verge stand\n"
                           "off these planes and come out displaced; the projecting parts are shown at the right, each in its own plane."),
    sheet_rows=[["stair", "parapet", "sec:3"], ["window", "sec:0", "sec:1"], ["upper", "sec:2"], ["dovecote", "front"]], sheet_left=[["dims", "props"]],
    plane_views=plane_views, plane_rows=plane_rows, painting_masks=painting_masks, overlay_rows=overlay_rows, overlay_people=[
        dict(name=n_, Zr=round(z_, 3), X=x_, H=h_) for n_, z_, x_, h_ in (
            ("child", 5.13, [-3.42, -2.90], [LANDING, 6.77]), ("friar 1", F1_Z, [-4.02, -3.31], [LANDING, max(h for z, h in PEOPLE[1][3])]),
            ("friar 2", F2_Z, [(102 - elev.VX) * (F2_Z + elev.Z0) / elev.D, (148 - elev.VX) * (F2_Z + elev.Z0) / elev.D], [LANDING, max(h for z, h in PEOPLE[2][3])]),
            ("man in red", MAN_Z, [-3.55, -2.71], [LANDING, max(h for z, h in PEOPLE[3][3])]))], overlay_crops=overlay_crops, front_crop=front_crop, measures=M, proportions=proportions, decisions=DECISIONS,
    overlay_legend="red: walls, frames, piers · yellow: openings · green: cornice members, bands, steps · cyan: spikes, pole roots · magenta: panel, crack · brown: roof · orange boxes: people, from the height and depth given to them",
)
(HERE / "elevation.json").write_text(json.dumps(out, indent=1), encoding="utf-8", newline="\n")
print(len(E), "parts;", len(M), "measures;", len(proportions), "proportions;", len(DECISIONS), "decisions")
print(f"left edge on brick {ZB:.2f}, on stone {ZS:.2f}; stone hidden to {HID:.2f}; top edge of the picture over the apex {top(RIDGE_Z):.2f}; apex ({RIDGE_Z:.2f}, {RIDGE_H:.2f}); "
      f"rise {RISE:.3f} going {GOING:.3f}; seen again {over(C1_TOP, C1_OUT):.2f} {over(C2_TOP, C2_OUT):.2f}")
