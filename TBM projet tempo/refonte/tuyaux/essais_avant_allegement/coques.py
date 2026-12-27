# triangles construits de mes fonctions, sans Blender : banc (defaut), "commun" ou "avant"
import sys; sys.dont_write_bytecode = True
B = "H:/TBM 980/TBM 960/TBM projet tempo/refonte/"
sys.path[:0] = [B + "tuyaux/avant"] if "avant" in sys.argv else []
sys.path.insert(1 if "avant" in sys.argv else 0, B + ("avion/src" if {"commun", "avant"} & set(sys.argv) else "tuyaux/banc/avion/src"))
sys.path.append(B + "tuyaux/essais")
c0 = list(sys.path); import atelier; sys.path[:] = c0
for m in [k for k in sys.modules if k in ("pieces_alentour",)]: del sys.modules[m]
import pieces_alentour as P; print(P.__file__)
def tri(q): return sum(len(f) - 2 for f in q.f)
N = {"tubes_prelevement": ["TUBES"], "colliers_prelevement": ["COLLIERS_PREL"], "vannes_prelevement": ["VANNES"], "ferrures_vertes": ["FERRURES_VERTES"], "caisson": ["CAISSON_ISOLE", "CAISSON_FERRURES"], "durites": ["GAINES_ANTIFEU", "GAINES_ANNELEES", "TRESSES", "COLLIERS_DURITES"], "plenum": ["PLENUM", "PLENUM_RACCORD"], "radiateur_huile": ["RADIATEUR"], "climatisation_droite": ["CONDENSEUR"], "degivrage_levre": ["DEGIVRAGE"], "conduit_admission": ["CONDUIT", "BRIDES"], "sorties_separateur": ["SORTIES_SEP"], "equipements_prise": ["EQUIP"], "tuyere": ["TUYERE"]}
import numpy as np
from collections import Counter, defaultdict
def coques(q):
    V = np.asarray(q.v, float); u, inv = np.unique(np.round(V, 5), axis=0, return_inverse=True); inv = np.asarray(inv).ravel(); F = [tuple(int(inv[i]) for i in f) for f in q.f]; pere = list(range(len(u)))
    def r(i):
        while pere[i] != i: pere[i] = pere[pere[i]]; i = pere[i]
        return i
    W = np.asarray(q.v, float); pv = list(range(len(W)))
    def rv(i):
        while pv[i] != i: pv[i] = pv[pv[i]]; i = pv[i]
        return i
    for f in q.f:
        for a, b in zip(f, f[1:]): pv[rv(a)] = rv(b)
    # soudure par coque : arete = positions + coque d'origine
    G = defaultdict(list)
    for k, f in enumerate(F): G[1].append(k)
    for f in F:
        for a, b in zip(f, f[1:]): pere[r(a)] = r(b)
    E = defaultdict(list)
    for k, f in enumerate(F):
        for a, b in zip(f, f[1:] + f[:1]):
            if a != b: E[(min(a, b), max(a, b))].append(1 if a < b else -1)
    ouv = Counter(); inc = Counter()
    for (a, b), l in E.items():
        if len(l) == 1: ouv[r(a)] += 1
        elif len(l) == 2 and sum(l): inc[r(a)] += 1
    vol = Counter(); cen = defaultdict(list)
    for f in F:
        p = r(f[0]); o = u[f[0]]
        for i in range(1, len(f) - 1): cen[p].append((f[0], f[i], f[i + 1]))
    neg = []
    for p, T in cen.items():
        X = u[np.array(T)]; X = X - X.reshape(-1, 3).mean(0); v = float(np.einsum("ij,ij->i", X[:, 0], np.cross(X[:, 1], X[:, 2])).sum() / 6)
        if v < -1e-7 and not ouv[p]: neg.append((np.round(u[np.array(T)].reshape(-1, 3).mean(0), 2).tolist(), len(T), round(v, 4)))
    return len(cen), [(np.round(u[p], 2).tolist(), n, len(cen[p])) for p, n in ouv.items()], sum(inc.values()), neg
for f, n in N.items():
    if f in ("plenum", "conduit_admission", "sorties_separateur"): pass
    try: q = getattr(P, f)()
    except Exception as e: print(f, "Blender requis", type(e).__name__); continue
    q = q if isinstance(q, (tuple, list)) else (q,)
    for a, b in zip(n, q):
        if len(b.f): c, o, i, g = coques(b); print(a, "tri", tri(b), "coques", c, "ouvertes", len(o), (o if "tout" in sys.argv else o[:4]), "sens incoherents", i, "retournees", len(g), g)
