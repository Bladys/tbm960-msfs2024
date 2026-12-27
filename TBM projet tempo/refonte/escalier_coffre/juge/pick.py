# juge : nomme l'objet sous un pixel d'une vue de regarde.py (meme camera).  pts="x,y;x,y" (pixels d'une image 1400x900)
import os, sys
here = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(os.path.dirname(here))
src = open(os.path.join(R, "outils", "regarde.py"), encoding="utf8").read()
src = src.split('if "photos" in O:')[0]
g = {"__file__": os.path.join(R, "outils", "regarde.py"), "__name__": "pick"}
exec(compile(src, "regarde_tete", "exec"), g)
import bpy; from mathutils import Vector, Matrix
O, SC, B, v3, IN, cam = g["O"], g["SC"], g["B"], g["v3"], g["IN"], g["cam"]
H = lambda q: (round(q[0] / IN, 2), round(q[2] / IN, 2), round(-q[1] / IN, 2))
for o in SC.objects: o.hide_viewport = o.hide_render
for part in O["vues"].split("/"):
    c, d, l, focale, pts = part.split("|")
    c = B(v3(c)) * IN; d = B(v3(d)).normalized(); dist = float(l) * IN * float(focale) / 36; p = c + d * dist; z = d
    h = Vector((0, 0, 1)) if abs(z.z) < .98 else Vector((0, 1, 0)); x = h.cross(z).normalized(); y = z.cross(x); Rm = Matrix((x, y, z)).transposed()
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); W, HH = 1400, 900
    for t in pts.split(";"):
        u, v = (float(a) for a in t.split(","))
        sx = (u - W / 2) / W * 36 / float(focale); sy = (HH / 2 - v) / W * 36 / float(focale)
        dr = (Rm @ Vector((sx, sy, -1))).normalized(); org = p.copy(); n = 0
        ok, q, nn, i, o, mw = SC.ray_cast(dg, org, dr)
        if ok:
            me = o.evaluated_get(dg).data; m = me.materials[me.polygons[i].material_index] if me.materials and i < len(me.polygons) else None
            print("PICK %s px=%s,%s -> %s [%s] H=%s dist=%.1fin envers=%s" % (part.split("|")[0], u, v, o.name, m.name if m else None, H(q), (q - p).length / IN, nn.dot(dr) > 0))
        else: print("PICK px=%s,%s -> rien" % (u, v))
