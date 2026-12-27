# -*- coding: utf-8 -*-
"""plis.py -- <blend brut> [NOM,NOM...] [module=escalier,coffre] : faces a l'envers d'une coque pourtant fermee (contour rentre qui se croise : chanfrein retourne en languette). Indice d'enroulement juste devant chaque face : 0 = bien, -1 = la face montre son envers."""
import sys; sys.dont_write_bytecode = True
import bpy, numpy as np
A = sys.argv[sys.argv.index("--") + 1:]; O = dict(a.split("=") for a in A[1:] if "=" in a); NOMS = [x for a in A[1:] if "=" not in a for x in a.split(",")]; IN = .0254
bpy.ops.wm.open_mainfile(filepath=A[0])


def enroule(P, T):
    """indice d'enroulement du maillage T (m, 3, 3) autour des points P (n, 3)"""
    R = np.zeros(len(P))
    for i in range(0, len(P), 200):
        a, b, c = (T[None, :, k] - P[i:i + 200, None] for k in range(3)); la, lb, lc = (np.linalg.norm(x, axis=2) for x in (a, b, c)); d = np.einsum("ijk,ijk->ij", a, np.cross(b, c)); e = la * lb * lc + (a * b).sum(2) * lc + (b * c).sum(2) * la + (c * a).sum(2) * lb; R[i:i + 200] = (2 * np.arctan2(d, e)).sum(1) / (4 * np.pi)
    return R


tot = 0
for o in sorted((o for o in bpy.data.objects if o.type == "MESH"), key=lambda o: o.name):
    if NOMS and o.name not in NOMS or not NOMS and o.get("module") not in O.get("module", "escalier,coffre").split(",") and not o.name.startswith("ISSUE_"): continue
    if o.get("atlas") in ("E", "U", "R"): continue
    me = o.data; me.calc_loop_triangles(); n = len(me.vertices); co = np.empty(3 * n); me.vertices.foreach_get("co", co); co = (co.reshape(-1, 3) @ np.array(o.matrix_world)[:3, :3].T + np.array(o.matrix_world)[:3, 3])[:, [0, 2, 1]] * (1, 1, -1) / IN
    T = np.empty(3 * len(me.loop_triangles), np.int32); me.loop_triangles.foreach_get("vertices", T); T = T.reshape(-1, 3); _, s = np.unique(np.round(co, 4), axis=0, return_inverse=True); s = s.reshape(-1); S = s[T]; ok = (S[:, 0] != S[:, 1]) & (S[:, 1] != S[:, 2]) & (S[:, 0] != S[:, 2]); T, S = T[ok], S[ok]
    p = np.arange(s.max() + 1)                                                    # corps : sommets relies
    while True:
        q = p.copy(); m = p[S].min(1)
        for k in range(3): np.minimum.at(q, S[:, k], m)
        q = q[q]
        if (q == p).all(): break
        p = q
    C = p[S[:, 0]]; X = co[T]; N = np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0]); L = np.linalg.norm(N, axis=1); N /= np.maximum(L, 1e-12)[:, None]; mauvais = []
    for c in np.unique(C):
        i = np.nonzero(C == c)[0]; E = np.sort(np.concatenate([S[i][:, [0, 1]], S[i][:, [1, 2]], S[i][:, [2, 0]]]), 1); _, nb = np.unique(E, axis=0, return_counts=True)
        if (nb == 1).any() or len(i) > 6000: continue                             # coque ouverte : pas de dedans
        j = i[L[i] > 2e-5]; w = enroule(X[j].mean(1) + N[j] * .0015, X[i])
        for a, b in zip(j, w):
            if b < -.5: mauvais.append((L[a] / 2, a))
    if mauvais:
        tot += len(mauvais); a = sum(x for x, _ in mauvais); print("PLI %-26s %3d faces, %.4f po2" % (o.name, len(mauvais), a), " ; ".join("(%.2f, %.2f, %.2f) %.4f" % (*X[k].mean(0), x) for x, k in sorted(mauvais, reverse=True)[:6]), flush=True)
print("PLIS", tot, "faces")
