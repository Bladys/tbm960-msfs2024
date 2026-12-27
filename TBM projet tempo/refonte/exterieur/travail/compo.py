"""morceaux d'un seul tenant (sommets soudes a 1/100 mm) de chaque piece : triangles, aire, boite"""
from rendu import *
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
def composantes(P, tol=1e-5):
    q = np.round(P.reshape(-1, 3) / tol).astype(np.int64); u, inv = np.unique(q, axis=0, return_inverse=True); t = inv.reshape(-1, 3); n = len(u); a = np.r_[t[:, 0], t[:, 1]]; b = np.r_[t[:, 1], t[:, 2]]; k, c = connected_components(coo_matrix((np.ones(len(a)), (a, b)), (n, n)), directed=False); return c[t[:, 0]], t, n
if __name__ == "__main__":
    mod = sys.argv[1]; S = Scene([mod], FERME, q=64); np.set_printoptions(suppress=True, linewidth=200); R = []
    for k, p in enumerate(S.pieces):
        g = np.flatnonzero(S.M == k); c, t, n = composantes(S.P[g]); cu, inv = np.unique(c, return_inverse=True); nt = np.bincount(inv); ar = np.bincount(inv, S.A[g])
        lo = np.full((len(cu), 3), 1e9); hi = -lo; P = S.P[g]; np.minimum.at(lo, inv, P.min(1)); np.maximum.at(hi, inv, P.max(1)); R.append((k, g, inv, nt, ar, lo, hi))
        taille = (hi - lo).max(1); pt = taille < .03; mo = (taille >= .03) & (taille < .3); gr = taille >= .3
        print("%-26s %-22s %7d t %5d morceaux | < 3 cm : %5d morceaux %6d t | 3 a 30 cm : %4d, %6d t | > 30 cm : %4d, %6d t" % (p["noeud"][:26], p["mat"][7:29], len(g), len(cu), pt.sum(), nt[pt].sum(), mo.sum(), nt[mo].sum(), gr.sum(), nt[gr].sum()))
    import pickle; pickle.dump([(S.pieces[k]["noeud"], S.pieces[k]["mat"], g, inv, nt, ar, lo, hi) for k, g, inv, nt, ar, lo, hi in R], open(W + "compo_%s.pkl" % mod, "wb"))
