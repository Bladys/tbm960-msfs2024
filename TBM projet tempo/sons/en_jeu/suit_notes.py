# -*- coding: utf-8 -*-
"""Présence de chaque note au fil du temps. usage : suit_notes.py son.wav variables.txt [pas]"""
import sys, wave, numpy as np
A = {500:"toujours",1270:"variable",1340:"Propeller",1460:"Combustion",1580:"JetWhine",1700:"NonComb",2060:"etat arret",2180:"etat demar",2300:"etat marche"}
w = wave.open(sys.argv[1]); n = w.getnframes(); sr = w.getframerate(); ch = w.getnchannels(); sw = w.getsampwidth()
x = (np.frombuffer(w.readframes(n), dtype={2: np.int16, 4: np.int32}[sw]).astype(float) / 2 ** (8 * sw - 1)).reshape(-1, ch).mean(1)
V = [l.split() for l in open(sys.argv[2]) if len(l.split()) >= 7]; T = np.array([[float(a.replace(",", ".")) for a in l[:7]] for l in V])
pas = float(sys.argv[3]) if len(sys.argv) > 3 else 0.5; N = int(0.25 * sr); fen = np.hanning(N)
print("  t   " + " ".join("%10s" % v for v in A.values()) + "    Ng    Np  comb dem bou")
avant = None
for i in range(0, len(x) - N, int(pas * sr)):
    P = np.abs(np.fft.rfft(x[i:i + N] * fen)) ** 2 / (np.sum(fen ** 2) * N / 2) / 2; f = np.fft.rfftfreq(N, 1 / sr); L = []
    for a in A:
        k = np.abs(f - a * 0.9988) < 14; L.append(10 * np.log10(np.sum(P[k]) + 1e-12))
    t = (i + N / 2) / sr; j = np.argmin(np.abs(T[:, 0] / 1000 - t)); etat = tuple(v > -65 for v in L)
    if etat != avant or i % int(5 * sr) < int(pas * sr):
        print("%5.1f " % t + " ".join("%10s" % ("%.0f" % v if v > -65 else ".") for v in L) + " %6.1f %5.0f %3d %3d %3d" % tuple(T[j, 1:6]))
    avant = etat
