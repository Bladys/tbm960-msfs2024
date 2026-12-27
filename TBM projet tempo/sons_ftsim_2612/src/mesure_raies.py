# -*- coding: utf-8 -*-
"""Passage de pales au fil du temps (somme d'harmoniques), ordre 1P (nombre de pales), spectrogrammes."""
import os, sys
import numpy as np
from PIL import Image, ImageDraw
from scipy.signal import stft
from mesure_pistes import lire, ICI
def suit(m, fe, larg=1.0, pas=.5, bas=20., haut=120., K=5):
    n = int(larg * fe); F = np.arange(bas, haut, .1); R = []
    for i in range(0, len(m) - n + 1, int(pas * fe)):
        X = np.abs(np.fft.rfft(m[i:i + n] * np.hanning(n), 8 * n)); f = np.fft.rfftfreq(8 * n, 1 / fe); L = 20 * np.log10(X + 1e-9); j = f < 800; f, L = f[j], L[j]
        from scipy.ndimage import median_filter
        fond = median_filter(L, int(25 / f[1])); D = np.clip(L - fond, 0, 30); s = sum(np.interp(F * k, f, D) / (1 + .25 * (k - 1)) for k in range(1, K + 1)); a = np.argmax(s); R.append((round((i + n / 2) / fe, 1), round(float(F[a]), 1), round(float(s[a]))))
    return R
if __name__ == "__main__":
    P = {}
    for n in range(1, 21):
        nom, fe, x = lire(n); m = x.mean(1); P[n] = (nom, fe, m)
        r = suit(m, fe, pas=1. if len(m) / fe > 10 else .5); print("%02d" % n, " ".join("%.1f:%.1f(%d)" % q for q in r))
    print("\nordres 1P : niveau au-dessus du fond local, pour B = 3, 4, 5")
    for n, f0 in ((15, 55.2), (16, 55.6), (4, 54.5), (5, 55.1), (7, 78.8), (17, 78.9), (18, 94.6), (9, 94.6), (8, 94.1)):
        nom, fe, m = P[n]; N = len(m); X = np.abs(np.fft.rfft(m * np.hanning(N), 8 * N)); f = np.fft.rfftfreq(8 * N, 1 / fe); L = 20 * np.log10(X + 1e-12)
        j = (f > f0 * .98) & (f < f0 * 1.02); f0 = f[j][np.argmax(X[j])]; s = "%02d f0 %.2f Hz " % (n, f0)
        for B in (2, 3, 4, 5):
            v = []
            for k in range(1, 2 * B):
                if k % B: q = np.abs(f - k * f0 / B); v.append(L[q < .25].max() - np.median(L[(q < 6) & (q > .8)]))
            s += "  B=%d: %s" % (B, " ".join("%.0f" % a for a in v))
        print(s)
    toile = Image.new("RGB", (1640, 1500), "white"); d = ImageDraw.Draw(toile); G = np.geomspace(30, 12000, 270)
    for n in P:
        nom, fe, m = P[n]; f, t, Z = stft(m, fe, nperseg=8192, noverlap=6144); L = 20 * np.log10(np.abs(Z) + 1e-9); i = np.clip(np.searchsorted(f, G), 0, len(f) - 1)
        V = np.clip((L[i][::-1] - L.max() + 80) / 80, 0, 1); V = V[:, np.linspace(0, V.shape[1] - 1, 380).astype(int)]
        X, Y = ((n - 1) % 4) * 410 + 25, ((n - 1) // 4) * 300 + 18; toile.paste(Image.fromarray((np.stack([V, V ** 2, 1 - V], -1) * 255 * (V > 0)[..., None]).astype("uint8")), (X, Y)); d.text((X, Y - 14), nom[:30], fill="black")
        for h in (50, 100, 500, 1000, 5000): y = Y + 269 - int(269 * np.log(h / 30) / np.log(400)); d.text((X - 24, y - 5), str(h), fill="black"); d.line((X - 3, y, X, y), fill="black")
    toile.save(os.path.join(ICI, "..", "mesures", "spectrogrammes.png"))
