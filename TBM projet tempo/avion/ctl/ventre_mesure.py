"""Ecart, en pouces, entre le bord bas du fuselage arriere sur la photo et la silhouette du modele."""
import sys, os
B="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/"; os.chdir(B+"fuselage/pointage"); sys.path.insert(0, "."); sys.path.insert(0, B+"avion/src/fuselage")
import numpy as np, surface_fuselage as S, calque as K; print(S.__file__)
from PIL import Image
from scipy.ndimage import gaussian_filter1d
A = np.arange(-326, -363.01, -.5); th = np.linspace(np.radians(120), np.radians(240), 121)
G = np.stack([np.asarray(S.point(np.where(th > np.pi, th - 2 * np.pi, th), np.full(len(th), a), 0.0)) for a in A])
for ph in sys.argv[1:]:
    P = np.asarray(K.proj(ph, G.reshape(-1, 3))).reshape(len(A), len(th), 2); im = np.asarray(Image.open("photos/%s.jpg" % ph).convert("L"), float)
    xs = np.arange(int(P[..., 0].min()) + 3, int(P[..., 0].max()) - 3, 3); T = P.reshape(-1, 2); ech = float(np.linalg.norm(P[0, 60] - P[-1, 60]) / 37)
    R = []
    for x in xs:
        m = np.abs(T[:, 0] - x) < 2.0
        if m.sum() < 5: continue
        y0 = T[m, 1].max(); i = np.where(m)[0][T[m, 1].argmax()] // len(th); yy = np.arange(int(y0 - 1.0 * ech), int(y0 + 2.2 * ech)); c = gaussian_filter1d(im[yy, x], 1.0); g = np.abs(np.diff(c)); k = int(g.argmax()); R.append((A[i], (yy[k] + .5 - y0) / ech, g[k]))
    R = np.array(R); print(ph, "px/po %.2f" % ech)
    for a0 in range(-328, -364, -3):
        q = R[(R[:, 0] <= a0) & (R[:, 0] > a0 - 3) & (R[:, 2] > 6)]
        if len(q): print("   a %d..%d : bas de la photo a %.2f po sous le modele (mediane, %d colonnes, etendue %.2f..%.2f)" % (a0, a0 - 3, np.median(q[:, 1]), len(q), q[:, 1].min(), q[:, 1].max()))
