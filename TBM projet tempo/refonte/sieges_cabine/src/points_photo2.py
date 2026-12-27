# -*- coding: utf-8 -*-
import numpy as np
from PIL import Image
from scipy import ndimage as nd
T = "H:/TBM 980/TBM 960/TBM projet tempo/"; A = np.asarray(Image.open(T + "refonte/sieges_cabine/images/vrai_siege_couture.png").convert("RGB")).astype(float) / 255; G = A @ [.3, .4, .3]; H = G - nd.gaussian_filter(G, 5)
def couture(nom, P, demi=4, kmin=4, kmax=24):
    P = np.array(P, float); xs = np.arange(P[0, 0], P[-1, 0]); y0 = np.interp(xs, P[:, 0], P[:, 1]); M = nd.gaussian_filter1d(nd.maximum_filter1d(H, 9, axis=1), 2, axis=1); ys = []
    for x, yb in zip(xs, y0): Y = np.arange(int(yb) - demi, int(yb) + demi + 1); ys.append(Y[np.argmax(M[Y, int(x)])])
    ys = nd.gaussian_filter1d(nd.median_filter(np.array(ys, float), 21), 5); d = np.r_[0, np.cumsum(np.hypot(np.diff(xs), np.diff(ys)))]; s = np.arange(0, d[-1], .25); X, Y = np.interp(s, d, xs), np.interp(s, d, ys)
    p = np.max([nd.map_coordinates(G, [Y + k, X], order=1) for k in (-1, -.5, 0, .5, 1)], axis=0); p = p - nd.gaussian_filter1d(p, 40); ac = np.correlate(p, p, "full")[len(p) - 1:]; ac /= ac[0]; a, b = kmin * 4, kmax * 4; k = a + np.argmax(ac[a:b]); print(nom, "longueur %.0f px, pas %.2f px, r %.2f" % (s[-1], k * .25, ac[k]), " autres sommets :", [(i * .25, round(ac[i], 2)) for i in range(a, b) if ac[i] == ac[max(0, i - 6):i + 7].max() and ac[i] > .15][:6])
couture("ligne du haut, au soleil", [(330, 121), (430, 125), (560, 142), (680, 166)]); couture("ligne du bas, au soleil", [(330, 146), (430, 153), (560, 170), (660, 188)]); couture("ligne du haut, a l'ombre", [(120, 124), (200, 117), (320, 120)]); couture("ligne du bas, a l'ombre", [(110, 150), (200, 144), (320, 146)])
# largeur du ruban rouge et ecart entre les deux lignes de points, a x = 450
for x in (400, 450, 500, 550):
    c = A[95:200, x - 2:x + 3].mean(1); r = c[:, 0] - c[:, 1:].mean(1); y = np.arange(95, 200)[r > .5 * r.max()]; h = G[95:200, x - 6:x + 7].max(1); print("x", x, "ruban rouge de y", y.min(), "a", y.max())
