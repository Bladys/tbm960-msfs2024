# niveau 3 avec l'ancienne et la nouvelle regle d'abandon : ecart entre ce qui se voit et le niveau reduit
import sys, os, time
sys.path.insert(0, "refonte/decoupe"); from essai_niveaux import *
g = geo(); px = np.load(D + "/loin.npy"); v = px.sum(0); nds = sorted({str(p["noeud"]) for p in g.pieces}); gr = np.array([nds.index(str(p["noeud"])) for p in g.pieces])[g.Q]; ord_ = ~np.isin(g.atlas, list("VLEIJ")) & ~np.array([p["etire"] for p in g.pieces])[g.Q]; d, m0 = LO.reperes(g, v); D2 = D + "/tmp_n3"; os.makedirs(D2, exist_ok=True)
for nom, V in (("avant", (0, 0, 0, 0)), ("apres", LO.VUE)):
    ote = np.zeros(len(g.C), bool)
    for q in (1, 2, 3): ote |= LO.abandons(g, ord_ & ~ote, v, m0, gr, LO.MONTRE[q], V[q])
    for m in DC.MODELES:
        t = (g.modele == m) & ord_; n0 = int(((g.modele == m) & g.vu).sum()); w = t & g.vu & (v > 0) & (d >= .02 * m0); h = time.time(); r = LO.niveau(g, t, v, (d, m0), gr, 3, .05 * n0, "ABFQ", D2, ote, None); X = r["P"][r["T"]]; print(nom, m[7:], len(X), "triangles", len(r["P"]), "sommets, atteint %.1f mm" % r["ecart"], "%.0f s" % (time.time() - h), "aller %s | retour %s" % tuple(x.split(":")[1] for x in (RD.ecarts(g.X[w], X, dossier=D2), RD.ecarts(X, g.X[t & g.vu & (v > 0)], dossier=D2))), flush=True)
