# -*- coding: utf-8 -*-
"""Toutes les raies d'un enregistrement (4 dernieres secondes). usage : raies.py fichier.wav [seuil dB] [nombre]"""
import sys, wave, numpy as np
w = wave.open(sys.argv[1]); n = w.getnframes(); sr = w.getframerate(); ch = w.getnchannels(); sw = w.getsampwidth()
x = (np.frombuffer(w.readframes(n), dtype={2: np.int16, 4: np.int32}[sw]).astype(float) / 2 ** (8 * sw - 1)).reshape(-1, ch).mean(1)
x = x[-min(len(x), 4 * sr):]; N = len(x); fen = np.hanning(N); P = np.abs(np.fft.rfft(x * fen)) ** 2 / (np.sum(fen ** 2) * N / 2) / 2
f = np.fft.rfftfreq(N, 1 / sr); seuil = float(sys.argv[2]) if len(sys.argv) > 2 else -75; nb = int(sys.argv[3]) if len(sys.argv) > 3 else 60
G = np.convolve(P, np.ones(9), "same"); L = []
for i in np.argsort(-G):
    if 10 * np.log10(G[i] + 1e-20) < seuil or len(L) >= nb: break
    if f[i] > 20 and all(abs(f[i] - a) > max(12, 0.004 * a) for a, _ in L): L.append((f[i], 10 * np.log10(G[i])))
print(" ; ".join("%.0f:%.0f" % (a, b) for a, b in sorted(L)))
