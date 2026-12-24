"""Task VII: are the sizes in the model those of the findings? Compares the finished model with the data files of the earlier tasks.
    blender -b analysis/model3d/crivelli_model.blend -P analysis/model3d/check_sizes.py        writes size_check.json"""
import json
from pathlib import Path

import bpy

HERE = Path(bpy.data.filepath).parent
A = HERE.parent
load = lambda p: json.loads((A / p).read_text(encoding="utf-8"))      # noqa: E731
house = {m["key"]: m["value"] for m in load("sideview/elevation.json")["measures"]}
left = {m["key"]: m["value"] for m in load("leftbuilding/elevation.json")["measures"]}
heights = load("heights/heights.json")
plan = {k: {p["label"]: p for p in v["points"]} for k, v in load("floorplan/plan_data.json")["points"].items()}
B = {}
for o in bpy.data.objects:
    if o.type == "MESH":
        v = [q.co for q in o.data.vertices]
        B[o.name] = [(min(q[i] for q in v), max(q[i] for q in v)) for i in range(3)]
X, Y, Z = 0, 1, 2
span = lambda n, a: B[n][a][1] - B[n][a][0]      # noqa: E731
rows = []


def cmp(what, model, found, source):
    rows.append(dict(what=what, model=round(float(model), 3), finding=round(float(found), 3), difference=round(float(model - found), 3), source=source))


S3, S5, S2, S6 = "Task III", "Task V", "Task II", "Task VI"
cmp("Street wall of the house: far end", B["house_street_wall"][Y][1], 11.20, S3)
cmp("Street wall of the house: height", span("house_street_wall", Z), 5.696, S3)
cmp("Entablature: top", B["entablature"][Z][1], 7.15, S3)
cmp("Entablature: how far out", 2.0 - B["entablature"][X][0], 0.682, S3)
cmp("Window frame: width", span("window_frame", Y), 1.84, S3)
cmp("Window frame: height", span("window_frame", Z), 3.249, S3)
cmp("Roof cornice: top", B["roof_cornice"][Z][1], 16.78, S3)
cmp("Roof cornice: how far out", 2.0 - B["roof_cornice"][X][0], 0.946, S3)
cmp("Street: width between the brick face and the house", B["house_street_wall"][X][0] - B["stair_block"][X][1], 4.84, S2)
for k, n, a, f in (("landing_h", "landing", Z, lambda b: b[1] - 0.006), ("block_far", "stair_block", Y, lambda b: b[1]), ("parapet_top", "parapet_coping", Z, lambda b: b[1]), ("far", "stone_front", Y, lambda b: b[1]), ("lower_h", "lower_cornice", Z, lambda b: b[1]),
                   ("c2_top", "main_cornice", Z, lambda b: b[1]), ("ridge", "dovecote_side", Z, lambda b: b[1]), ("dv_l", "dovecote_side", Y, lambda b: b[1] - b[0]), ("first", "stair_unseen", Y, lambda b: b[0]), ("c1_out", "lower_cornice", X, lambda b: b[1] + 4.2), ("c2_out", "main_cornice", X, lambda b: b[1] + 4.2)):
    cmp("Left building: " + k, f(B[n][a]), left[k], S5)
cmp("Gate: front", B["gate"][Y][0], 31.8, S2)
cmp("Gate: length of the passage", span("gate", Y), 14.8, S2)
cmp("Room: back wall", B["room_back_wall"][Y][0], 7.4, S2)
cmp("Bed: front", B["bed"][Y][0] + 0.005, 3.63, S2)
cmp("Far wall", B["far_wall"][Y][1] - 1.6, 148.7, S2)
cmp("Observer: height", B["observer"][Z][1], heights["observer"]["height"], S6)
sc = {c["id"]: c for c in load("model3d/scene.json")["cards"]}
px = {r["id"]: r for r in heights["readings_px"]}
for f in heights["figures"]:                         # height of each figure: where its painted top lies on the card, less its floor
    c, o = sc[f["id"]], bpy.data.objects["cut_" + f["id"]]
    top = max(q.co.z for q in o.data.vertices)
    zt = min((q.co for q in o.data.vertices if abs(q.co.z - top) < 1e-4), key=lambda q: q.x).y
    h = top - (px[f["id"]]["top"] - c["box"][1]) * (zt + 5.953) / 2269 - f["floor_H"]
    cmp(f"{f['no']} {f['name']}: height", h, f["height"], S6)
worst = max(rows, key=lambda r: abs(r["difference"]))
(HERE / "size_check.json").write_text(json.dumps(dict(compared=len(rows), largest_difference=worst, rows=rows), indent=1, ensure_ascii=False), encoding="utf-8", newline="\n")
print("compared", len(rows), "largest difference", worst)
for r in rows:
    if abs(r["difference"]) > 0.011:
        print("  over 0.01:", r)
