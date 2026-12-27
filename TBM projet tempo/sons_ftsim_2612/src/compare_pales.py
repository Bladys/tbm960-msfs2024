# -*- coding: utf-8 -*-
"""Pleine puissance à 1 925 tr/min : raies des pistes (trois pales) puis raies à cinq pales, dedans, puis dehors. 4 x 5 s."""
import wave
from matiere import *
from commun import lire_wav
from scipy.signal import find_peaks
B = os.path.join(ICI, ".."); Z = []
for v in ("i_pui", "e_pui"):
    for d in ("sortie_trois_pales", "sortie"):
        x = np.column_stack([lire_wav(B + "/%s/wav/f_%s.wav" % (d, v + q))[1] for q in (("_g", "_d") if v[0] == "i" else ("", ""))]).astype(float); y = varie(x, np.full(5 * FE, 1925 / 1893.5)); m = y.sum(1); X = np.abs(np.fft.rfft(m * np.hanning(len(m)))); f = np.fft.rfftfreq(len(m), 1 / FE); j = f < 700; p, _ = find_peaks(X[j], distance=100, height=X[j].max() / 40); print(v, d, "raies", [round(float(f[k]), 1) for k in p])
        q = FE // 10; e = np.ones(len(y)); e[:q] = np.linspace(0, 1, q); e[-q:] = np.linspace(1, 0, q); Z += [y * e[:, None] * .1 / np.sqrt((y ** 2).mean()), np.zeros((FE // 4, 2))]
z = np.vstack(Z); z *= min(1, .85 / np.abs(z).max()); w = wave.open(B + "/ecoute/comparaison_3_puis_5_pales.wav", "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(FE); w.writeframes((z * 32767).astype("<i2").tobytes()); w.close()
