# -*- coding: utf-8 -*-
"""Mes pieces au niveau 1 du jeu, allegees par l'outil meme de l'exporteur (refonte/avion/src : reduction.py, options de loin.py, part de decoupe.py).
bl niveau.py <fichier fini> <fichier a ecrire> [part=.48]      les etiquettes et les coutures (planches E et U) sont gardees entieres, comme dans l'exporteur"""
import os, sys
import bpy
import numpy as np
A = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[-2:]
OPT = dict(x.split("=", 1) for x in A if "=" in x); A = [x for x in A if "=" not in x]
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.normpath(os.path.join(ICI, "..", "..", "avion", "src"))); sys.dont_write_bytecode = True
import reduction as RD
try:
    import loin as LO
    OPTIONS = dict(LO.OPTIONS[1])
except Exception as e: OPTIONS = {}; print("options de loin.py non lues :", e)
bpy.ops.wm.open_mainfile(filepath=A[0]); part = float(OPT.get("part", .48))
P, C, N, U, Q, M, mats, obs, k = [], [], [], [], [], [], [], [], 0
for o in sorted((o for o in bpy.data.objects if o.type == "MESH" and o.name.startswith("CABINE_")), key=lambda o: o.name):
    noms = [s.material.name if s.material else "" for s in o.material_slots]; at = str(o.get("atlas", ""))
    if at in ("E", "U") or any("ETIQUETTE" in n or "BANDES_F" in n or "FILM" in n for n in noms): print("entiere :", o.name, at, noms); continue
    me = o.data; me.calc_loop_triangles(); n = len(me.loop_triangles); g = lambda c, p, w, t=np.float32: (lambda a: (c.foreach_get(p, a), a)[1])(np.zeros(len(c) * w, t)).reshape(-1, w); W = np.array(o.matrix_world); co = g(me.vertices, "co", 3) @ W[:3, :3].T + W[:3, 3]; T, L, pl = g(me.loop_triangles, "vertices", 3, np.int32), g(me.loop_triangles, "loops", 3, np.int32), g(me.loop_triangles, "polygon_index", 1, np.int32)[:, 0]; nn = g(me.corner_normals, "vector", 3) @ np.linalg.inv(W[:3, :3]); uv = np.zeros(len(me.loops) * 2, np.float32); me.uv_layers[0].data.foreach_get("uv", uv); uv = uv.reshape(-1, 2); mi = g(me.polygons, "material_index", 1, np.int32)[:, 0][pl]
    for s in noms: mats.append(s)
    b = len(mats) - len(noms); P.append(co); C.append(T + k); N.append(nn[L].reshape(-1, 9)); U.append(uv[L].reshape(-1, 6)); Q.append(np.full(n, len(obs))); M.append(mi + b); k += len(co); obs.append(o)
P, C, N, U, Q, M = (np.concatenate(x) for x in (P, C, N, U, Q, M)); X, T = RD.soude(P, C, np.zeros(len(C), int)); case = RD.ilots(C, U, Q); print("%d pieces, %d triangles opaques, %d ilots ; options %s" % (len(obs), len(C), case.max() + 1, OPTIONS))
r = RD.allege(X, T, N, U, case, None, np.full(len(T), .3), None, os.path.join(os.path.dirname(A[1]), "travail"), cible=int(part * len(C)), fils=4, **OPTIONS); print("niveau 1 :", len(r["T"]), "triangles, ecart %.2f mm ;" % r["ecart"], r["texte"])
src = r["source"]
for i, o in enumerate(obs):
    s = Q[src] == i; n0 = int((Q == i).sum()); print("   %-32s %5d -> %5d  (%3d %%)" % (o.name, n0, s.sum(), 100 * s.sum() / n0))
    if not s.any(): o.hide_render = True; bpy.data.objects.remove(o); continue
    t = r["T"][s]; v, j = np.unique(t, return_inverse=True); me = bpy.data.meshes.new(o.name + "_n1"); me.from_pydata(r["P"][v].tolist(), [], j.reshape(-1, 3).tolist()); lu = me.uv_layers.new(name="UVMap"); lu.data.foreach_set("uv", r["U"][t].reshape(-1).astype(np.float32)); m = M[src[s]]; um = np.unique(m)
    for x in um: me.materials.append(bpy.data.materials.get(mats[x]))
    me.polygons.foreach_set("material_index", np.searchsorted(um, m).astype(np.int32)); me.polygons.foreach_set("use_smooth", np.ones(len(t), bool)); me.normals_split_custom_set(r["N"][t].reshape(-1, 3).tolist())
    for a in o.data.color_attributes: me.color_attributes.new(a.name, a.data_type, a.domain).data.foreach_set("color", np.ones(4 * (len(me.vertices) if a.domain == "POINT" else len(me.loops)), np.float32))
    o.data = me; o.matrix_world.identity()
bpy.ops.wm.save_as_mainfile(filepath=A[1], compress=False); print("ecrit", A[1])
