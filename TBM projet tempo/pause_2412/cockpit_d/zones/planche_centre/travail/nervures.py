# -*- coding: utf-8 -*-
"""nervures.py : pas des nervures du plancher du logement, lu sur les photos (plancher redresse, puis autocorrelation et spectre le long de u)."""
import sys, numpy as np; sys.argv = ["x"]; sys.path[:0] = ["H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/planche_centre/src"]
import superpose as S
from PIL import Image
from scipy.ndimage import map_coordinates, gaussian_filter1d
Zr = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/planche_centre/travail/ref/"
U = np.arange(150, 400, .1); vues = []
for k, yb in (("A", -21.5), ("Q", -21.5), ("D", -21.5)):
    A = S.photo(k).mean(2); L = []
    for n in np.arange(-6, -200, -2.0):
        q = S.proj(S.CAM[k], S.H2P(S.pt("bandeau", -U / 25.4, np.full(len(U), yb), n))); ok = (q[:, 0] > 1) & (q[:, 0] < A.shape[1] - 2) & (q[:, 1] > 1) & (q[:, 1] < A.shape[0] - 2); l = np.where(ok, map_coordinates(A, [q[:, 1], q[:, 0]], order=1, mode="nearest"), np.nan); L.append(l)
    L = np.array(L); vues.append(np.nan_to_num(L, nan=0)); q = S.proj(S.CAM[k], S.H2P(S.pt("bandeau", -np.array([200, 201.]) / 25.4, np.full(2, yb), -40.))); print(k, "px par mm au plancher : %.2f" % np.linalg.norm(q[1] - q[0]))
    for n0 in range(0, len(L), 6):
        l = np.nanmean(L[n0:n0 + 3], 0); g = (U > 200) & (U < 370) & np.isfinite(l); x = l[g]
        if len(x) < 800: continue
        x = gaussian_filter1d(x, 3) - gaussian_filter1d(x, 60); F = np.abs(np.fft.rfft(x * np.hanning(len(x)), 32768)) ** 2; f = np.fft.rfftfreq(32768, .1); s = (f > 1 / 12) & (f < 1 / 3.5); i = np.argmax(F[s]); print("   n %5.0f : pas %.2f mm, part du spectre %.2f, contraste %.1f" % (-6 - 2 * n0, 1 / f[s][i], F[s][max(0, i - 40):i + 41].sum() / F[(f > 1 / 25)].sum(), x.std()))
H = max(v.shape[0] for v in vues); W = np.vstack([np.repeat(np.clip(v * (120 / max(v[v > 0].mean(), 1)), 0, 255), 4, 0) for v in vues]); Image.fromarray(W.astype(np.uint8)).resize((1500, W.shape[0]), Image.LANCZOS).save(Zr + "plancher.png"); print(W.shape)
