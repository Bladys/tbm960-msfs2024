# -*- coding: utf-8 -*-
"""Pour chaque pixel d'une vue photo : le point du fuselage touche (repere H, pouces), sa normale et sa finition. Sert a l'apercu de la livree (livree.py).
blender --background --python positions.py -- <fichier.blend> <dossier de sortie> <vues separees par des virgules> <dossier src> [largeur=1000]"""
import sys, os, json, time
import numpy as np
A = sys.argv[sys.argv.index("--") + 1:]; BL, OUT, VUES, SRC = A[:4]; LARG = int(A[4].split("=")[-1]) if len(A) > 4 else 1000; sys.dont_write_bytecode = True; sys.path.insert(0, SRC)
import file_attente
import bpy
from mathutils.bvhtree import BVHTree
import mouvement_fus as K
t0 = time.time(); os.makedirs(OUT, exist_ok=True); bpy.ops.wm.open_mainfile(filepath=BL); PH = json.load(open(os.path.join(SRC, "photos_fus.json"), encoding="utf8")); O = [o for o in bpy.context.scene.objects if o.type == "MESH" and "os" in o and o.get("atlas") != "E"]; NOMS = sorted({s.material.name for o in O for s in o.material_slots if s.material}); IDX = {n: i for i, n in enumerate(NOMS)}


def arbre(etat):
    M = K.etat(**etat); V, T, F = [], [], []; n = 0
    for o in O:
        me = o.data; me.calc_loop_triangles(); k = len(me.vertices); c = np.zeros(3 * k); me.vertices.foreach_get("co", c); c = c.reshape(-1, 3); w = np.array(o.matrix_world); c = c @ w[:3, :3].T + w[:3, 3]; h = np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1) / .0254; m = M[o["os"]]; h = h @ m[:3, :3].T + m[:3, 3]
        t = np.zeros(3 * len(me.loop_triangles), np.int32); me.loop_triangles.foreach_get("vertices", t); f = np.zeros(len(me.loop_triangles), np.int32); me.loop_triangles.foreach_get("material_index", f); V.append(h); T.append(t.reshape(-1, 3) + n); F.append(np.array([IDX.get(s.material.name, 0) if s.material else 0 for s in o.material_slots] or [0])[np.minimum(f, max(len(o.material_slots) - 1, 0))]); n += k
    V, T, F = np.concatenate(V), np.concatenate(T), np.concatenate(F); return BVHTree.FromPolygons(V.tolist(), T.tolist(), all_triangles=True), F


ARB = {}
for v in VUES.split(","):
    q = PH["vues"][v]; c = PH["cameras"][q["photo"]]; e = q.get("etat", "")
    if e not in ARB: ARB[e] = arbre(K.lit(e))
    B, F = ARB[e]; W, H = LARG, int(LARG * q["h"] / q["w"]); R = np.array(c["R"]); P = np.array(c["pos"], float); uu, vv = np.meshgrid(q["x0"] + (np.arange(W) + .5) * q["w"] / W, q["y0"] + (np.arange(H) + .5) * q["h"] / H); D = np.stack([(uu - c["w"] / 2) / c["f"], (vv - c["h"] / 2) / c["f"], np.ones_like(uu)], -1).reshape(-1, 3) @ R; D /= np.linalg.norm(D, axis=1, keepdims=True)
    X = np.full((W * H, 3), np.nan, np.float32); N = np.zeros((W * H, 3), np.float32); I = np.full(W * H, 65535, np.uint16); p = tuple(P); rc = B.ray_cast
    for i, d in enumerate(D.tolist()):
        h = rc(p, d)
        if h[0] is not None: X[i] = h[0]; N[i] = h[1]; I[i] = F[h[2]]
    N *= -np.sign((N * D).sum(1, keepdims=True)); np.savez_compressed(os.path.join(OUT, "pos_%s.npz" % v), X=X, N=N, I=I, D=D.astype(np.float32), noms=np.array(NOMS), W=W, H=H); print("POS", v, W, H, "%.1f s" % (time.time() - t0), flush=True)
