"""Pose les flancs de la planche B sur les rendus sans perspective (ortho_g, ortho_d). Hauteurs de la planche ramenées par G.hauteur. Les bords de la planche sont en bleu sur le rendu."""
import numpy as np
from PIL import Image, ImageFilter, ImageDraw
from scipy.ndimage import map_coordinates, gaussian_filter
A = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/gpu/marquages/"; D = "H:/TBM 980/TBM 960/TBM projet tempo/gpu/archive/GPU-Raystudio/01_Vues_4K/"
# calage de la planche : roues à s 303 et 1703, bas de la coque blanche h 681
CAL = {"g": ("02_Gauche.png", 1140.0, 2686.0, 1270.0, 1), "d": ("03_Droite.png", 2724.0, 1240.0, 1284.0, -1)}
for c, (n, xa, xr, yb, sg) in CAL.items():
    r = Image.open(A + "vues/ortho_%s.png" % c).convert("RGB"); W, H = r.size; p = 96 * 25.4 / W                    # mm par pixel du rendu
    X, Y = np.meshgrid(np.arange(W) + .5, np.arange(H) + .5); a = (X - W / 2) * p; s = (40 * 25.4 + a) if c == "g" else (40 * 25.4 - a); h = 29 * 25.4 - (Y - H / 2) * p; hp = np.where(h > 600, 600 + (h - 600) / .805, h)
    k = 1400 / abs(xr - xa); x = xa + (s - 303) * (xr - xa) / 1400; y = yb - (hp - 681) / k; src = np.asarray(Image.open(D + n).convert("RGB")).astype(float); print(c, "mm par pixel de la planche %.4f" % k)
    q = np.stack([map_coordinates(src[..., i], [y - .5, x - .5], order=1, mode="nearest") for i in range(3)], -1); g = gaussian_filter(q.mean(-1), 1.2); gy, gx = np.gradient(g); e = np.clip(np.hypot(gx, gy) / 14, 0, 1)[..., None]
    rr = np.asarray(r).astype(float); o = rr * (1 - e) + np.array([0, 150, 255.]) * e; Image.fromarray(o.clip(0, 255).astype(np.uint8)).save(A + "ref/pose_%s_bords.png" % c); Image.fromarray(((rr + q) / 2).clip(0, 255).astype(np.uint8)).save(A + "ref/pose_%s_moitie.png" % c); Image.fromarray(q.clip(0, 255).astype(np.uint8)).save(A + "ref/pose_%s_planche.png" % c)
