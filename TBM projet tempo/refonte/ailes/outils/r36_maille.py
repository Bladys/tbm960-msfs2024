# -*- coding: utf-8 -*-
"""Tour 5 : diagonales du maillage du winglet et du cadre choisies dans l'espace (le long des plis, pas en travers) ; pied des oreilles du radar jamais sous le capot."""
import os, sys
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI); from remplace import remplace
D = os.path.join(ICI, "..", "..", "atelier", "aile")
remplace(D + "/pieces_aile_saumon.py", [("# ================================================================== 3. WINGLET\n", '''# ================================================================== 3. WINGLET
def retourne(P, T_, pli, carte):
    """echange les diagonales : entre les deux d'un quadrilatere, garde celle le long de laquelle la normale tourne le moins (longueur comprise). Dans la carte (q, v), tres oblique au coude, le mailleur posait ses diagonales en travers du creux : les reflets y faisaient des V"""
    X, N = carte.point(P), carte.normale(P); T_ = [list(map(int, t)) for t in T_]; cout = lambda a, b: np.linalg.norm(N[a] - N[b]) * np.linalg.norm(X[a] - X[b]) + 1e-4 * np.linalg.norm(X[a] - X[b]); aire = lambda a, b, c: (P[b][0] - P[a][0]) * (P[c][1] - P[a][1]) - (P[b][1] - P[a][1]) * (P[c][0] - P[a][0])
    def finesse(a, b, c):
        l = sorted((np.linalg.norm(X[a] - X[b]), np.linalg.norm(X[b] - X[c]), np.linalg.norm(X[c] - X[a]))); return np.linalg.norm(np.cross(X[b] - X[a], X[c] - X[a])) / max(l[2], 1e-9) ** 2
    E = {}
    for i, t in enumerate(T_):
        for k in range(3): E[t[k], t[(k + 1) % 3]] = i
    for tour in range(12):
        n = 0
        for (a, b), i in list(E.items()):
            if a > b or E.get((a, b)) != i or (b, a) not in E or (pli[a] and pli[b]): continue
            j = E[b, a]; c = next(k for k in T_[i] if k not in (a, b)); d = next(k for k in T_[j] if k not in (a, b))
            if (c, d) in E or (d, c) in E or cout(c, d) > .97 * cout(a, b): continue
            s = 1e-3 * max(abs(aire(a, b, c)), abs(aire(b, a, d)))
            if aire(a, d, c) <= s or aire(d, b, c) <= s or min(finesse(a, d, c), finesse(d, b, c)) < min(.10, finesse(a, b, c), finesse(b, a, d)): continue
            T_[i], T_[j] = [a, d, c], [d, b, c]; del E[a, b], E[b, a]; E[a, d] = E[d, c] = E[c, a] = i; E[d, b] = E[b, c] = E[c, d] = j; n += 1
        if not n: break
    return np.array(T_, int)


def tole_espace(nom, carte, *a, **k):
    """T.tole, diagonales choisies dans l'espace"""
    base = T.triangule
    def tri(*x, **y): P, F, b, pl = base(*x, **y); return P, retourne(P, F, pl if len(k.get("pliures", ())) else np.zeros(len(P), bool), carte), b, pl
    T.triangule = tri
    try: return T.tole(nom, carte, *a, **k)
    finally: T.triangule = base


'''), ('return T.tole("SAUMON_WINGLET"', 'return tole_espace("SAUMON_WINGLET"'), ('return T.tole("SAUMON_CADRE"', 'return tole_espace("SAUMON_CADRE"')])
remplace(D + "/pieces_aile_equipement.py", [("nr)), -.12, .22)", "nr)), 0.0, .22)")])
