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


from PIL import ImageDraw, ImageEnhance
Z = np.load(U + "/aretes.npz"); np.save(U + "/cam850.npy", np.r_[p, CX, CY])
def vue(nom, x0, y0, w, h, k, L):
    b = im.crop((x0, y0, x0 + w, y0 + h)).resize((w * k, h * k), Image.LANCZOS); b = ImageEnhance.Contrast(b).enhance(1.5); c = b.copy(); d = ImageDraw.Draw(c)
    for n, coul, dec in L:
        V = Z[n + "_v"] + np.array(dec) + np.array([0, float(yb(np.median(Z[n + "_v"][:, 0]) + dec[0], np.median(Z[n + "_v"][:, 2]) + dec[2])[0] - yb(np.median(Z[n + "_v"][:, 0]), np.median(Z[n + "_v"][:, 2]))[0]), 0]); q = (proj(p, V) - [x0, y0]) * k
        for a, e in Z[n + "_e"]: d.line([tuple(q[a]), tuple(q[e])], fill=coul, width=1)
    o = Image.new("RGB", (w * k * 2 + 6, h * k)); o.paste(b, (0, 0)); o.paste(c, (w * k + 6, 0)); o.save(U + "/ref/" + nom, quality=93); print(nom, o.size)
vue("n850_pitot.jpg", 1185, 935, 80, 60, 11, [("EQ_PITOT_TUBE", (255, 60, 60), (0, 0, 0)), ("EQ_PITOT_MAT", (60, 255, 60), (0, 0, 0)), ("EQ_PITOT_EMBASE", (90, 160, 255), (0, 0, 0))])
vue("n850_ferrure_modele.jpg", 1300, 790, 110, 110, 8, [("EQ_AMARRAGE", (255, 60, 60), (0, 0, 0)), ("EQ_RADAR_QUEUE", (90, 160, 255), (0, 0, 0))])
vue("n850_event.jpg", 1455, 665, 110, 90, 8, [("EQ_MISE_A_L_AIR", (255, 60, 60), (0, 0, 0)), ("EQ_MISE_A_L_AIR_VIS", (60, 255, 60), (0, 0, 0))])
