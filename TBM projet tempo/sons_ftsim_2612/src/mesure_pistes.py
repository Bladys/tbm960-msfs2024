# -*- coding: utf-8 -*-
"""Mesure des 20 pistes : raies, hauteur dans le temps, niveaux, raccord de boucle, gauche/droite. mesure_pistes.py [spectres]"""
import glob, os, sys, wave
import numpy as np
from scipy.signal import find_peaks, stft
ICI = os.path.dirname(os.path.abspath(__file__)); W = os.path.join(ICI, "..", "wav", "FTSiM-TBM-WAV")
sys.path.insert(0, os.path.join(ICI, "..", "..", "sons", "src"))
from commun import gain_k
def lire(n):
    p = glob.glob(os.path.join(W, "0*", "%02d_*.wav" % n))[0]
    with wave.open(p, "rb") as w: fe = w.getframerate(); x = np.frombuffer(w.readframes(w.getnframes()), "<i2").reshape(-1, 2) / 32768
    return os.path.basename(p), fe, x
def lufs(x, fe):
    f = np.fft.rfftfreq(len(x), 1 / fe); P = (2 * np.abs(np.fft.rfft(x, axis=0)) ** 2 / len(x) ** 2).sum(1); P[0] = 0; return -.691 + 10 * np.log10(np.sum(P * gain_k(f) ** 2) + 1e-20)
def pics(m, fe, bas, haut, k):
    n = len(m); X = np.abs(np.fft.rfft(m * np.hanning(n), 4 * n)); f = np.fft.rfftfreq(4 * n, 1 / fe); s = (f >= bas) & (f <= haut); X, f = 20 * np.log10(X[s] / n * 4 + 1e-9), f[s]
    i, _ = find_peaks(X, prominence=8, distance=max(1, int((1.5 if haut < 1000 else 15) / f[1] * 1 if f[0] == 0 else (1.5 if haut < 1000 else 15) / (f[1] - f[0])))); i = i[np.argsort(-X[i])][:k]; return sorted((round(f[j], 1), round(X[j])) for j in i)
if __name__ == "__main__":
    for n in range(1, 21):
        nom, fe, x = lire(n); m = x.mean(1); c = np.corrcoef(x.T)[0, 1]; g = 10 * np.log10((x ** 2).mean(0))
        d = np.diff(x, axis=0); saut = np.abs(x[0] - x[-1]).max() / np.abs(d).std()
        print("%s  %.1f s  LUFS %.1f  crête %.1f  G/D %+.1f dB corr %.2f  saut fin->début %.1f x écart moyen, ech. ecretes %d" % (nom[:24], len(x) / fe, lufs(x, fe), 20 * np.log10(np.abs(x).max()), g[0] - g[1], c, saut, (np.abs(x) > .999).sum()))
        if n in (1, 3, 11, 12, 14, 19, 20): 
            q = int(1. * fe); print("   RMS/s", " ".join("%.0f" % (10 * np.log10((m[i:i + q] ** 2).mean() + 1e-12)) for i in range(0, len(m) - q // 2, q))); continue
        print("   bas :", pics(m, fe, 20, 700, 16)); print("   haut:", pics(m, fe, 700, 16000, 10))
        q = int(.5 * fe); R = np.array([10 * np.log10((m[i:i + q] ** 2).mean() + 1e-12) for i in range(0, len(m) - q + 1, q)]); print("   RMS par 0,5 s : %.1f à %.1f, ecart type %.1f ; début %.1f fin %.1f" % (R.min(), R.max(), R.std(), R[0], R[-1]))
