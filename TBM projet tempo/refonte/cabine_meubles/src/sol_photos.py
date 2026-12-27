# -*- coding: utf-8 -*-
"""redresse le plancher (y = -15.6) vu sur une photo calee : image vue de dessus, x en abscisse (gauche de l'avion a gauche), a (nez en haut) ; 12 px par pouce"""
import sys, os, json, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps
from math import sin, cos
from scipy import ndimage as ND
T = "H:/TBM 980/TBM 960/TBM projet tempo"; TR = T + "/cockpit_d/cabine/travail/"; I = T + "/cockpit_d/cabine/images/"; O = T + "/refonte/cabine_meubles/images/sol/"; os.makedirs(O, exist_ok=True)
def cam(f, n=None):
    q = json.load(open(TR + f, encoding="utf-8")); q = q[n] if n else q; q = q["p"] if isinstance(q, dict) and "p" in q else q; r = np.array(q[3:6], float); t = np.linalg.norm(r); k = r / max(t, 1e-12); K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]]); R = np.eye(3) + sin(t) * K + (1 - cos(t)) * K @ K; return np.array(q[:3]), R @ np.diag([-1, -1, 1.0]), q[6:]
def proj(C, P):
    c, R, i = C; q = (P - c) @ R.T; z = q[..., 2]; x, y = q[..., 0] / z, q[..., 1] / z; r2 = x * x + y * y; d = 1 + i[3] * r2 + i[4] * r2 * r2; return np.stack([i[0] * x * d + i[1], i[0] * y * d + i[2]], -1), z
VUES = dict(p04=("04_n960mr_vers_avant.jpg", ("mr_cam.json", "M1"), (1000, 667)), p05=("05_n960mr_vers_arriere.jpg", ("mr_cam.json", "M2"), (1000, 667)), p06=("06_n960mr_table_oblique.jpg", ("mr_cam.json", "M3"), (1000, 667)), p07=("07_n960mr_table_face.jpg", ("mr_cam.json", "M4"), (1000, 667)),
            p21=("21_guide_london.jpg", ("g11_cam.json", None), (1524, 854)), p22=("22_guide_atacama.jpg", ("g11_cam.json", None), (1524, 854)), p23=("23_guide_oslo.jpg", ("g11_cam.json", None), (1524, 854)), p01=("01_fhahf_vers_avant.jpg", ("cabine_cam.json", "EB237653"), None), p02=("02_fhahf_paroi_droite.jpg", ("cabine_cam.json", "EB237652"), (6720, 4480)))
YP = -15.6; K = 12; X0, X1, A0, A1 = 21, -21, -152, -246
if __name__ == "__main__":
    for v in (sys.argv[1].split(",") if len(sys.argv) > 1 else VUES):
        f, c, t = VUES[v]; im = Image.open(I + f).convert("RGB"); W, H = im.size; C = cam(*c); t = t or ((4480, 6720) if H > W else (6720, 4480)); k = W / t[0]; print(v, im.size, t, "camera", np.round(C[0], 1))
        nx, na = int((X0 - X1) * K), int((A0 - A1) * K); xx, aa = np.meshgrid(X0 - (np.arange(nx) + .5) / K, A0 - (np.arange(na) + .5) / K); P = np.stack([xx, np.full_like(xx, YP), aa], -1); p, z = proj(C, P); p = p * k; a = np.asarray(im, np.float32); S = np.stack([ND.map_coordinates(a[..., i], [p[..., 1] - .5, p[..., 0] - .5], order=1, cval=0) for i in range(3)], -1); ok = (z > 0) & (p[..., 0] > 0) & (p[..., 0] < W) & (p[..., 1] > 0) & (p[..., 1] < H); S[~ok] = 0
        g = S[ok]; lo, hi = np.percentile(g, 2), np.percentile(g, 98); S = np.clip((S - lo) / max(hi - lo, 1), 0, 1) ** .6 * 255; S[~ok] = 0; J = Image.fromarray(S.astype(np.uint8)); d = ImageDraw.Draw(J)
        for x in (-15.15, -5.05, 5.05, 15.15): d.line([((X0 - x) * K, 0), ((X0 - x) * K, 14)], fill=(255, 60, 60), width=2); d.line([((X0 - x) * K, na - 14), ((X0 - x) * K, na)], fill=(255, 60, 60), width=2)
        for s in range(-160, -246, -10): d.line([(0, (A0 - s) * K), (10, (A0 - s) * K)], fill=(80, 220, 80), width=2); d.text((12, (A0 - s) * K - 6), str(s), fill=(80, 220, 80))
        J.save(O + v + "_dessus.png")
        # repere sur la photo
        Q = im.copy(); d = ImageDraw.Draw(Q)
        for x, col in ((-15.15, (255, 80, 80)), (-5.05, (255, 200, 60)), (5.05, (255, 200, 60)), (15.15, (255, 80, 80))):
            p, z = proj(C, np.array([[x, YP, s] for s in np.arange(A0, A1, -1.0)])); p = p * k; q = [tuple(u) for u, w in zip(p, z) if w > 2]
            if len(q) > 1: d.line(q, fill=col, width=max(1, W // 900))
        Q.save(O + v + "_repere.jpg", quality=92)
