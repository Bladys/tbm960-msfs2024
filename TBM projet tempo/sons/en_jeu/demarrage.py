# -*- coding: utf-8 -*-
"""Lit un enregistrement d'arret puis de demarrage avec ses variables, et donne la sonie et le spectre a chaque etape, face au calcul."""
import sys, os, io, contextlib
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(ICI, "..", "src"), os.path.join(ICI, "..", "mesures")]
import numpy as np, simuler as S, faire_sons as F
from bandes import lire, lufs, tiers, C, pond_k
fic, vue = sys.argv[1], sys.argv[2]; fe, x = lire(fic); V = np.array([[float(q) for q in l.split()] for l in open(fic[:-4] + "_var.txt") if len(l.split()) == 7])
t = V[:, 0] / 1000; ng, npp, comb, dem, etin, cpl = V[:, 1:].T
with contextlib.redirect_stdout(io.StringIO()): w = F.calculer(ecrire=False)
i_arret = np.argmax(comb < .5); i_dem = np.argmax(dem > .5); i_all = i_dem + np.argmax(comb[i_dem:] > .5); i_fin = i_all + np.argmax(dem[i_all:] < .5)
print("arret %.1f s ; demarreur %.1f s ; allumage %.1f s (Ng %.1f %%) ; demarreur coupe %.1f s (Ng %.1f %%)" % (t[i_arret], t[i_dem], t[i_all], ng[i_all], t[i_fin], ng[i_fin]))
E = [("arret + 1 s", t[i_arret] + 1), ("arret + 3 s", t[i_arret] + 3), ("arret + 8 s", t[i_arret] + 8), ("demarreur 8 %", None), ("demarreur 14 %", None), ("allumage - 1 s", t[i_all] - 1), ("allumage + 0,6", t[i_all] + .6), ("allumage + 2 s", t[i_all] + 2), ("montee 30 %", None), ("montee 40 %", None), ("montee 50 %", None), ("ralenti fin", t[-1] - 4)]
for n, q in E:
    if q is None:
        g = float(n.split()[1]); j = i_dem + np.argmax(ng[i_dem:] >= g); q = t[j]
    a, b = q - .4, q + .4
    if n == "ralenti fin": a, b = q - 3, q + 3
    y = x[int(a * fe):int(b * fe)]; j = np.argmin(abs(t - q))
    e = S.etat(ng[j], npp[j], cpl[j] / 23.9 if False else 2.4 * comb[j]); 
    for k, v in (("combustion", comb[j]), ("demarreur", dem[j])):
        if isinstance(e, dict) and k in e: e[k] = v
    print("%-15s t %5.1f Ng %5.1f Np %5.0f  jeu %6.1f LUFS |" % (n, q, ng[j], npp[j], lufs(np.concatenate([y, y]), fe)), " ".join("%4.0f" % v for v in tiers(y, fe)))
k = pond_k(x, fe); d = [-0.691 + 10 * np.log10(np.sum(np.mean(k[int(v * fe):int((v + .1) * fe)] ** 2, 0)) + 1e-12) for v in np.arange(t[i_all] - .8, t[i_all] + 1.6, .1)]
print("autour de l'allumage, par dixieme :", " ".join("%.0f" % v for v in d))
