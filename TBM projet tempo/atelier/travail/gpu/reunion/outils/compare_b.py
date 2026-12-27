"""compare_b.py <dossier de rendus> [vue ...] : la planche B (vues 4K) est ramenee dans le repere du modele (hauteurs reduites comme G.hauteur), puis placee a cote du rendu sans perspective, et ses contours sont poses sur le rendu.
rendus attendus : G, D (centre 0,29,-40 large 98), AVX et ARX (centre 0,32,0 large 82), DSX (centre 0,40,-41 large 60 ratio 1.55)"""
import sys, os, numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import map_coordinates, gaussian_filter
D = "H:/TBM 980/TBM 960/TBM projet tempo/gpu/archive/GPU-Raystudio/01_Vues_4K/"; O = sys.argv[1]; V = sys.argv[2:] or "G D AVX ARX DSX".split(); IN = 25.4
# vue : fichier, boite 4K (x, y), px 4K par px de planche, origine planche, mm par px de planche, pixel de planche ou u = 0 et v = 0 (u = abscisse a l'image en mm, v = hauteur), sens de u
CAL = dict(G=("02_Gauche", 649, 100, 6.30, 270, 151, 5.726, 296.0, 455.5), D=("03_Droite", 728, 100, 6.30, 681, 150, 5.943, 997.8, 452.5), AVX=("01_Avant", 1265, 100, 6.10, 44, 136, 5.726, 150.6, 449.5), ARX=("04_Arriere", 1291, 100, 6.05, 1080, 133, 5.726, 1187.0, 451.6), DSX=("05_Dessus", 1464, 100, 4.60, 1292, 9, 5.95, 1391.0, 0))
RND = dict(G=(98, 29 * IN), D=(98, 29 * IN), AVX=(82, 32 * IN), ARX=(82, 32 * IN), DSX=(60, 0))
def contours(q, s=1.2, k=14.): g = gaussian_filter(q.mean(-1), s); gy, gx = np.gradient(g); return np.clip(np.hypot(gx, gy) / k, 0, 1)[..., None]
for v in V:
    f = "%s/%s.png" % (O, v)
    if not os.path.exists(f): print("manque", f); continue
    r = np.asarray(Image.open(f).convert("RGB")).astype(float); H, W = r.shape[:2]; n, bx, by, k, ox, oy, e, x0, y0 = CAL[v]; large, hc = RND[v]; p = large * IN / W; X, Y = np.meshgrid(np.arange(W) + .5, np.arange(H) + .5); u = (X - W / 2) * p; h = hc - (Y - H / 2) * p; hp = np.where(h > 600, 600 + (h - 600) / .805, h)
    if v == "G": xp, yp = 296 + (u + 40 * IN) / e, y0 - hp / e                      # s vers la droite
    elif v == "D": s = 40 * IN - u; xp, yp = x0 + (303 - s) / e, y0 - hp / e
    elif v in ("AVX", "ARX"): xp, yp = x0 + u / e, y0 - hp / e
    else: s = 41 * IN - (H / 2 - Y) * p * -1 if 0 else 41 * IN - (H / 2 - Y) * p; xp = x0 + u / e; yp = 386.0 - s / e  # vue de dessus : l'arriere en haut
    if v == "DSX": s = 41 * IN + (H / 2 - Y) * p; yp = 371.0 - s / e
    x4 = bx + (xp - ox) * k; y4 = by + (yp - oy) * k; src = np.asarray(Image.open(D + n + ".png").convert("RGB")).astype(float); q = np.stack([map_coordinates(src[..., i], [y4 - .5, x4 - .5], order=1, mode="constant", cval=255) for i in range(3)], -1)
    c = contours(q, 1.2, 14); o = r * (1 - c) + np.array([255, 0, 255.]) * c; m = np.asarray(Image.fromarray(q.clip(0, 255).astype(np.uint8)))
    I = [m, r.clip(0, 255).astype(np.uint8), o.clip(0, 255).astype(np.uint8)]; S = Image.fromarray(np.concatenate(I, 1 if H > W else 0)); S.save("%s/cmp_%s.png" % (O, v)); print("cmp", v, S.size)
