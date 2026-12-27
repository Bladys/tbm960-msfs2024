import sys, os, time
ICI = "refonte/decoupe"; sys.path.insert(0, ICI)
from essai_niveaux import *
h = time.time(); g = geo(); print("geo %.1f s" % (time.time() - h), flush=True); px = np.load(D + "/loin.npy")[0]
d, m0 = LO.reperes(g, px)
for m in DC.MODELES:
    for part in (0, .25):
        c = g.X.mean(1) - np.array([0, 6 * .0254, 0]); c[:, 2] = 0; v = (g.atlas == "V") & (g.modele == m) & ((g.normale * c).sum(1) > 0) & (g.aire > 1e-7); t = (g.modele == m) & ~np.isin(g.atlas, list("VLEIJUHN")); i = np.nonzero((t & g.vu & (px > 0) & (d >= part * m0)) | (v & g.vu))[0]
        for pas in (.06, .1):
            Y, s = LO.decoupe(g.X[i].reshape(-1, 3), np.arange(3 * len(i)).reshape(-1, 3), pas); X, T, k = LO.carreaux(Y, pas)
            for libre in (0, 1):
                h = time.time(); r = RD.allege(X, T, g.N[i[s[k]]], g.U[i[s[k]]], np.zeros(len(T), int), None, None, None, D, cible=600, bord=.3, couture=0, image=0, pli=60, libre=libre); Z = r["P"][r["T"]]; print(m[7:], part, pas, libre, len(i), len(X), len(T), "|", r["texte"].split(" ; ")[0], "|", r["texte"].split(" ; ")[1], "| %.1f s" % (time.time() - h), "aller %s | retour %s" % tuple(x.split(":")[1] for x in (RD.ecarts(g.X[i], Z, dossier=D), RD.ecarts(Z, g.X[i], dossier=D))), flush=True)
