# -*- coding: utf-8 -*-
"""Faces de la porte du pilote que l'on ne voit jamais : de chaque triangle partent des rayons ; s'ils touchent tous une piece du meme ensemble rigide (la porte, ou le fuselage), rien ne peut le voir, quelle que soit la position de la porte.
bl jamais_vues.py fus1.blend [rayons=96] [detail=PP_NOM]"""
import sys, os, math
sys.dont_write_bytecode = True
A = sys.argv[sys.argv.index("--") + 1:]; O = dict(a.split("=", 1) for a in A if "=" in a); src = [a for a in A if "=" not in a][0]
import bpy, numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector
bpy.ops.wm.open_mainfile(filepath=src); IN = .0254; N = int(O.get("rayons", 96))
def lit(o):
    me = o.data; me.calc_loop_triangles(); V = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", V); T = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get("vertices", T); n = np.empty(len(me.loop_triangles) * 3, np.float32); me.loop_triangles.foreach_get("normal", n); return V.reshape(-1, 3), T.reshape(-1, 3), n.reshape(-1, 3)
porte, fixe = [], []
for o in bpy.context.scene.objects:
    if o.type != "MESH" or not o.name.startswith(("PP_", "VITRE_PILOTE")): continue
    os_ = o.get("os", o.get("os_", "")) or ""; (fixe if str(os_).startswith("FUSELAGE") else porte).append(o)
print("porte", len(porte), "fuselage", len(fixe), "exemple de proprietes", {k: str(v)[:30] for k, v in list(porte[0].items())[:12]} if porte else "")
i = np.arange(N) + .5; z = 1 - i / N; ph = i * 2.399963; r = np.sqrt(1 - z * z); H = np.c_[r * np.cos(ph), r * np.sin(ph), z]          # demi-sphere reguliere
MOBILES = ("PP_LEVIER", "PP_BOUTON", "PP_PENE", "PP_CORDON"); CLAIRS = ("VITRE", "PP_VOYANTS_VERRE", "PP_PHARE_VERRE", "PP_COUTURE", "PP_LISERE")
def ciel(t, c, P, z_):
    """nombre de rayons libres, sur 4 N, autour de la direction z_, depuis quatre points du triangle P ; s'arrete a 10 % de N"""
    x = np.cross(z_, [0, 0, 1.0] if abs(z_[2]) < .9 else [1.0, 0, 0]); x /= np.linalg.norm(x); y = np.cross(z_, x); D = [Vector(d) for d in H @ np.stack([x, y, z_])]; v = 0
    for p in (c, c + (P[0] - c) * .85, c + (P[1] - c) * .85, c + (P[2] - c) * .85):
        q = Vector(p + z_ * 2e-5); v += sum(1 for d in D if t.ray_cast(q, d, 3.0)[0] is None)
        if v > N * .10: break
    return v
tot = cach = dos_ = 0
for nom, G in (("porte", porte), ("fuselage", fixe)):
    VV, TT, b = [], [], 0
    for o in G:
        if o.name.startswith(CLAIRS + MOBILES): continue
        V, T, _ = lit(o); VV.append(V); TT.append(T + b); b += len(V)
    t = BVHTree.FromPolygons(np.concatenate(VV).tolist(), np.concatenate(TT).tolist())
    for o in G:
        if o.name.startswith(("VITRE", "PP_COUTURE", "PP_LISERE")): continue
        V, T, n = lit(o); P = V[T]; n = n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9); mob = o.name.startswith(MOBILES); u = BVHTree.FromPolygons(V.tolist(), T.tolist()) if mob else t
        a = np.linalg.norm(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]), axis=1) / 2 / IN ** 2; C_ = P.mean(1); face = np.array([ciel(u, C_[f], P[f], n[f]) for f in range(len(T))]); dos = np.array([ciel(u, C_[f], P[f], -n[f]) for f in range(len(T))]); k = face == 0; d = dos > N * .02; tot += len(T); cach += k.sum(); dos_ += d.sum()
        print("%-24s %5d tri ; jamais vus %5d (%4.0f in2) ; DOS VISIBLE %4d (%.2f in2)%s" % (o.name, len(T), k.sum(), a[k].sum(), d.sum(), a[d].sum(), "  <- a l'envers ?" if d.sum() > 3 and a[d & k].sum() > .05 else ""), flush=True)
        if "coques" in O and d.sum() > 2:                                             # par coque (sommets confondus soudes) : celles que l'on voit surtout de dos
            _, w = np.unique(np.round(V / 1e-6).astype(np.int64), axis=0, return_inverse=True); w = w.reshape(-1)[T]; lab = np.arange(w.max() + 1)
            while True:
                m = lab[w].min(1); l2 = lab.copy(); [np.minimum.at(l2, w[:, q], m) for q in range(3)]; l2 = l2[l2]
                if (l2 == lab).all(): break
                lab = l2
            c = lab[w[:, 0]]; mats = [x.name if x else "" for x in o.data.materials]; mi = np.empty(len(o.data.loop_triangles), np.int32); o.data.loop_triangles.foreach_get("material_index", mi); L = {}
            for q in np.unique(c):
                g = c == q; sd, sf = (a * dos * g).sum(), (a * face * g).sum()
                if sd > sf and (d & g).sum() > 1: E = np.sort(np.concatenate([w[g][:, [0, 1]], w[g][:, [1, 2]], w[g][:, [2, 0]]]), 1); _, nb = np.unique(E, axis=0, return_counts=True); m = (C_[g] * a[g][:, None]).sum(0) / a[g].sum() / IN; L.setdefault((mats[np.bincount(mi[g]).argmax()] if mats else "", int(g.sum()), "ouverte" if (nb == 1).any() else "fermee"), []).append((round(float(a[g].sum()), 3), (round(float(m[0]), 2), round(float(m[2]), 2), round(float(-m[1]), 2))))
            for k_, v_ in sorted(L.items(), key=lambda x: -sum(y[0] for y in x[1])): print("      coque de dos :", k_, len(v_), "fois ; aire et centre H", v_[:3])
        if O.get("detail") == o.name:
            for f in np.nonzero(d)[0][:: max(1, d.sum() // 25)]: q = C_[f] / IN; print("      dos vu en H (%.2f %.2f %.2f) aire %.3f, face %d dos %d, normale H (%.2f %.2f %.2f)" % (q[0], q[2], -q[1], a[f], face[f], dos[f], n[f][0], n[f][2], -n[f][1]))
print("TOTAL %d triangles, %d jamais vus, %d dont le dos se voit" % (tot, cach, dos_))
