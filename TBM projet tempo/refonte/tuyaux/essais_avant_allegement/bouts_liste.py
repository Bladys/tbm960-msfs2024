# -*- coding: utf-8 -*-
"""Releve les deux bouts de tous les tubes de mes fonctions, dans le fichier du banc (ou le fichier commun : argument commun) -> essais/bouts.json"""
import sys, json
from atelier import *
if "commun" not in sys.argv: sys.path.insert(0, MOI + "banc/avion/src")
for m in [k for k in sys.modules if k == "pieces_alentour"]: del sys.modules[m]
import pieces_alentour as PA; print(PA.__file__)
B, COUR = [], [None]
def note(P, r0, r1, quoi):
    P = np.asarray(P, float); L = float(longueur(P)[-1])
    if L < 1.2: return
    k = max(1, min(len(P) - 1, int(np.searchsorted(longueur(P), .25)))); d0 = norme(P[0] - P[k]); d1 = norme(P[-1] - P[-1 - k]); n = len([b for b in B if b[1].startswith(COUR[0])]) // 2 + 1; q = "%s %d (%s, long %.1f, r %.2f)" % (COUR[0], n, quoi, L, max(r0, r1))
    for nom, p, d, r in (("debut", P[0], d0, r0), ("fin", P[-1], d1, r1)): B.append(["", q, nom, [round(float(v), 3) for v in (p[0], p[1], -3.85 - p[2])], [round(float(v), 3) for v in (d[0], d[1], -d[2])], round(float(r), 3)])
b0, c0, s0 = PA.balaye, PA._coque, PA._spirale
def balaye(P, r, n=12, fin="inox", *a, **k): R = np.atleast_1d(np.asarray(r, float)); k.get("ferme") or note(P, R[0], R[-1], fin); return b0(P, r, n, fin, *a, **k)
def _coque(P, prof, n=32, fin="inox_tube", *a, **k):
    P = np.asarray(P, float); L = longueur(P); t = float(L[-1]); D = [(e[0] if math.copysign(1, e[0]) > 0 else t + e[0], e[1]) for e in prof]; x0, x1 = max(0, D[0][0]), min(t, D[-1][0]); at = lambda d: np.array([np.interp(d, L, P[:, i]) for i in range(3)])
    Q = np.vstack([at(x0)] + [P[i] for i in np.nonzero((L > x0 + .01) & (L < x1 - .01))[0]] + [at(x1)]); rr = [r for d, r in D]
    if not (abs(D[0][1] - D[-1][1]) < 1e-6 and max(rr) - min(rr) < .2 and D[0][1] == min(rr) and x1 - x0 < 5 and D[0][1] > .15 and fin not in ("inox_tube", "tube")): note(Q, max(r for d, r in D if d <= x0 + .1), max(r for d, r in D if d >= x1 - .1), fin)
    return c0(P, prof, n, fin, *a, **k)
def _spirale(pts, r, *a, **k): note(souple(pts, .2), r, r, "fil blanc"); return s0(pts, r, *a, **k)
PA.balaye, PA._coque, PA._spirale = balaye, _coque, _spirale
for f in sys.argv[1].split(","):
    COUR[0] = f; getattr(PA, f)()
json.dump(B, open(MOI + "essais/bouts.json", "w", encoding="utf-8"), indent=0)
for b in B[::2]: print(b[1], b[3], "->", B[B.index(b) + 1][3])
