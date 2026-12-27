# juge : qui voit-on sous un pixel, quelle part des etiquettes est cachee, cotes de quelques pieces
import sys, os
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "juge.py"), encoding="utf-8").read()
src = src.replace("SC.render.resolution_x, SC.render.resolution_y = W, H; SC.render.filepath = PRE + n + \".png\"; bpy.ops.render.render(write_still=True); print(\"image\", SC.render.filepath, flush=True)", "SC.render.resolution_x, SC.render.resolution_y = W, H; PICK(n, W, H)")
PTS = {"kt": [(397,328)], "i_seuil": [(709,489),(792,249),(900,500)], "h_f_ar": [(509,533),(490,520),(530,600)], "h_plaque": [(629,423),(523,236),(600,200)], "h_poignee": [(95,665)]}
def PICK(n, W, H):
    bpy.context.view_layer.update()
    for o in SC.objects:
        if o.type == "MESH": o.hide_viewport = o.hide_render
    if n == "kt":
        for o in SC.objects:
            if o.name.startswith("VITRE_PILOTE"): o.hide_viewport = True
    dg = bpy.context.evaluated_depsgraph_get(); fr = cam.data.view_frame(scene=SC)    # tr, br, bl, tl
    tr, br, bl_, tl = fr; M = cam.matrix_world; O_ = M.translation.copy()
    for (x, y) in PTS.get(n, []):
        u, v = (x + .5) / W, (y + .5) / H
        p = tl.lerp(tr, u).lerp(bl_.lerp(br, u), v); d = (M @ p - O_).normalized()
        hit, loc, nor, idx, ob, mw = SC.ray_cast(dg, O_ + d * .001, d)
        if hit:
            q = loc / IN; print("PICK", n, (x, y), ob.name, "H=(%.1f, %.1f, %.1f)" % (q.x, q.z, -q.y), "mat", ob.data.materials[ob.data.polygons[idx].material_index].name if ob.data.materials else "-")
        else: print("PICK", n, (x, y), "rien (ciel)")
__file__ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "juge.py"); exec(compile(src, "juge_pick", "exec"))
# occlusion des etiquettes depuis l'oeil du pilote, porte fermee
pose_etat(lit("pilote:0")); bpy.context.view_layer.update()
for o in SC.objects:
    if o.type == "MESH": o.hide_viewport = o.hide_render
dg = bpy.context.evaluated_depsgraph_get()
vis = {o.name: o for o in SC.objects if o.type == "MESH" and not o.hide_render}
import mathutils, random
random.seed(1)
def echant(o, N=1500):
    me = o.data; me.calc_loop_triangles(); T = list(me.loop_triangles); A = [t.area for t in T]; P = []
    for t in random.choices(T, weights=A, k=N):
        a, b, c = (o.matrix_world @ me.vertices[i].co for i in t.vertices); r1, r2 = random.random() ** .5, random.random(); P.append((a * (1 - r1) + b * r1 * (1 - r2) + c * r1 * r2, (o.matrix_world.to_3x3() @ t.normal).normalized()))
    return P
for eye in ((11.4, 25.2, -135), (11.4, 27, -138), (11.4, 23, -132), (13, 22, -130)):
    E = B(eye) * IN
    for nom in ("ETIQUETTE_PP_PULL_TURN", "ETIQUETTE_PP_HOLD_TO_UNLOCK", "ETIQUETTE_PP_LIMITES_H"):
        o = next(v for k, v in vis.items() if k.startswith(nom)); tot = 0; cache = {}
        for p, nrm in echant(o):
            d = p - E; L_ = d.length; d.normalize(); tot += 1
            hit, loc, nor, idx, ob, mw = SC.ray_cast(dg, E, d, distance=L_ - .0004)
            if hit and ob != o: cache[ob.name] = cache.get(ob.name, 0) + 1
        print("OCCL oeil", eye, nom, "cache %.0f %%" % (100 * sum(cache.values()) / tot), {k: round(100 * v / tot) for k, v in sorted(cache.items(), key=lambda t: -t[1])})
# cotes
for nom in ("PP_PLAQUE_PIED", "PP_TIRETTE", "PP_SEUIL", "PP_BAGUE_PICOTS"):
    o = next((v for k, v in vis.items() if k == nom or k.startswith(nom + ".")), None)
    if o:
        P = [o.matrix_world @ v.co / IN for v in o.data.vertices]; print("COTE", nom, "x %.2f y %.2f z %.2f (pouces)" % (max(p.x for p in P) - min(p.x for p in P), max(p.z for p in P) - min(p.z for p in P), max(p.y for p in P) - min(p.y for p in P)), "mats", [m.name for m in o.data.materials])
