# calage de la photo de dessous N850BN (vue de dessous de l'aile gauche) : plaques, purges, pointe de la queue du radar, puis bord bas du boudin et lèvre du volet détectés le long de la corde
import sys, json, os; sys.dont_write_bytecode = True
sys.path[:0] = ["C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile", "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun"]
import numpy as np, cotes_aile as G
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Rt
from scipy.ndimage import map_coordinates, gaussian_filter
from PIL import Image
U = os.path.dirname(os.path.abspath(__file__)); im = Image.open("H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/equipements/n850bn_left_wing_under.jpg").convert("RGB"); W, H = im.size; K = W / 1938; CX, CY = (1882 - 1484) * K, (1270 - 26) * K; print("photo", W, H)      # centre de la photo entière dans ce cadrage
yb = lambda x, a: np.asarray(G.y_bas(np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(a, float)))).ravel()
P3 = lambda x, a: np.stack([np.atleast_1d(np.asarray(x, float)), yb(x, a), np.atleast_1d(np.asarray(a, float))], 1)
g = lambda X, Y: np.array([(150 + X / 1.2) * K, (600 + Y / 1.2) * K])                # point lu sur n850_repere.jpg -> pixel de l'original
PTS = [("plaque 149.9", 149.9, -153.1, g(1216, 379)), ("plaque 124.9", 124.9, -153.6, g(1034, 491)), ("plaque 94.3", 94.3, -154.3, g(810, 630)), ("plaque 205.1", 205.1, -152.3, g(1621, 128)), ("purge ext", 83.0, -163.6, g(790, 714)), ("purge int", 32.25, -140.5, g(245, 841))]
Q3 = np.concatenate([P3(x, a) for _, x, a, _ in PTS]); Q2 = np.array([p for *_, p in PTS])
def proj(p, X): R = Rt.from_rotvec(p[:3]).as_matrix(); q = (X - p[3:6]) @ R.T; return np.stack([CX + p[6] * q[:, 0] / q[:, 2], CY + p[6] * q[:, 1] / q[:, 2]], 1)
c = json.load(open(U + "/cams.json"))["n850b"]; best = None
for f in (1500, 3000, 5000, 8000, 12000, 20000):
    d = np.linalg.norm(np.array(c["pos"]) - [120, -13, -150]); s = 14.2 / (c["f"] / d)      # 14.2 px/in environ sur l'original
    for D in (f / 14.2,):
        pos = np.array([120, -13, -150]) + (np.array(c["pos"]) - [120, -13, -150]) / d * D; p0 = np.r_[Rt.from_matrix(np.array(c["R"])).as_rotvec(), pos, f]
        r = least_squares(lambda p: (proj(p, Q3) - Q2).ravel(), p0, x_scale=np.r_[.01, .01, .01, 5, 5, 5, 100], max_nfev=400)
        if best is None or r.cost < best.cost: best = r
        print("   essai f %6.0f : cout %.1f -> f %.0f, distance %.0f in" % (f, r.cost, r.x[6], np.linalg.norm(r.x[3:6] - [120, -13, -150])))
p = best.x; print("points seuls : rms %.2f px ; pos %s f %.0f" % (np.sqrt(np.mean(best.fun ** 2)), np.round(p[3:6], 1), p[6]))
A = gaussian_filter(np.asarray(im.convert("L"), float), 1.0)
def lignes(p, demi=26):
    L = []
    for nom, f, sens in (("boudin", G.BOUDIN_B, 1), ("levre", G.LEVRE_B, 0)):
        for x in np.r_[np.arange(100, 142, 3.0), np.arange(152, 166, 2.0)] if nom == "boudin" else np.r_[np.arange(119, 165, 3.0)]:
            a = float(np.ravel(f(np.array([x])))[0]); X = P3([x, x, x + 1.0], [a, a - 1.0, float(np.ravel(f(np.array([x + 1.0])))[0])]); q = proj(p, X); t = q[2] - q[0]; t /= np.linalg.norm(t); n = np.array([-t[1], t[0]]); n *= np.sign(n @ (q[1] - q[0])); s = np.arange(-demi, demi + .01, .5); Z = q[0] + s[:, None] * n
            if (Z < 2).any() or (Z[:, 0] > W - 3).any() or (Z[:, 1] > H - 3).any(): continue
            v = np.mean([map_coordinates(A, [Z[:, 1] + k * t[1], Z[:, 0] + k * t[0]], order=1) for k in range(-4, 5)], 0); d = np.gradient(v)
            i = int(np.argmax(d)) if sens else int(np.argmin(v))
            if (sens and d[i] < 2) or (not sens and v[i] > np.median(v) - 12): continue
            L.append((nom, x, a, s[i], n))
    return L
for tour in range(6):
    L = lignes(p, 40 if tour == 0 else 22 if tour < 3 else 12); X = np.concatenate([P3(x, a) for _, x, a, *_ in L]); T = proj(p, X) + np.array([s * n for *_, s, n in L]); N = np.array([n for *_, n in L])
    r = least_squares(lambda q: np.r_[(proj(q, Q3) - Q2).ravel(), .7 * ((proj(q, X) - T) * N).sum(1)], p, loss="soft_l1", f_scale=2.0, x_scale=np.r_[.01, .01, .01, 5, 5, 5, 100], max_nfev=300); p = r.x
e = proj(p, Q3) - Q2; el = ((proj(p, X) - T) * N).sum(1); print("points + lignes : rms points %.2f px, rms lignes %.2f px (%d) ; pos %s f %.0f" % (np.sqrt(np.mean(e ** 2)), np.sqrt(np.mean(el ** 2)), len(el), np.round(p[3:6], 1), p[6]))
for (n, x, a, _), k in zip(PTS, e): print("   %-13s ecart %+.1f %+.1f px" % (n, *k))
for nom in ("boudin", "levre"): k = np.array([l[0] == nom for l in L]); print("   ligne %s : %d points, moyenne %+.2f, max %.2f px" % (nom, k.sum(), el[k].mean() if k.any() else 0, np.abs(el[k]).max() if k.any() else 0))
np.save(U + "/cale850.npy", p); j = proj(p, P3([140.0, 141.0, 140.0], [-160.0, -160.0, -161.0])); print("   echelle : %.1f px/in en envergure, %.1f px/in en corde" % (np.linalg.norm(j[1] - j[0]), np.linalg.norm(j[2] - j[0])))
def inverse(P2):                                                                # point de la photo -> (x, a) sur l'intrados
    r = least_squares(lambda q: (proj(p, P3([q[0]], [q[1]])) - P2).ravel(), [160.0, -158.0]); return r.x
for n, X, Y in (("ferrure", 1452, 325), ("pointe de la queue", 1437, 262), ("plaque 149.9", 1216, 379)): print("   %-20s -> x %.2f a %.2f" % (n, *inverse(g(X, Y))))
b = im.crop([int(v) for v in np.r_[g(1330, 200), g(1560, 400)]]); print("zoom", b.size); q = b.resize((b.size[0] * 4, b.size[1] * 4), Image.LANCZOS); q.save(U + "/ref/n850_ferrure.png")
