"""cale_photo.py : retrouve l'oeil d'une vraie photo a partir de points de notre modele, puis rend notre avion sous le meme angle"""
import numpy as np
from scipy.optimize import least_squares
from cam import base, proj
def cale(P3, P2, W, H, depart, yaw0, fs=(4000, 8000, 14000), centre_libre=False, robuste=True):
    X, U = np.array(P3, float), np.array(P2, float); best = None
    for f in fs:
        for dy in (-.4, 0, .4):
            for dp in (-.15, .1):
                p0 = np.r_[depart, yaw0 + dy, dp, 0, f]
                def r(p): q = np.r_[p[:7], W / 2, H / 2]; d = (proj(q, X) - U).ravel(); return np.r_[d, p[5] * 300]
                try: s = least_squares(r, p0, x_scale=[1, 1, 1, .1, .1, .05, 2000], loss="soft_l1" if robuste else "linear", f_scale=15, max_nfev=3000)
                except Exception as e: continue
                if best is None or s.cost < best.cost: best = s
    p = np.r_[best.x[:7], W / 2, H / 2]; d = proj(p, X) - U; print("oeil", p[:3].round(2), "angles", np.degrees(p[3:6]).round(1), "focale %.0f px" % p[6], "ecarts (px)", np.abs(d).max(1).round(0).astype(int).tolist()); return p
def vue(S, p, W, H, x0, y0, x1, y1, L, fichier, **k):
    """rend le cadre (x0,y0,x1,y1) de la photo : la camera est decentree, on rend une image plus grande centree puis on coupe"""
    from rendu import rend, camera
    a, r, h = base(p); cx, cy, f = p[7], p[8], p[6]; ech = L / (x1 - x0); xm, ym = (x0 + x1) / 2, (y0 + y1) / 2; d = a + r * (xm - cx) / f - h * (ym - cy) / f; dn = d / np.linalg.norm(d)
    # rotation de la camera vers le centre du cadre : petite difference de perspective, corrigee par homographie
    r2 = r - dn * (r @ dn); r2 /= np.linalg.norm(r2); h2 = np.cross(r2, dn); co = np.array([(x, y) for x in (x0, x1) for y in (y0, y1)], float); v = a + r * ((co[:, 0] - cx) / f)[:, None] - h * ((co[:, 1] - cy) / f)[:, None]; z = v @ dn; u2, v2 = (v @ r2) / z, (v @ h2) / z; tx, ty = np.abs(u2).max() * 1.01, np.abs(v2).max() * 1.01; M = int(L * 1.15); N = int(M * ty / tx); im, Q, Z = rend(S, camera(p[:3], dn, r2, ty), M, N, None, **k); Hh = int(L * (y1 - y0) / (x1 - x0)); q = [((u + tx) / (2 * tx) * M, (ty - w) / (2 * ty) * N) for u, w in zip(u2, v2)]   # coins : (x0,y0) (x0,y1) (x1,y0) (x1,y1)
    A, B = [], []
    for (X, Y), (xs, ys) in zip([(0, 0), (0, Hh), (L, 0), (L, Hh)], q): A += [[X, Y, 1, 0, 0, 0, -xs * X, -xs * Y], [0, 0, 0, X, Y, 1, -ys * X, -ys * Y]]; B += [xs, ys]
    from PIL import Image
    o = im.transform((L, Hh), Image.PERSPECTIVE, np.linalg.solve(np.array(A), np.array(B)).tolist(), Image.BICUBIC); o.save(fichier); return o
