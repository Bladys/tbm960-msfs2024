# -*- coding: utf-8 -*-
"""Essai du dernier niveau (silhouette, 500 sommets) hors de Blender, sur geo.npz et loin.npy."""
import sys, os, time
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
from essai_niveaux import *
g = geo(); g.M = np.unique(g.atlas, return_inverse=True)[1].reshape(-1); px = np.load(D + "/loin.npy")[0]; D2 = D + "/tmp_dernier"; os.makedirs(D2, exist_ok=True); axe = np.array([0, 6 * .0254, 0]); dens = LO.reperes(g, px); ch = [a for a in sys.argv[1:] if "=" not in a]; opt = {a.split("=")[0]: float(a.split("=")[1]) for a in sys.argv[1:] if "=" in a}
for m in [x for x in DC.MODELES if not ch or x[7:] in ch]:
    md = g.modele == m; c = g.X.mean(1) - axe; c[:, 2] = 0; v = (g.atlas == "V") & md & ((g.normale * c).sum(1) > 0) & (g.aire > 1e-7); t = md & ~np.isin(g.atlas, list("VLEIJUHN")); h = time.time(); r = LO.dernier(g, t | v, px, dens, 480, D2, v, **opt); Y = r["P"][r["T"]]; j = np.nonzero((t | v) & g.vu & ((px > 0) | v))[0]
    print(m, r["texte"][:200], "%.1f s" % (time.time() - h)); print("   planches", dict(zip(*np.unique(g.atlas[r["source"]], return_counts=True))), "boite", Y.min((0, 1)).round(2), Y.max((0, 1)).round(2), "avant", g.X[j].min((0, 1)).round(2), g.X[j].max((0, 1)).round(2)); print("      aller %s | retour %s" % tuple(x.split(":")[1] for x in (RD.ecarts(g.X[j], Y, dossier=D2), RD.ecarts(Y, g.X[j], dossier=D2))), flush=True); np.savez(D + "/niv_%s_4.npz" % m, **{k: v_ for k, v_ in r.items() if k != "texte"})
