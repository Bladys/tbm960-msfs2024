import numpy as np
from PIL import Image
im = np.asarray(Image.open("../fuselage/recherche/trappes/ph/of_top.png").convert("L")).astype(float)
def b1(y, a, b, sens, n=3):
    """bord exterieur sous-pixel, moyenne sur 2n+1 lignes, en venant de l'exterieur"""
    v = []
    for yy in range(y - n, y + n + 1):
        r = im[yy, a:b] if sens > 0 else im[yy, a:b][::-1]; k = np.nonzero(r < 200)[0]
        if not len(k): continue
        i = k[0]
        if i == 0: continue
        t = (r[i - 1] - 200) / max(r[i - 1] - r[i], 1e-6); x = i - 1 + t; v.append(a + x if sens > 0 else b - 1 - x)
    return np.median(v) if v else np.nan
R = []
for y in list(range(84, 140, 8)) + list(range(238, 280, 6)) + list(range(420, 905, 25)) + list(range(1340, 2210, 50)) + [2490, 2500, 2510]:
    l = b1(y, 2150, 2362, 1); r = b1(y, 2364, 2580, -1); R.append((y, l, r)); print("%5d  %.1f %.1f  milieu %.2f  largeur %.2f in" % (y, l, r, (l + r) / 2, (r - l) / 5.781))
R = np.array(R); m = (R[:, 1] + R[:, 2]) / 2
q = R[:, 0] > 1400; p = np.polyfit(R[q, 0], m[q], 1); print("axe arriere : pente %.3f deg, au cone %.2f" % (np.degrees(np.arctan(p[0])), np.polyval(p, 84)))
for nom, a, b in (("cone", 80, 140), ("capot avant", 230, 285), ("capot", 420, 905)):
    q = (R[:, 0] > a) & (R[:, 0] < b); p2 = np.polyfit(R[q, 0], m[q], 1); print(nom, "pente %.2f deg" % np.degrees(np.arctan(p2[0])), "milieu", m[q].mean().round(2))
