import sys
sys.path[:0] = ["H:/TBM 980/TBM 960/TBM projet tempo/collisions/outils"]
import numpy as np
from PIL import Image, ImageDraw
from vue import prof
from gltf_np import Modele
D = "H:/TBM 980/TBM 960/TBM projet tempo/avion/projet/model"
m = Modele(f"{D}/TBM960_FUSELAGE_LOD0.gltf"); P, N, noms = [], [], []
fam = {"PORTE_CABINE": 1, "PORTE_PILOTE": 2, "PORTE_SOUTE": 3, "ISSUE": 4}
for n, cle, ma, X, I in m.morceaux():
    a = m.ancetres(cle[0]); f = next((v for k, v in fam.items() if k in a), 0); P.append(X[I].reshape(-1, 9) / .0254); N.append(np.full(len(I), f))
P, N = np.concatenate(P), np.concatenate(N)
C = np.array([[200, 200, 200], [220, 60, 60], [60, 90, 220], [40, 160, 60], [200, 140, 20], [255, 255, 255]])
for vue, a0, a1 in (("gauche", -250, -70), ("droite", -250, -70)):
    W, H = 1800, 700; c = (0, 4, (a0 + a1) / 2); demi = 35; d, t = prof(P, vue, c, demi, W, H, True); f = np.where(t >= 0, N[t], 5); im = C[f].astype(float)
    g = np.zeros_like(d); q = np.where(np.isfinite(d), d, 0); g[:, 1:] = np.abs(np.diff(q, axis=1)); g[1:] = np.maximum(g[1:], np.abs(np.diff(q, axis=0))); im *= (1 - .7 * (g > .15))[..., None]; im = Image.fromarray(im.astype(np.uint8)); dr = ImageDraw.Draw(im); e = H / 2 / demi; s = -1 if vue == "gauche" else 1
    # vue de gauche : le nez est a gauche de l'image
    for v in range(-30, 40, 5): y = H / 2 - (v - c[1]) * e; dr.line([0, y, W, y], fill="#7a7" if v % 10 else "#070"); dr.text((2, y), str(v), fill="#070")
    for v in range(a0 - 10, a1 + 10, 5):
        x = W / 2 + s * (v - c[2]) * e; dr.line([x, 0, x, H], fill="#7a7" if v % 10 else "#070")
        if v % 10 == 0: dr.text((x + 1, 2), str(v), fill="#070")
    im.save(f"H:/TBM 980/TBM 960/TBM projet tempo/collisions/travail/portes_{vue}.png")
    for k, v in fam.items():
        M = f == v
        if M.sum() < 50: continue
        yy, xx = np.where(M); A = c[2] + s * (xx + .5 - W / 2) / e; Y = c[1] - (yy + .5 - H / 2) / e; print(vue, k, "a[%.1f,%.1f] y[%.1f,%.1f]" % (A.min(), A.max(), Y.min(), Y.max()))
        for y in np.arange(np.ceil(Y.min()), Y.max(), 4): q = np.abs(Y - y) < .1; print("   y=%.0f a[%.1f, %.1f]" % (y, A[q].min(), A[q].max()), end="")
        print()
