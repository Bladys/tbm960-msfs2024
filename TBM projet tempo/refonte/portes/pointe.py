# -*- coding: utf-8 -*-
"""Dit ce qui se trouve sous des pixels : piece, matiere, position (ouverte), normale, teinte sRGB, occlusion / rugosite / metal, normales lissees ou non.
pointe(S, K, L, H, [(x, y), ...])"""
from rendu import *


def pointe(S, K, L, H, px, titre=""):
    op = [k for k, s in enumerate(S) if not (s["dec"] or s["verre"])]; R = _c([S[k] for k in op], K, L, H); tri, pc, ou, X, ok, T0 = R; print(titre)
    for x, y in px:
        t = int(X[y, x, 0])
        if t < 0: print("   (%4d,%4d) ciel" % (x, y)); continue
        s = S[op[pc[t]]]; q = ou[t]; u, v = X[y, x, 1], X[y, x, 2]; w = np.array([1 - u - v, u, v]); p = w @ s["V"][q]; n = np.cross(s["V"][q][1] - s["V"][q][0], s["V"][q][2] - s["V"][q][0]); ar = np.linalg.norm(n) / 2; n /= np.linalg.norm(n) + 1e-20; uv = (w @ s["UV"][q])[None]; al, co = tex(s["albd"], s["livree"]), tex(s["comp"], s["livree"]); a = lis(al, uv)[0] * 255 if al is not None else s["fac"] * 255; o = lis(co, uv)[0] if co is not None else (0, 0, 0)
        dn = np.degrees(np.arccos(np.clip((s["N"][q] @ n).min(), -1, 1))) if s["N"] is not None else 0
        print("   (%4d,%4d) %-22s %-12s pos %6.3f %6.3f %6.3f  n %5.2f %5.2f %5.2f  aire %6.1f mm2  teinte %3d %3d %3d  occ %.2f rug %.2f met %.2f  lissage %2.0f deg" % (x, y, s["noeud"][:22], s["mat"].replace("TBM960_", "")[:12], *p, *n, ar * 1e6, *a[:3], *o[:3], dn))


from rendu import _couche
def _c(S, K, L, H): return _couche(S, K, L, H, "p")
