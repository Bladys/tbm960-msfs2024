# -*- coding: utf-8 -*-
import sys, os, json
import numpy as np
from PIL import Image, ImageDraw
T = "H:/TBM 980/TBM 960/TBM projet tempo"; TR = T + "/cockpit_d/cabine/travail/"; I = T + "/cockpit_d/cabine/images/"; D = sys.argv[1]; L = json.load(open(os.path.join(D, "contours.json")))
def proj(q, P):
    q = np.array(q, float); P = np.asarray(P, float); r = q[3:6]; t = np.linalg.norm(r); k = r / max(t, 1e-12); K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]]); R = np.eye(3) + np.sin(t) * K + (1 - np.cos(t)) * K @ K; R = R @ np.diag([-1, -1, 1.0])
    C = (R @ (P - q[:3]).T).T; z = C[:, 2]; x, y = C[:, 0] / z, C[:, 1] / z; r2 = x * x + y * y; d = 1 + q[9] * r2 + q[10] * r2 * r2 if len(q) > 10 else 1; return np.stack([q[6] * x * d + q[7], q[6] * y * d + q[8]], 1), z
for nom, fich, cle, photo, taille, cadre in eval(sys.argv[2]):
    q = json.load(open(TR + fich, encoding="utf-8")); q = q[cle] if cle else q; q = q["p"] if isinstance(q, dict) and "p" in q else q; im = Image.open(I + photo).convert("RGB"); s = im.width / taille; x0, y0, x1, y1 = cadre; k = 1800 / (x1 - x0); im = im.crop((round(x0 * s), round(y0 * s), round(x1 * s), round(y1 * s))).resize((1800, round((y1 - y0) * k)), Image.LANCZOS); d = ImageDraw.Draw(im)
    for l in L:
        X, z = proj(q, l["P"])
        for a, b, za, zb in zip(X[:-1], X[1:], z[:-1], z[1:]):
            if za > 1 and zb > 1 and max(abs(a).max(), abs(b).max()) < 5e4: d.line([((a[0] - x0) * k, (a[1] - y0) * k), ((b[0] - x0) * k, (b[1] - y0) * k)], fill=tuple(l["coul"]), width=2)
    im.save(os.path.join(D, "proj_%s.jpg" % nom), quality=90); print(nom, im.size)
