# -*- coding: utf-8 -*-
"""teintes.py : teinte de mes surfaces lue sur les photos, de part et d'autre des bords (tole / platine du GMC / cadre d'ecran), au meme eclairage."""
import sys, numpy as np; sys.argv = ["x"]; sys.path[:0] = ["H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/planche_centre/src"]
import superpose as S, bandeau as BA, construit as CN
C = BA.cont_gmc(0, 4); u0, v0 = C.min(0); u1, v1 = C.max(0); print("GMC", u0.round(1), u1.round(1), v0.round(1), v1.round(1))
def lit(k, plan, L, r=1.2):
    A = S.photo(k); X = []
    for u, v in L:
        g = np.array([(u + a, v + b) for a in np.linspace(-r, r, 7) for b in np.linspace(-r, r, 7)]); q = S.proj(S.CAM[k], S.H2P(S.pt(plan, -g[:, 0] / 25.4, g[:, 1], 0))).round().astype(int); ok = (q[:, 0] >= 0) & (q[:, 0] < A.shape[1]) & (q[:, 1] >= 0) & (q[:, 1] < A.shape[0]); q = q[ok]
        if len(q): X.append(np.median(A[q[:, 1], q[:, 0]].reshape(-1, 3), 0))
    return np.array(X)
sRGB = lambda c: np.where(c / 255 <= .04045, c / 255 / 12.92, ((c / 255 + .055) / 1.055) ** 2.4)
paires = [((u, v1 + 4.5), (u, v1 - 2.2)) for u in np.linspace(u0 + 12, u1 - 12, 11)] + [((u, v0 - 1.4), (u, v0 + 2.2)) for u in np.linspace(u0 + 12, u1 - 12, 11)]
for k in ("N", "A", "D", "E"):
    try: a, b = lit(k, "bandeau", [p[0] for p in paires[:11]], 1.0), lit(k, "bandeau", [p[1] for p in paires[:11]], .8)
    except Exception as e: print(k, repr(e)[:200]); continue
    n = min(len(a), len(b))
    if n: r = sRGB(b[:n]).mean(1) / np.maximum(sRGB(a[:n]).mean(1), 1e-5); print(k, "tole au-dessus", np.median(a, 0).round(0), "platine", np.median(b, 0).round(0), "rapport lineaire platine / tole : median %.2f (de %.2f a %.2f) sur %d points" % (np.median(r), r.min(), r.max(), n))
f = lambda n: sRGB(np.array(CN.MA.F[n][0], float)).mean(); print("dans mes matieres : platine_gmc / planche = %.2f" % (f("platine_gmc") / f("planche")), CN.MA.F["planche"][:3], CN.MA.F["platine_gmc"][:3], CN.MA.F["cadre_garmin"][:3])
print("--- points choisis")
G = dict(platine_gauche=[(-116.5, -15), (-116.5, 0), (-81, 0)], tole_gauche=[(-128, 12), (-128, 0), (-128, -12)], platine_milieu=[(38, 1), (-25, 0)], platine_droite=[(142, -17), (142, 13), (105, -8)], tole_droite=[(155, 10), (155, 0), (155, -10)], md_cadre=[(-235.9 + 0, 19.4 - 20)], md_bas=[(-262, -20)])
for k in ("N", "A", "D", "E"):
    try: r = {n: lit(k, "bandeau", L, .8) for n, L in G.items()}
    except Exception as e: print(k, repr(e)[:200]); continue
    m = {n: sRGB(v).mean(1) for n, v in r.items() if len(v)}; print(k, {n: v.round(0).astype(int).tolist() for n, v in r.items() if len(v)})
    for a, b in (("platine_gauche", "tole_gauche"), ("platine_droite", "tole_droite")):
        if a in m and b in m: print("    %s / %s = %.2f" % (a, b, np.median(m[a]) / np.median(m[b])))
