# -*- coding: utf-8 -*-
"""Lecture seule : pour les pixels magenta enfermes (trous) des vues du saumon, ce que le rayon traverse dans l'export et dans le maitre."""
import sys, os, collections
sys.dont_write_bytecode = True
ICI = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(os.path.dirname(os.path.dirname(ICI)))
import bpy, numpy as np
from mathutils import Vector, Matrix
IN = .0254; VB = Matrix(((1, 0, 0), (0, 0, -1), (0, 1, 0))); D = R + "/ailes/juge/images/dos/"
VS = (("saumon_dessous", (238, 3, -137), (.1, -1, -.1), 16), ("saumon_dessus", (238, 5, -145), (0, 1, .3), 24))
def trous(f):
    im = bpy.data.images.load(f); W, H = im.size; a = np.array(im.pixels[:], np.float32).reshape(H, W, 4)[::-1]
    m = (a[..., 0] > .9) & (a[..., 1] < .15) & (a[..., 2] > .9); vu = np.zeros_like(m); out = []
    for y0, x0 in zip(*np.nonzero(m)):
        if vu[y0, x0]: continue
        pile = [(y0, x0)]; vu[y0, x0] = 1; C = []; bord = False
        while pile:
            y, x = pile.pop(); C.append((x, y))
            if x in (0, W - 1) or y in (0, H - 1): bord = True
            for Y, X in ((y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1), (y - 1, x - 1), (y + 1, x + 1), (y - 1, x + 1), (y + 1, x - 1)):
                if 0 <= Y < H and 0 <= X < W and m[Y, X] and not vu[Y, X]: vu[Y, X] = 1; pile.append((Y, X))
        if len(C) >= 3 and len(C) < 6000: out.append(C)
    return W, H, sorted(out, key=len, reverse=True)
def ray(W, H, c, d, large, px, py, garde):
    c = VB @ Vector(c) * IN; z = (VB @ Vector(d)).normalized(); x = Vector((0, 0, 1)).cross(z); x = x.normalized() if x.length > 1e-3 else Vector((1, 0, 0)); y = z.cross(x)
    o = c + z * large * IN * 70 / 36; v = (-z + x * ((px + .5 - W / 2) / W * 36 / 70) + y * (-(py + .5 - H / 2) / W * 36 / 70)).normalized()
    dg = bpy.context.evaluated_depsgraph_get(); hits = []
    for _ in range(40):
        ok, loc, n, i, ob, M = bpy.context.scene.ray_cast(dg, o, v)
        if not ok: break
        if garde(ob):
            me = ob.data; mat = me.materials[me.polygons[i].material_index].name if me.materials else "?"
            q = loc / IN; hits.append((ob.name, mat, "DOS" if n.dot(v) > 0 else "face", (round(q.x, 2), round(q.z, 2), round(-q.y, 2))))
            if n.dot(v) < 0 and not any(k in mat for k in ("GLACE", "ETIQUETTE", "VITRE")): break
        o = loc + v * 1e-5
    return hits
for nom, c, d, l in VS:
    for src, f in (("export", "/essais/ailes/projet/TBM960_AILES_EXPORT.blend"), ("maitre", "/essais/juge_ailes/projet/TBM960_AILES.blend")):
        bpy.ops.wm.open_mainfile(filepath=R + f)
        if src == "export":
            G = {o.name for o in bpy.data.collections["TBM960_AILE_GAUCHE_LOD0"].all_objects}; garde = lambda o: o.name in G
        else:
            garde = lambda o: "os" in o and o.get("cote", "") != "d"
        for o in bpy.context.scene.objects:
            if o.type == "MESH" and not garde(o): o.hide_viewport = True
        W, H, T = trous(D + "export_" + nom + ".png")
        print("VUE", nom, src, "composantes", len(T), "pixels", sum(map(len, T)), flush=True)
        stat = collections.Counter(); ex = {}
        for C in T[:25]:
            for px, py in C[:: max(1, len(C) // 12)]:
                h = ray(W, H, c, d, l, px, py, garde)
                vis = [a for a in h if a[2] == "face" and not any(k in a[1] for k in ("GLACE", "ETIQUETTE", "VITRE"))]
                cle = ("bouche par " + vis[0][0] if vis else ("AUCUNE face" if not h else "dos seulement : " + ",".join(sorted({a[0] + "/" + a[1] for a in h})[:3])))
                stat[cle] += 1; ex.setdefault(cle, (h[0][3] if h else None, (int(px), int(py))))
        for k, n in stat.most_common(8): print("   ", n, k, ex[k], flush=True)
