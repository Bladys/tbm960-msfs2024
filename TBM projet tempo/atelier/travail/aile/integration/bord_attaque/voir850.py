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

from PIL import ImageDraw
d = ImageDraw.Draw(im); xs = np.arange(35.0, 228.0, 2.0)
for fn, c in ((G.BOUDIN_B, (255, 0, 0)), (G.LEVRE_B, (0, 200, 255))):
    a = np.ravel(fn(xs)); q = proj(p, P3(xs, a)); print(fn, a[:3], a[-3:]); d.line([tuple(z) for z in q], fill=c, width=2)
for x, a, D, n in G.TRAPPES_RONDES:
    t = np.linspace(0, 2 * np.pi, 40); d.line([tuple(z) for z in proj(p, P3(x + D / 50.8 * np.cos(t), a + D / 50.8 * np.sin(t)))], fill=(255, 0, 255), width=2)
q = proj(p, P3([172.6, 170.4, 177.5], [-163.3, -162.9, -153.8]))
for z, c in zip(q, ((0, 255, 0), (255, 255, 0), (255, 128, 0))): d.ellipse([z[0] - 5, z[1] - 5, z[0] + 5, z[1] + 5], outline=c, width=2)
b = im.crop([int(v) for v in np.r_[g(0, 0), g(1860, 960)]]); b.resize((2000, int(2000 * b.size[1] / b.size[0])), Image.LANCZOS).save(U + "/ref/n850_lignes.jpg", quality=92)
