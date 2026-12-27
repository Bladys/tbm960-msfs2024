import runpy, sys, numpy as np, math
sys.argv = ["jp"]; Q = runpy.run_path("../travail/mesures/fente_haut.py", run_name="q"); tir, S = Q["tir"], Q["S"]
from PIL import Image
I = np.array(Image.open("C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/jp_DRO_010_pilote.png")); mg = (I[:, :, 0] == 255) & (I[:, :, 1] == 0) & (I[:, :, 2] == 255); yy, xx = np.nonzero(mg[355:385, 50:100]); yy += 355; xx += 50; print(len(xx), "px", xx.min(), xx.max(), yy.min(), yy.max())
V = np.concatenate([S[k][0] for k in S if k == "DRO_010" or k.startswith("DRO_010_FIXE")]) / 25.4; c = (V.min(0) + V.max(0)) / 2; t = float(np.linalg.norm(V.max(0) - V.min(0))); e = np.array([11.4, 25.2, -135.0]); d_ = e - c; L = np.linalg.norm(d_); o = c + d_ / L * min(L, max(6.0, 2.2 * t)); champ = 2 * math.degrees(math.atan(.62 * t / np.linalg.norm(o - c)))
f = (c - o) / np.linalg.norm(c - o); d = np.cross(f, [0, 0, 1.0]); d /= np.linalg.norm(d); u = np.cross(d, f); k = 210 / math.tan(math.radians(champ / 2)); print("oeil de la vue", o.round(2), "champ %.1f" % champ)
def ray(x, y): r = f + (x + .5 - 210) / k * d + (210 - y - .5) / k * u; return r / np.linalg.norm(r)
cx, cy = int(np.median(xx)), int(np.median(yy))
for dx, dy in ((0, 0), (0, -3), (0, -5), (0, 3), (0, 5), (-15, 0), (15, 0), (-8, 0), (8, 0)):
    r = tir(o, ray(cx + dx, cy + dy)); print((dx, dy), None if r is None else (r[0], np.round(r[1], 3)))
r = ray(cx, cy); print("rayon : passe a a = -115,27 en", (o + r * (-115.27 - o[2]) / r[2]).round(3), "; a = -115,0 en", (o + r * (-115.0 - o[2]) / r[2]).round(3), "; x = -23,6 en", (o + r * (-23.6 - o[0]) / r[0]).round(3))
