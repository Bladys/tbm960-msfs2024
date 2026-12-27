# -*- coding: utf-8 -*-
"""Cherche les trous de l'habillage : tire des rayons dans toutes les directions depuis des yeux places dans la cabine, nomme la premiere piece non vitree touchee.
blender --background --python trous.py -- <fichier.blend> [n=200000] [yeux=nom,nom] [etat=cabine:1]"""
import sys, os, math, json
ICI = os.path.dirname(os.path.abspath(__file__)); S = os.path.join(os.path.dirname(ICI), "src", "fuselage"); sys.path.insert(0, S)
import bpy, numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector
import mouvement_fus as K
A = sys.argv[sys.argv.index("--") + 1:]; Q = dict(a.split("=", 1) for a in A[1:]); IN = .0254
bpy.ops.wm.open_mainfile(filepath=A[0]); V, T, nom, mat, os_, V2, T2 = [], [], [], [], [], [], []; n = n2 = 0; M = K.etat(**K.lit(Q.get("etat", ""))); VB = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0.]])
VERRES = ("vitre", "verre", "eclairage")
for o in bpy.data.objects:
    if o.type != "MESH" or "os" not in o or o.name.startswith("ETIQUETTE_"): continue
    me = o.data; me.calc_loop_triangles(); v = np.empty(3 * len(me.vertices)); me.vertices.foreach_get("co", v); v = v.reshape(-1, 3) / IN; h = np.stack([v[:, 0], v[:, 2], -v[:, 1]], 1); m = M[o["os"]]; h = h @ m[:3, :3].T + m[:3, 3]
    ms = [x.name.split(".")[0] for x in me.materials]; t = np.empty(3 * len(me.loop_triangles), int); me.loop_triangles.foreach_get("vertices", t); t = t.reshape(-1, 3); mi = np.empty(len(t), int); me.loop_triangles.foreach_get("material_index", mi); g = np.array([not ms[i].startswith(VERRES) for i in mi]); tt = t; t = t[g]; mi = mi[g]
    if g.sum() < len(g): V2.append(h); T2.append(tt[~g] + n2); n2 += len(h)
    V.append(h); T.append(t + n); n += len(h); nom += [o.name] * len(t); mat += [ms[i] for i in mi]
V = np.concatenate(V); T = np.concatenate(T); BV = BVHTree.FromPolygons(np.concatenate(V2).tolist(), np.concatenate(T2).tolist()); B = BVHTree.FromPolygons(V.tolist(), T.tolist()); print("triangles", len(T), flush=True)
YEUX = dict(pilote=(9.5, 22.5, -141.0), pilote_penche=(15.5, 24.0, -132.0), pilote_bas=(6.0, 14.0, -137.0), copilote=(-9.5, 22.5, -141.0), copilote_bas=(-6.0, 14.0, -137.0), entre=(0, 20.0, -146.0), entre_bas=(0, 4.0, -140.0), cabine_av=(0, 18.0, -165.0), cabine_mi=(0, 16.0, -190.0), cabine_ar=(0, 18.0, -225.0), siege_g=(10.5, 22.0, -222.0), siege_d=(-10.5, 22.0, -222.0), siege_mg=(9.0, 22.0, -176.0), siege_md=(-9.0, 22.0, -176.0), cabine_bas=(0, -4.0, -200.0), pieds_g=(12, 2.0, -205.0), pieds_d=(-12, 2.0, -205.0), soute=(0, 14.0, -256.0), couloir=(0, 6.0, -236.0))
N = int(Q.get("n", 160000)); i = np.arange(N) + .5; ph = np.arccos(1 - 2 * i / N); th = math.pi * (1 + 5 ** .5) * i; D = np.stack([np.cos(th) * np.sin(ph), np.cos(ph), np.sin(th) * np.sin(ph)], 1); L = {}
for y, p in YEUX.items():
    if "yeux" in Q and y not in Q["yeux"].split(","): continue
    P = Vector(p); vus = {}
    for d in D:
        d = Vector(d); r = B.ray_cast(P, d, 400.0); tr = 0
        while "culling" in Q and r[0] is not None and r[1].dot(d) > 1e-4 and tr < 12: tr += 1; r = B.ray_cast(r[0] + d * .003, d, 400.0)      # le simulateur n'affiche pas les faces de dos : le rayon les traverse
        if r[0] is None or mat[r[2]] in ("fuselage_ext", "ventre_ext", "peinture_noire") and nom[r[2]].startswith(("PEAU", "PP_PEAU", "PC_PEAU", "KARMAN", "QUEUE")):
            if BV.ray_cast(P, d, (r[0] - P).length if r[0] is not None else 400.0)[0] is not None: continue      # vu a travers une vitre : normal
            cle = ("JOUR" if r[0] is None else "DEHORS " + nom[r[2]], "-", "-")
        else:
            k = r[2]; dos = r[1].dot(d) > 1e-4; n_ = nom[k]; m_ = mat[k]
            if n_.startswith("PEAU_") or m_.startswith("primaire") or m_ in ("structure", "soute_gris") : cle = (n_, m_, "dos" if dos else "face")
            elif dos: cle = (n_, m_, "dos")
            else: continue
        c = r[0] if r[0] is not None else P + d * 60; vus.setdefault(cle, []).append((*c, *d))
    for cle, W in sorted(vus.items(), key=lambda q: -len(q[1])):
        W = np.array(W); q = W[:, :3]; reste = np.ones(len(q), bool)                     # amas de points distants de moins de 3 pouces
        while reste.any():
            i0 = np.nonzero(reste)[0][0]; am = np.zeros(len(q), bool); am[i0] = True; front = [i0]
            while front:
                j = front.pop(); g = reste & ~am & (np.linalg.norm(q - q[j], axis=1) < (3.0 if cle[0] != "JOUR" else 6.0)); am |= g; front += np.nonzero(g)[0].tolist()
            reste &= ~am; z = q[am]
            if len(z) >= int(Q.get("mini", 2)): print("%-14s %5d  %-26s %-18s %-5s x %6.1f %6.1f  y %6.1f %6.1f  a %7.1f %7.1f" % (y, len(z), cle[0][:26], cle[1][:18], cle[2], z[:, 0].min(), z[:, 0].max(), z[:, 1].min(), z[:, 1].max(), z[:, 2].min(), z[:, 2].max()), flush=True)
