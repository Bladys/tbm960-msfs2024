# -*- coding: utf-8 -*-
"""Compare un enregistrement du jeu au melange calcule, bande par bande (par voie : calcul - 3 dB).
usage : compare_jeu.py fichier.wav Outside|Inside debut fin ng np couple [manette] [vi] [vs]"""
import sys, os, io, contextlib
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(ICI, "..", "src"), os.path.join(ICI, "..", "mesures")]
import numpy as np, simuler as S, faire_sons as F
from bandes import lire, lufs, tiers, C
a = sys.argv; fe, x = lire(a[1]); x = x[int(float(a[3]) * fe):int(float(a[4]) * fe)]
with contextlib.redirect_stdout(io.StringIO()): w = F.calculer(ecrire=False)
v = [float(q) for q in a[5:]] + [0] * 6
b, k, d = S.melange(w, S.etat(v[0], v[1], v[2], v[3], v[4], v[5]), a[2]); m = np.array(tiers(x, fe)); c = b - 3
print("%-10s %6s |" % ("", "LUFS"), " ".join("%4d" % round(q) for q in C))
print("%-10s %6.1f |" % ("jeu", lufs(x, fe)), " ".join("%4.0f" % q for q in m)); print("%-10s %6.1f |" % ("calcul", k), " ".join("%4.0f" % q for q in c)); print("%-10s %6.1f |" % ("ecart", lufs(x, fe) - k), " ".join("%4.0f" % q for q in m - c))
print("   ", " ".join("%s %.0f" % z for z in sorted(d, key=lambda z: -z[1])))
