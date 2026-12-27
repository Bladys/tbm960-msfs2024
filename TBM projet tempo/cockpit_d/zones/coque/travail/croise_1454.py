# -*- coding: utf-8 -*-
"""croise.py [ext] [b|h] : aretes d'une piece qui traversent les faces d'une autre : coque contre les autres zones (voisins.npz), contre les pieces de l'exterieur qui restent (ext), et entre pieces mobiles de la coque."""
import sys, json, numpy as np; sys.dont_write_bytecode = True
def coque(cle="b", saute=("COQ_ARRIERE_PROVISOIRE",)):
    with np.load("nappes_1454.npz") as z: d = {k: z[k] for k in z.files}
    I = json.loads(bytes(d["info"]).decode()); o = {}
    for k, n in enumerate(I):
        if "%d_%s_v" % (k, cle) not in d or n["noeud"] in saute: continue
        v, q = d["%d_%s_v" % (k, cle)], d["%d_%s_q" % (k, cle)]; t = np.concatenate([v[q[:, [0, 1, 2]]], v[q[:, [0, 2, 3]]]]); g = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1) > 1e-9; o.setdefault((n["noeud"], n["ile"]), []).append(t[g])
    return {k: np.concatenate(v) for k, v in o.items() if sum(len(x) for x in v)}
def par_noeud(v, t, n): o = np.argsort(n, kind="stable"); u, i = np.unique(n[o], return_index=True); return {str(a): v[t[b]] for a, b in zip(u, np.split(o, i[1:]))}
def aretes(T): E = np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]); k = np.round(E, 4); s = (k[:, 0] > k[:, 1]); f = np.where(k[:, 0, 0] != k[:, 1, 0], k[:, 0, 0] > k[:, 1, 0], np.where(k[:, 0, 1] != k[:, 1, 1], k[:, 0, 1] > k[:, 1, 1], k[:, 0, 2] > k[:, 1, 2])); E[f] = E[f][:, ::-1]; _, i = np.unique(np.round(E.reshape(-1, 6), 4), axis=0, return_index=True); return E[i]
def coupe(E, T, eps=.004):
    """points ou les segments E traversent les triangles T, a plus de eps po des bouts du segment"""
    if not len(E) or not len(T): return np.zeros((0, 3))
    lo, hi = np.maximum(E.min((0, 1)), T.min((0, 1))) - .01, np.minimum(E.max((0, 1)), T.max((0, 1))) + .01
    if (lo > hi).any(): return np.zeros((0, 3))
    E = E[((E.max(1) >= lo) & (E.min(1) <= hi)).all(1)]; T = T[((T.max(1) >= lo) & (T.min(1) <= hi)).all(1)]
    if not len(E) or not len(T): return np.zeros((0, 3))
    a, e1, e2 = T[:, 0], T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]; tl, th = T.min(1), T.max(1); o = []; el, eh = E.min(1), E.max(1)
    for i in range(0, len(E), 400):
        A = E[i:i + 400]; ov = ((el[i:i + 400, None] <= th[None]) & (eh[i:i + 400, None] >= tl[None])).all(2); I, J = np.nonzero(ov)
        if not len(I): continue
        p0 = A[I, 0]; d = A[I, 1] - p0; L = np.linalg.norm(d, axis=1); ok = L > 1e-6; I, J, p0, d, L = I[ok], J[ok], p0[ok], d[ok], L[ok]; p = np.cross(d, e2[J]); det = (e1[J] * p).sum(1); g = np.abs(det) > 1e-12; dt = np.where(g, det, 1); s = p0 - a[J]; u = (s * p).sum(1) / dt; q = np.cross(s, e1[J]); v = (d * q).sum(1) / dt; t = (e2[J] * q).sum(1) / dt; m = g & (u > 1e-4) & (v > 1e-4) & (u + v < 1 - 1e-4) & (t * L > eps) & ((1 - t) * L > eps)
        if m.any(): o.append(p0[m] + d[m] * t[m][:, None])
    return np.concatenate(o) if o else np.zeros((0, 3))
def rapport(A, B, titre, mini=1, sauf=()):
    print("==", titre); ea = {k: aretes(v) for k, v in A.items()}; eb = {}; n = 0
    for kb, tb in sorted(B.items()):
        r = []
        for ka, ta in A.items():
            if (np.maximum(ta.min((0, 1)), tb.min((0, 1))) > np.minimum(ta.max((0, 1)), tb.max((0, 1)))).any() or (ka[0], kb) in sauf: continue
            if kb not in eb: eb[kb] = aretes(tb)
            P = np.concatenate([coupe(ea[ka], tb), coupe(eb[kb], ta)])
            if len(P) >= mini: r.append((ka, P))
        for ka, P in r: n += 1; print("  %-34s %-26s %4d  x %6.2f/%6.2f  y %6.2f/%6.2f  a %7.2f/%7.2f" % ("/".join(ka), kb, len(P), *np.stack([P.min(0), P.max(0)], 1).ravel()))
    print("  ", n, "croisements")
if __name__ == "__main__":
    A = coque("h" if "h" in sys.argv else "b")
    if "ext" in sys.argv:
        from jours import exterieur; B = {e[3]: e[0][e[1]] for e in exterieur()}; rapport(A, B, "exterieur")
    else:
        z = np.load("voisins.npz"); Z = [a for a in sys.argv[1:] if a + "|v" in z.files] or [k[:-2] for k in z.files if k.endswith("|v")]
        for zo in Z: rapport(A, par_noeud(z[zo + "|v"], z[zo + "|t"], z[zo + "|n"]), zo)
