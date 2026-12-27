# -*- coding: utf-8 -*-
"""mesvis.py ens.blend : pour chaque vis d'EQ_RADAR_VIS et d'EQ_PALETTE_VIS, hauteur de la surface reelle sous la vis par rapport au plan de sa tete, et part visible"""
import sys; sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun")
import chemin, famille as FA, file_attente
import bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
A = sys.argv[sys.argv.index("--") + 1:]; IN = .0254; bpy.ops.wm.open_mainfile(filepath=A[0])
def lit(o):
    me = o.data; c = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get("co", c); B = np.array(o.matrix_world); c = c.reshape(-1, 3) @ B[:3, :3].T + B[:3, 3]; c = np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1) / IN; me.calc_loop_triangles(); t = np.zeros(len(me.loop_triangles) * 3, int); me.loop_triangles.foreach_get("vertices", t); t = t.reshape(-1, 3); m = np.zeros(len(me.loop_triangles), int); me.loop_triangles.foreach_get("material_index", m); return c, t, [me.materials[k].name for k in m]
for nom, cote in (("EQ_RADAR_VIS", "g"), ("EQ_PALETTE_VIS", "d")):
    O = [o for o in bpy.data.objects if o.type == "MESH" and "os" in o and o.get("cote", "") in ("", cote) and not o.name.startswith("ETIQUETTE_")]; V = [o for o in O if o.name == nom][0]; c, t, m = lit(V); fond = BVHTree.FromPolygons(*[x.tolist() for x in lit(V)[:2]])
    autres = [(o.name, BVHTree.FromPolygons(*[x.tolist() for x in lit(o)[:2]])) for o in O if o.name != nom and (o.name.startswith("EQ_RADAR") or o.name.startswith("EQ_PAL") or o.name.startswith("AILE_"))]
    u, r = np.unique(np.round(c, 4), axis=0, return_inverse=True); r = np.asarray(r).ravel(); T = r[t]; p = np.arange(len(u))
    while True:
        q = p.copy(); k = np.minimum(np.minimum(p[T[:, 0]], p[T[:, 1]]), p[T[:, 2]]); [np.minimum.at(q, T[:, j], k) for j in range(3)]; q = q[q]
        if (q == p).all(): break
        p = q
    # chaque vis : les deux coques (tete, creux) sont soudees par les sommets du contour
    for g in np.unique(p):
        P = u[p == g]; k = p[T[:, 0]] == g; F_ = [i for i in np.nonzero(k)[0] if m[i] != "fond_vis"]; W = u[T[F_]]; n = np.cross(W[:, 1] - W[:, 0], W[:, 2] - W[:, 0]); a = np.linalg.norm(n, axis=1); n = n / np.maximum(a, 1e-12)[:, None]; gr = np.argmax(a); axe = n[np.abs(n @ n[gr] - 1) < 1e-3].mean(0); axe /= np.linalg.norm(axe); h = P @ axe; haut = h.max(); C = P[h > haut - 1e-3].mean(0); C = C + axe * (haut - C @ axe); R = np.linalg.norm(P - C - np.outer((P - C) @ axe, axe), axis=1).max(); bas = h.min() - haut
        x = np.cross(axe, (0, 0, 1)); x /= np.linalg.norm(x); y = np.cross(axe, x); L = []
        for rr in (0, .3, .6, .95):
            for q in np.linspace(0, 2 * np.pi, 16, endpoint=False):
                Q = C + R * rr * (x * np.cos(q) + y * np.sin(q)); best = (-9, "rien")
                for nn, b in autres:
                    z = b.ray_cast(Vector(Q + axe * .8), Vector(-axe), 1.6)
                    if z[0] is not None and .8 - z[3] > best[0]: best = (.8 - z[3], nn)
                L.append((rr, best[0], best[1]))
        s = {rr: (round(min(l[1] for l in L if l[0] == rr), 3), round(max(l[1] for l in L if l[0] == rr), 3)) for rr in (0, .3, .6, .95)}; print(nom, "centre", C.round(2), "axe", axe.round(2), "R %.3f" % R, "bas de la tete %.3f" % bas, "surface sous le dessus de tete :", s, sorted(set(l[2] for l in L)))
