# -*- coding: utf-8 -*-
"""lit_voisins.py (Blender) : lit la derniere forme basse de chaque autre zone (lecture seule) et ecrit voisins.npz, en pouces H, un paquet par zone."""
import bpy, glob, os, sys, time, numpy as np
D = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/"; o = {}
for z in sorted(os.listdir(D)):
    if z == "coque" or not os.path.isdir(D + z): continue
    F = [f for f in glob.glob(D + z + "/sortie/*.blend") + glob.glob(D + z + "/travail/*.blend") if "_haut" not in os.path.basename(f)]
    if not F: print(z, "rien"); continue
    F.sort(key=lambda f: ("/sortie" in f.replace("\\", "/"), os.path.getmtime(f))); f = F[-1]; avant = set(bpy.data.objects)
    with bpy.data.libraries.load(f, link=False) as (s, d):
        if "BAS" in s.collections: d.collections = ["BAS"]
        else: d.objects = list(s.objects)
    O = [x for x in bpy.data.objects if x not in avant and x.type == "MESH" and "__" not in x.name]
    for x in O:
        if x.name not in bpy.context.scene.collection.all_objects: bpy.context.scene.collection.objects.link(x)
    bpy.context.view_layer.update(); P, T, N, n = [], [], [], 0
    for x in O:
        me = x.data; me.calc_loop_triangles(); v = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", v); v = v.reshape(-1, 3); M = np.array(x.matrix_world); v = v @ M[:3, :3].T + M[:3, 3]; t = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get("vertices", t); t = t.reshape(-1, 3)
        if np.linalg.det(M[:3, :3]) < 0: t = t[:, ::-1]
        P.append(np.stack([v[:, 0], v[:, 2], -v[:, 1]], 1) / .0254); T.append(t + n); N += [x.name] * len(t); n += len(v)
    if P: o[z + "|v"], o[z + "|t"], o[z + "|n"] = np.concatenate(P), np.concatenate(T), np.array(N); print(z, os.path.basename(f), time.strftime("%H:%M", time.localtime(os.path.getmtime(f))), len(O), "objets", len(o[z + "|t"]), "triangles", flush=True)
np.savez_compressed("H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/coque/travail/voisins.npz", **o); print("fini")
