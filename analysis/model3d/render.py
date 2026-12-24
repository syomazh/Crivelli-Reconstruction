"""Pictures of the 3D model.  blender -b crivelli_model.blend -P render.py -- OUT.png VIEW [scale %] [noassumed] [plain]
VIEW: observer, street, high, room, landing, gate, plan, back, side, front, whole. lean: the house leans as it is painted (0.006 per unit of height). id: every part in a flat colour of its own, for check_model.py."""
import math
import sys

import bpy
from mathutils import Matrix, Vector

a = sys.argv[sys.argv.index("--") + 1:]
out, view, scale = a[0], a[1], int(a[2]) if len(a) > 2 else 40
sc = bpy.context.scene
sc.render.engine = "BLENDER_EEVEE_NEXT"
sc.eevee.taa_render_samples = 24
sc.eevee.use_raytracing = "id" not in a
VIEWS = dict(street=((0.1, -3.6, 5.2), (-0.5, 20, 5.6), 20), high=((-13, -16, 21), (1, 12, 6), 30), room=((1.7, -4.0, 4.1), (4.9, 4.2, 3.3), 25), landing=((0.8, 1.0, 8.6), (-4.4, 8.2, 6.6), 26), gate=((0.3, 15.5, 5.0), (-0.6, 40, 11.5), 24),
             plan=((1, 9, 75), (1, 9.001, 0), 55), back=((9, 75, 26), (-1, 10, 6), 32), side=((-26, 9, 14), (2, 9, 8), 30), whole=((24, -36, 34), (0, 21, 6), 34), front=((6.5, -9, 7.6), (3.5, 2, 6.3), 24))
if view != "observer":
    p, q, lens = VIEWS[view]
    cam = bpy.data.cameras.new("c")
    o = bpy.data.objects.new("c", cam)
    sc.collection.objects.link(o)
    o.location = p
    o.rotation_euler = (Vector(q) - Vector(p)).to_track_quat("-Z", "Y").to_euler()
    cam.lens, cam.clip_end = lens, 600
    sc.camera = o
    sc.render.resolution_x, sc.render.resolution_y = 2400, 1700
else:
    for o in bpy.data.collections["Observer"].objects:
        o.hide_render = True
if "noassumed" in a:
    for o in bpy.data.collections["Assumed"].objects:
        o.hide_render = True
if "lean" in a:
    for o in bpy.data.objects:                        # done on the meshes: an object's own transform cannot hold a shear
        if o.type == "MESH" and (o.get("group") in ("House", "Room") or (o.get("assumed") and o.data.vertices and min(v.co.x for v in o.data.vertices) > 1.9 and max(v.co.y for v in o.data.vertices) < 12)):
            o.data.transform(Matrix(((1, 0, -0.006, 0), (0, 1, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1))))
if "id" in a:
    for o in bpy.data.collections["Assumed"].objects:
        o.hide_render = True
    sc.view_settings.view_transform = "Raw"
    sc.eevee.taa_render_samples = 1
    sc.render.filter_size = 0.01
    sc.render.dither_intensity = 0
    sc.world.node_tree.nodes["Background"].inputs[1].default_value = 0
    k = 0
    table = {}
    for o in sorted((o for o in bpy.data.objects if o.type == "MESH"), key=lambda o: o.name):
        for s in range(len(o.data.materials)):
            k += 1
            table[k] = [o.name, o.data.materials[s].name, o.get("group", ""), int(o.get("cutout", 0))]
            m = bpy.data.materials.new(f"id{k}")
            m.use_nodes = True
            nt = m.node_tree
            old = o.data.materials[s]
            out_n, em = nt.nodes["Material Output"], nt.nodes.new("ShaderNodeEmission")
            em.inputs[0].default_value = ((k % 16) / 15, (k // 16 % 16) / 15, (k // 256) / 15, 1)
            if o.get("cutout"):                       # keep the clear ground of the cut-outs
                tex = nt.nodes.new("ShaderNodeTexImage")
                tex.image = next(n for n in old.node_tree.nodes if n.type == "TEX_IMAGE").image
                gt, mx, tr = nt.nodes.new("ShaderNodeMath"), nt.nodes.new("ShaderNodeMixShader"), nt.nodes.new("ShaderNodeBsdfTransparent")
                gt.operation = "GREATER_THAN"
                gt.inputs[1].default_value = 0.5
                nt.links.new(tex.outputs["Alpha"], gt.inputs[0])
                nt.links.new(gt.outputs[0], mx.inputs[0])
                nt.links.new(tr.outputs[0], mx.inputs[1])
                nt.links.new(em.outputs[0], mx.inputs[2])
                nt.links.new(mx.outputs[0], out_n.inputs[0])
            else:
                nt.links.new(em.outputs[0], out_n.inputs[0])
            o.data.materials[s] = m
    import json
    json.dump(table, open(out + ".json", "w"))
sc.render.resolution_percentage = scale
sc.render.filepath = out
bpy.ops.render.render(write_still=True)
