# -*- coding: utf-8 -*-
"""verifie_gravures.py : hauteur de chaque gravure et de chaque voyant au-dessus de la forme basse, mesuree par rayons (sommets et milieu des triangles)."""
import sys, numpy as np
sys.argv = ["x"]; sys.path[:0] = ["H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/planche_centre/src"]
import essai as ES, construit as CN
CN.HAUTES = False; CN.construit(); avant = {id(o) for o in ES.OBJ}; ES.graves(CN)
def tri(o):
    V = (o.piece.v @ o.M[:3, :3].T + o.M[:3, 3]) * 25.4; return np.array([(V[g[0]], V[g[k]], V[g[k + 1]]) for g in o.piece.f for k in range(1, len(g) - 1)], float).reshape(-1, 3, 3)
BAS = [o for o in ES.OBJ if o.ou == "BAS"]; G = [o for o in BAS if id(o) not in avant or "GRAV" in o.name or "_LUM" in o.name]; IG = {id(o) for o in G}; S = [o for o in BAS if id(o) not in IG and not o.name.endswith("_VERRE")]; T = np.concatenate([tri(o) for o in S]); N = np.concatenate([[k] * len(tri(o)) for k, o in enumerate(S)]).astype(int); print(len(G), "gravures et voyants ;", len(S), "surfaces,", len(T), "triangles")
A, E1, E2 = T[:, 0], T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]; mauvais = 0
for o in G:
    t = tri(o); n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); l = np.linalg.norm(n, axis=1); ok = l > 1e-9; t, n = t[ok], n[ok] / l[ok][:, None]; P = np.concatenate([.94 * t + .06 * t.mean(1, keepdims=True), t.mean(1, keepdims=True)], 1).reshape(-1, 3); Q = np.repeat(n, 4, 0); h = np.full(len(P), np.nan); qui = np.full(len(P), -1)
    for i in range(len(P)):
        d = -Q[i]; o_ = P[i] + Q[i] * 3.0; p = np.cross(d, E2); det = (E1 * p).sum(1); k = np.abs(det) > 1e-12; iv = np.where(k, 1 / np.where(k, det, 1), 0); s = o_ - A; u = (s * p).sum(1) * iv; q = np.cross(s, E1); v = (q @ d) * iv; r = (E2 * q).sum(1) * iv; k &= (u >= -1e-7) & (v >= -1e-7) & (u + v <= 1 + 1e-7) & (r > 0) & (r < 8)
        if k.any(): j = np.flatnonzero(k)[np.argmin(r[k])]; h[i] = r[j] - 3.0; qui[i] = N[j]
    b = np.isnan(h); m = h[~b]; w = {S[q].name for q in qui[~b]}
    if b.any() or len(m) == 0 or m.min() < .03 or m.max() > .5: mauvais += 1; print("%-26s h de %.3f a %.3f mm, sans surface dessous %d/%d ; sur %s" % (o.name, m.min() if len(m) else 0, m.max() if len(m) else 0, b.sum(), len(h), sorted(w)[:4]))
print("gravures ou voyants a revoir :", mauvais)
for o in G:
    if o.name not in ("PLANCHE_CENTRE_GRAVURES", "CEN_001_LUM"): continue
    t = tri(o); n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); l = np.linalg.norm(n, axis=1); ok = l > 1e-9; t, n = t[ok], n[ok] / l[ok][:, None]; c = t.mean(1); vus = 0
    for i in range(len(c)):
        d = -n[i]; o_ = c[i] + n[i] * 3.0; p = np.cross(d, E2); det = (E1 * p).sum(1); k = np.abs(det) > 1e-12; iv = np.where(k, 1 / np.where(k, det, 1), 0); s = o_ - A; u = (s * p).sum(1) * iv; q = np.cross(s, E1); v = (q @ d) * iv; r = (E2 * q).sum(1) * iv; k &= (u >= -1e-6) & (v >= -1e-6) & (u + v <= 1 + 1e-6) & (r > 0) & (r < 8)
        h = r[k].min() - 3 if k.any() else None
        if h is None or h < .045: vus += 1; print(o.name, "triangle", i, "milieu H", (c[i] / 25.4).round(3).tolist(), "taille", l[i].round(3), "hauteur", h) if vus < 12 else None
