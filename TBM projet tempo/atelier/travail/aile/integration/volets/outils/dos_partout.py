# -*- coding: utf-8 -*-
"""Tous les triangles d'une zone dont le DOS se voit du dehors (donc absents en jeu), sans choisir de vue : rayons tires derriere chaque triangle, l'aile entiere et l'avion comme caches.
blender -b --python dos_partout.py -- <ens.blend> <avion.blend> <prefixes> <etats du volet> [mini mm2]"""
import sys, math, collections; W = r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier"; sys.dont_write_bytecode = True; sys.path[:0] = [W + "/commun", W + "/aile"]
import chemin, famille as FA, file_attente, bpy, numpy as np, mouvement as K, cotes_aile as G
from mathutils import Vector
from mathutils.bvhtree import BVHTree
np.set_printoptions(suppress=True, precision=2, linewidth=200)
A = sys.argv[sys.argv.index("--") + 1:]; IN = .0254; PRE = tuple(A[2].split(",")); mini = float(A[4]) if len(A) > 4 else 3.0
def lit(o):
    me = o.data; c = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get("co", c); B = np.array(o.matrix_world); c = c.reshape(-1, 3) @ B[:3, :3].T + B[:3, 3]; c = np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1) / IN
    me.calc_loop_triangles(); t = np.zeros(len(me.loop_triangles) * 3, int); me.loop_triangles.foreach_get("vertices", t); t = t.reshape(-1, 3); m = np.zeros(len(me.loop_triangles), int); me.loop_triangles.foreach_get("material_index", m)
    if np.linalg.det(B[:3, :3]) < 0: t = t[:, ::-1]
    return c, t, [me.materials[i].name if len(me.materials) and me.materials[i] else "" for i in m]
bpy.ops.wm.open_mainfile(filepath=A[1]); fixe = [lit(o)[:2] for o in bpy.data.objects if o.type == "MESH" and len(o.data.polygons)]
bpy.ops.wm.open_mainfile(filepath=A[0]); P = [(o.name, o["os"], *lit(o)) for o in bpy.data.objects if o.type == "MESH" and "os" in o and not o.name.startswith("ETIQUETTE_") and o.get("cote", "") in ("", "g")]
D = [np.array([math.sqrt(1 - z * z) * math.cos(2.39996 * i), math.sqrt(1 - z * z) * math.sin(2.39996 * i), z]) for i in range(40) for z in [1 - (2 * i + 1) / 80]]
for e in A[3].split(","):
    et = {**FA.CLES, "volet": float(e)}; M = K.etat(**et); V, F, k = [], [], 0; Q = []
    for c, t in fixe: V.append(c); F.append(t + k); k += len(c)
    for nom, s, c, t, m in P:
        if s in K.CHAINES: c = K.deforme(s, et[K.CHAINES[s]["cle"]], c, M)
        elif s in M: z = np.asarray(M[s]); c = c @ z[:3, :3].T + z[:3, 3]
        V.append(c); F.append(t + k); k += len(c)
        if nom.startswith(PRE): Q.append((nom, c, t, m))
    T = BVHTree.FromPolygons(np.concatenate(V).tolist(), np.concatenate(F).tolist(), epsilon=0.0); tot = 0.0
    for nom, c, t, m in Q:
        a, b, d = c[t[:, 0]], c[t[:, 1]], c[t[:, 2]]; n = np.cross(b - a, d - a); ar = np.linalg.norm(n, axis=1) / 2; ok = ar > 1e-7; n = n / np.maximum(2 * ar, 1e-15)[:, None]; L = []
        for i in np.nonzero(ok)[0]:
            N = n[i]; z = -N; x = np.cross(z, (0, 1.0, 0) if abs(z[1]) < .9 else (1.0, 0, 0)); x /= np.linalg.norm(x); y = np.cross(z, x); g = (a[i] + b[i] + d[i]) / 3; vu = 0
            for p in (g, .7 * a[i] + .3 * g, .7 * b[i] + .3 * g, .7 * d[i] + .3 * g):
                p = Vector(p - N * 1.2e-4)
                for w in D:
                    if w[2] > .12 and T.ray_cast(p, Vector(x * w[0] + y * w[1] + z * w[2]))[0] is None: vu += 1
            if vu: L.append((ar[i] * 645.16, vu / 4 / sum(1 for w in D if w[2] > .12), g, m[i], (a[i], b[i], d[i])))
        s = sum(z[0] for z in L); tot += s
        if s >= mini: L.sort(key=lambda z: -z[0] * z[1]); C = collections.Counter(); [C.update({z[3]: z[0]}) for z in L]; print("DOS volet %s %-28s %4d triangles %8.1f mm2, le pire %.1f mm2 vu par %2d %% des rayons en" % (e, nom, len(L), s, L[0][0], 100 * L[0][1]), L[0][2], {q: round(v, 1) for q, v in C.items()})
    print("DOS volet %s total %.1f mm2" % (e, tot), flush=True)
