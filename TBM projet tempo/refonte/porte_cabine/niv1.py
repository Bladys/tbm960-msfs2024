# -*- coding: utf-8 -*-
"""Apercu du niveau 1 : mes pieces d'un essai rapide allegees d'un coup par l'outil commun (reduction.exe), comme le fait l'exporteur, a la meme part de triangles. Plus severe que le vrai niveau : l'exporteur enleve d'abord ce que personne ne voit a 7 m.
bl niv1.py <fus1.blend> <sortie.blend> [part=.47] [prefixes=PC_,KARMAN_COIN,KARMAN_CLOISON]"""
import bpy, sys, os, tempfile, numpy as np
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SRC = os.path.join(R, "avion", "src"); sys.path.insert(0, SRC)
import reduction as RD, loin as LO
a = sys.argv[sys.argv.index("--") + 1:]; O = dict(v.split("=", 1) for v in a[2:]); part = float(O.get("part", .47)); pre = tuple(O.get("prefixes", "PC_,KARMAN_COIN,KARMAN_CLOISON").split(",")); bpy.ops.wm.open_mainfile(filepath=a[0])
L = [o for o in bpy.data.objects if o.type == "MESH" and o.name.startswith(pre) and "os" in o and len(o.data.polygons)]; P, C, N, U, Q, G, M = [], [], [], [], [], [], []; base = 0; gr = {g: i for i, g in enumerate(sorted({o["os"] for o in L}))}
for k, o in enumerate(L):
    me = o.data; me.calc_loop_triangles(); n = len(me.loop_triangles); t = np.empty(3 * n, np.int32); me.loop_triangles.foreach_get("vertices", t); l = np.empty(3 * n, np.int32); me.loop_triangles.foreach_get("loops", l); co = np.empty(3 * len(me.vertices), np.float32); me.vertices.foreach_get("co", co); no = np.empty(3 * len(me.loops), np.float32); me.corner_normals.foreach_get("vector", no); mi = np.empty(n, np.int32); me.loop_triangles.foreach_get("material_index", mi)
    uv = np.zeros((len(me.loops), 2), np.float32)
    if me.uv_layers: q = np.empty(2 * len(me.loops), np.float32); me.uv_layers[0].data.foreach_get("uv", q); uv = q.reshape(-1, 2)
    P.append(co.reshape(-1, 3)); C.append(t.reshape(-1, 3) + base); base += len(me.vertices); N.append(no.reshape(-1, 3)[l].reshape(-1, 9)); U.append(uv[l].reshape(-1, 6)); Q.append(np.full(n, k)); G.append(np.full(n, gr[o["os"]])); M.append(mi)
P, C, N, U, Q, G, M = (np.concatenate(v) for v in (P, C, N, U, Q, G, M)); print("avant : %d pieces, %d triangles" % (len(L), len(C)), flush=True)
petit = lambda T, X: RD.morceaux(T); opt = dict(LO.OPTIONS[1]) if hasattr(LO, "OPTIONS") else {}; X, T = RD.soude(P, C, G); case = RD.ilots(C, U, Q); r = RD.allege(X, T, N, U, case, cible=int(part * len(C)), dossier=tempfile.gettempdir(), **opt); s = r["source"]; print("apres : %d triangles, %d sommets, ecart %.2f mm ; %s" % (len(r["T"]), len(r["P"]), r["ecart"], r["texte"][-160:]), flush=True)
for k, o in enumerate(L):
    i = np.nonzero(Q[s] == k)[0]; me = o.data; mats = list(me.materials); neuf = bpy.data.meshes.new(o.name + "_N1")
    if len(i):
        t = r["T"][i]; u, j = np.unique(t, return_inverse=True); j = j.reshape(-1, 3); neuf.from_pydata(r["P"][u].tolist(), [], j.tolist())
        for m in mats: neuf.materials.append(m)
        neuf.polygons.foreach_set("material_index", M[s[i]]); neuf.polygons.foreach_set("use_smooth", np.ones(len(i), bool)); w = neuf.uv_layers.new(name="UVMap"); li = np.empty(3 * len(i), np.int32); neuf.loops.foreach_get("vertex_index", li); w.data.foreach_set("uv", r["U"][u][li].ravel()); neuf.update(); neuf.normals_split_custom_set_from_vertices(r["N"][u].tolist())
    o["normales"] = "champ"; o.data = neuf
bpy.ops.wm.save_as_mainfile(filepath=a[1]); print("ecrit", a[1])
