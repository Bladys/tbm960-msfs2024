# -*- coding: utf-8 -*-
"""Mesure les boucles de l'archive de l'utilisateur et les compare aux films du vrai moteur, à sonie égale."""
import sys, os
from concurrent.futures import ProcessPoolExecutor
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [ICI, os.path.join(ICI, "..", "src")]
import numpy as np
from bandes import lire, lufs, tiers, C
import films
D = os.path.join(ICI, "..", "archive_utilisateur_2412", "TBM930_vers_960", "MSFS2024", "common", "sound")
F = {"tbm960_cockpit_ralenti": "int_ralenti", "tbm960_cockpit_intermediaire": None, "tbm960_cockpit_puissance": "int_decollage", "tbm960_cockpit_inversion": None, "tbm960_cockpit_souffle_inverse": None,
     "tbm960_exterieur_ralenti": "ext_ralenti_1", "tbm960_exterieur_intermediaire": None, "tbm960_exterieur_puissance": "ext_decollage_1", "tbm960_starter": "int_demarreur", "tbm960_exterieur_starter": "ext_demarreur",
     "tbm960_combustion_start": "int_montee", "tbm960_exterieur_combustion_start": "ext_montee"}
def mesure(n):
    fe, x = lire(os.path.join(D, n + ".wav")); b = np.array(tiers(x, fe)); L = lufs(x, fe); N = len(x)
    X = np.abs(np.fft.rfft(x.mean(1) * np.hanning(N))) * 4 / N; f = np.fft.rfftfreq(N, 1 / fe); g = 20 * np.log10(X + 1e-9)
    fond = lambda i: np.median(g[max(0, i - int(40 * N / fe)):i + int(40 * N / fe)]); k = np.where((f > 25) & (f < 9000))[0]; w = max(2, int(3 * N / fe))
    p = [i for i in k if g[i] == g[max(0, i - w):i + w + 1].max() and g[i] - fond(i) > 14]; p.sort(key=lambda i: -(g[i])); d = np.abs(np.diff(x.mean(1)))
    joint = abs(x[0] - x[-1]).max() / max(np.percentile(d, 99.9), 1e-6); cor = np.corrcoef(x[:, 0], x[:, 1])[0, 1] if x.shape[1] > 1 else 1
    return n, N / fe, x.shape[1], fe, L, 20 * np.log10(np.abs(x).max()), cor, joint, b, [(round(float(f[i]), 1), round(float(g[i]))) for i in sorted(p[:14])]
if __name__ == "__main__":
    with ProcessPoolExecutor(6) as E: R = list(E.map(mesure, F))
    print("%-34s %5s %5s %6s %6s %5s %6s" % ("fichier", "s", "voies", "LUFS", "crete", "corr", "joint"))
    for n, s, v, fe, L, cr, co, j, b, p in R: print("%-34s %5.1f %5d %6.1f %6.1f %5.2f %6.2f  raies %s" % (n[7:], s, v, L, cr, co, j, " ".join("%g:%d" % q for q in p)))
    print("\n%-34s |" % "tiers d'octave, a la meme sonie", " ".join("%4d" % round(c) for c in C))
    for n, s, v, fe, L, cr, co, j, b, p in R:
        m = b - L; print("%-34s |" % n[7:], " ".join("%4.0f" % q for q in m))
        if F[n]:
            t = np.array(films.tiers(F[n]), float); q = 10 ** (t / 10); from commun import gain_k; kl = -0.691 + 10 * np.log10(np.sum(q * gain_k(np.array(C, float)) ** 2)); t = t - kl
            z = (np.array(C) > 60) & (np.array(C) < 6500); print("%-34s |" % ("   film " + F[n]), " ".join("%4.0f" % q for q in t), "  ecart moyen %.1f dB" % np.mean(np.abs(m - t)[z]))
