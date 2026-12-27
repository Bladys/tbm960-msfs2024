# -*- coding: utf-8 -*-
"""diag.py (Blender) : dit ou se croisent les pieces, faces confondues d'un noeud ; coordonnees S (mm). Lit travail/<PRE>.blend."""
import sys, os, json, math
sys.dont_write_bytecode = True
Z = "H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/poste/sieges/"; SOC = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/socle"
for p in (SOC, Z + "src"): sys.path.insert(0, p)
import bpy
import numpy as np
import controle as C, repere as R
bpy.ops.wm.open_mainfile(filepath=Z + "travail/" + os.environ.get("PRE", "v2") + ".blend"); arg = sys.argv[sys.argv.index("--") + 1:]


def S(v, c=1): h = R.blender_vers_h(np.asarray(v)); return (h * np.array([c, 1, 1]) - np.array([12.3, 0, -140.0])) * 25.4


def mats(o):
    me = o.data; me.calc_loop_triangles(); return [me.materials[me.polygons[t.polygon_index].material_index].name for t in me.loop_triangles], [t.polygon_index for t in me.loop_triangles]


def croise(a, b, x=0.0):
    A, B = bpy.data.objects[a], bpy.data.objects[b]; M = None; mv = json.load(open(Z + "sortie/mouvements.json", encoding="utf8"))
    if x: m = [m for m in mv if m["noeud"] == a][0]; M = C.deplacement(m, x)
    t1, v1, f1 = C._arbre(A, M) if M else C._arbre(A); t2, v2, f2 = C._arbre(B); p = t1.overlap(t2); c = 1 if A.matrix_world.translation.x > 0 else -1; m1, m2 = mats(A)[0], mats(B)[0]; G = {}
    for i, j in p: q = S(v2[f2[j]].mean(0), c); r = S(v1[f1[i]].mean(0), c); G.setdefault((m1[i] if len(m1) == len(f1) else "?", m2[j] if len(m2) == len(f2) else "?"), []).append(np.r_[r, q])
    print("==", a, "/", b, "x =", x, ":", len(p), "paires")
    for k, l in G.items(): l = np.array(l); print("   %-40s %4d  sur A de %s a %s ; sur B de %s a %s" % (" / ".join(k), len(l), l[:, :3].min(0).round(0), l[:, :3].max(0).round(0), l[:, 3:].min(0).round(0), l[:, 3:].max(0).round(0)))


def confondues(n, tol=3e-5):
    o = bpy.data.objects[n]; t, v, f = C._arbre(o); m, _ = mats(o); N = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); a = np.linalg.norm(N, axis=1); N /= np.maximum(a, 1e-15)[:, None]; c = v[f].mean(1); G = {}
    for i in range(len(f)):
        for q, n_, j, d in t.find_nearest_range(c[i].tolist(), .004):
            if j <= i or abs(abs(N[i] @ N[j]) - 1) > 1e-3 or abs((c[i] - v[f[j][0]]) @ N[j]) > tol: continue
            if set(np.round(v[f[i]] * 1e6).astype(int).ravel().tolist()) == 0: continue
            A = v[f[j]]; x = c[i]; e = [np.cross(A[(k + 1) % 3] - A[k], x - A[k]) @ N[j] for k in range(3)]
            if min(e) > 1e-12 or max(e) < -1e-12: G.setdefault((m[i], m[j], tuple(S(c[i]).round(0)), "%+d" % round(N[i] @ N[j])), 0); G[(m[i], m[j], tuple(S(c[i]).round(0)), "%+d" % round(N[i] @ N[j]))] += 1
    print("== confondues", n, len(G)); [print("   ", k, x) for k, x in list(G.items())[:24]]


for a in arg:
    q = a.split("/")
    if q[0] == "conf": confondues(q[1])
    else: croise(q[0], q[1], float(q[2]) if len(q) > 2 else 0.0)
