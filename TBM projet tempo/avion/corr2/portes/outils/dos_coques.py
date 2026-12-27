# -*- coding: utf-8 -*-
"""Compte, pour chaque piece des modules demandes, la surface vue de dos : de chaque face partent des rayons ; ceux qui vont a plus de 8 pouces sans rien toucher disent d'ou on la voit.
blender --background --python dos_coques.py -- <dossier des sources> <dossier des modules> <sortie.txt> modules=a,b"""
import sys, os, json, time, math
sys.dont_write_bytecode = True
A = sys.argv[sys.argv.index("--") + 1:]; SRC, MODS, OUT = A[:3]; Q = dict(a.split("=", 1) for a in A[3:]); sys.path.insert(0, SRC)
import bpy, bmesh, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import mouvement_fus as K
T0 = time.time(); IN = .0254; VB = np.array([[1, 0, 0], [0, 0, -1.0], [0, 1, 0]]); VOUL = Q["modules"].split(","); TOUS = "peau vitrage porte_cabine escalier porte_pilote coffre cabine equipements empennage karman".split()
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
P = []
for m in TOUS:
    with bpy.data.libraries.load(os.path.join(MODS, "mod_%s.blend" % m), link=False) as (s, d): d.objects = [n for n in s.objects]
    for o in d.objects:
        if o is None or o.type != "MESH" or "os" not in o: continue
        me = o.data; me.calc_loop_triangles(); V = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", V); V = (V.reshape(-1, 3) / IN) @ VB; F = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get("vertices", F); F = F.reshape(-1, 3); mat = [s.name.split(".")[0] if s else "" for s in me.materials]; mi = np.empty(len(me.loop_triangles), np.int32); me.loop_triangles.foreach_get("material_index", mi); P.append(dict(nom=o.name, os=o["os"], m=m, V=V, F=F, mat=[mat[i] if mat else "" for i in mi]))
print("charge", len(P), "pieces", "%.0f s" % (time.time() - T0), flush=True); VERRE = ("vitre", "vitre_cabine", "verre_feu")
rng = np.random.default_rng(5); D = rng.normal(size=(96, 3)); D /= np.linalg.norm(D, axis=1, keepdims=True); R = {}


def coques(F, n):
    """numero de coque de chaque triangle (par arete commune) et coque ouverte ou non"""
    par = np.arange(len(F))
    def rac(a):
        while par[a] != a: par[a] = par[par[a]]; a = par[a]
        return a
    E = {}
    for i, t in enumerate(F.tolist()):
        for k in range(3): E.setdefault((min(t[k], t[(k + 1) % 3]), max(t[k], t[(k + 1) % 3])), []).append(i)
    for L in E.values():
        for j in L[1:]: a, b = rac(L[0]), rac(j); par[a] = b
    c = np.array([rac(i) for i in range(len(F))]); ouv = set(c[L[0]] for L in E.values() if len(L) == 1); return c, ouv


for etat, E in (("ferme", {}), ("ouvert", dict(cabine=1.0, pilote=1.0, soute=1.0))):
    M = K.etat(**E); X, Y, n = [], [], 0
    for p in P:
        m = np.asarray(M[p["os"]], float); p["W"] = p["V"] @ m[:3, :3].T + m[:3, 3]
        g = np.array([not any(x == v for v in VERRE) for x in p["mat"]]); X.append(p["W"]); Y.append(p["F"][g] + n); n += len(p["W"])
    b = BVHTree.FromPolygons(np.concatenate(X).tolist(), np.concatenate(Y).tolist(), all_triangles=True); print("arbre", etat, "%.0f s" % (time.time() - T0), flush=True)
    for p in P:
        if p["m"] not in VOUL: continue
        if "c" not in p: p["c"], p["ouv"] = coques(p["F"], len(p["V"]))
        W = p["W"]; T_ = W[p["F"]]; N = np.cross(T_[:, 1] - T_[:, 0], T_[:, 2] - T_[:, 0]); a = np.linalg.norm(N, axis=1) / 2; N /= np.maximum(2 * a, 1e-12)[:, None]; C = T_.mean(1)
        for c in p["ouv"]:
            i = np.nonzero(p["c"] == c)[0]; i = i if len(i) <= 60 else rng.choice(i, 60, replace=False, p=a[i] / a[i].sum()); av = ar = 0.0; vu_ar = 0
            for f in i:
                s = D @ N[f]; o = Vector(C[f]); u = v = 0
                for d, k in zip(D, s):
                    if abs(k) < .08: continue
                    h = b.ray_cast(o + Vector(N[f] * (.004 if k > 0 else -.004)), Vector(d), 8.0)[0]
                    if h is None:
                        if k > 0: u += k
                        else: v -= k
                av += u; ar += v
            r = R.setdefault((p["nom"], int(c)), dict(n=int((p["c"] == c).sum()), aire=float(a[p["c"] == c].sum()), o=(C[i].mean(0)).round(2).tolist(), mat=p["mat"][int(i[0])])); r[etat] = (round(av / len(i), 2), round(ar / len(i), 2))
with open(OUT, "w", encoding="utf-8") as f:
    par = {}
    for (n, c), r in sorted(R.items()):
        fe, ou = r["ferme"], r["ouvert"]; g = (fe[0] + ou[0], fe[1] + ou[1]); r["dos"] = g[1] > g[0] and g[1] > .3; q = par.setdefault(n, [0, 0, 0.0, 0.0]); q[0] += 1; q[2] += r["aire"]
        if r["dos"]: q[1] += 1; q[3] += r["aire"]
    for n, q in par.items(): f.write("%-26s coques ouvertes %3d (%.2f po2), vues de dos %3d (%.2f po2)\n" % (n, q[0], q[2], q[1], q[3]))
    f.write("\n")
    for (n, c), r in sorted(R.items()):
        if r["dos"] or r["n"] > 30: f.write("%s %-24s %4d tri %.3f po2 en %s %s ferme av/ar %s ouvert av/ar %s\n" % ("DOS" if r["dos"] else "   ", n, r["n"], r["aire"], r["o"], r["mat"], r["ferme"], r["ouvert"]))
print("FINI %.0f s" % (time.time() - T0), flush=True)
