# morceaux abandonnes a chaque niveau alors que leur surface reellement visible est grande
import sys, os
sys.path.insert(0, "refonte/decoupe"); from essai_niveaux import *
g = geo(); px = np.load(D + "/loin.npy"); v = px.sum(0); nds = sorted({str(p["noeud"]) for p in g.pieces}); gr = np.array([nds.index(str(p["noeud"])) for p in g.pieces])[g.Q]; ord_ = ~np.isin(g.atlas, list("VLEIJ")) & ~np.array([p["etire"] for p in g.pieces])[g.Q]; d, m0 = LO.reperes(g, v)
nom = np.array([p["nom"] for p in g.pieces]); ote = np.zeros(len(g.C), bool); print("pixels par cm2 d'une tole bien degagee", round(m0, 2))
for q in (1, 2, 3):
    i = np.nonzero(ord_ & ~ote & g.vu)[0]; X, T = LO._soude(g, i, gr); c = RD.morceaux(T); n = c.max() + 1; montre = np.bincount(c, v[i], n) / m0; vue = np.bincount(c, g.aire[i] * 1e4 * (v[i] > 0), n); tot = np.bincount(c, minlength=n); prem = np.zeros(n, int); prem[c[::-1]] = np.arange(len(c))[::-1]; out = montre < LO.MONTRE[q]
    print("niveau %d : %d morceaux, %d abandonnes (moins de %g cm2 montres)" % (q, n, out.sum(), LO.MONTRE[q]))
    for s in (20, 60, 150, 300, 600): w = out & (vue >= s); print("    dont surface visible >= %4d cm2 : %4d morceaux, %6d triangles" % (s, w.sum(), tot[w].sum()))
    w = np.nonzero(out)[0]; w = w[np.argsort(-vue[w])][:26]; print("   ", "; ".join("%s %d cm2 vus, %.0f montres, %d tri" % (nom[g.Q[i[prem[k]]]], vue[k], montre[k], tot[k]) for k in w)); r = np.zeros(len(g.C), bool); r[i] = out[c]; ote |= r
