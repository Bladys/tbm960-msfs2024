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

CL = {"ferrure": np.array([1258.3 + 403 / 4, 766.7 + 419 / 4]), "ferrure av": np.array([1258.3 + 382 / 4, 766.7 + 408 / 4]), "ferrure ar": np.array([1258.3 + 428 / 4, 766.7 + 430 / 4]), "bout de la queue": np.array([1258.3 + 361 / 4, 766.7 + 190 / 4]), "pitot embase": g(1290, 440), "event av": g(1610, 119), "event ar": g(1645, 134)}
def inv(p, q): r = least_squares(lambda z: (proj(p, P3([z[0]], [z[1]])) - q).ravel(), [165.0, -158.0], x_scale=1.0); return r.x
def lig(p, nom, q):                                                         # ecart en corde (in) entre la ligne du modele et la photo pres de x
    return None
print("A. plaques et purges seules"); [print("   %-18s x %.2f a %.2f" % (n, *inv(p, q))) for n, q in CL.items()]
# B : on ajoute le bout de la queue du radar, dont la place dans le modele est calee sur F-HEGM et EBACE
class Z: X, A = 177.9, -153.8
for nom, ajout in (("B. plus le bout de la queue", [(Z.X, Z.A, CL["bout de la queue"])]),):
    X = np.concatenate([Q3] + [P3(x, a) for x, a, _ in ajout]); T = np.concatenate([Q2] + [q[None] for *_, q in ajout]); r = least_squares(lambda q: (proj(q, X) - T).ravel(), p, x_scale=np.r_[.01, .01, .01, 5, 5, 5, 100], max_nfev=400); e = proj(r.x, X) - T
    print(nom, "rms %.2f px" % np.sqrt(np.mean(e ** 2)), "ecart au bout de la queue", np.round(e[-1], 1)); [print("   %-18s x %.2f a %.2f" % (n, *inv(r.x, q))) for n, q in CL.items()]
j = proj(p, P3([172.0, 173.0, 172.0], [-163.0, -163.0, -164.0])); J = np.stack([j[1] - j[0], j[2] - j[0]], 1); print("px par pouce : envergure", np.round(J[:, 0], 2), "corde vers l'arriere", np.round(J[:, 1], 2)); d = np.linalg.solve(J, CL["ferrure"] - CL["bout de la queue"]); print("ferrure relativement au bout de la queue : dx %.2f, vers l'arriere %.2f" % tuple(d))
a = float(np.ravel(G.LEVRE_B(np.array([172.0])))[0]); q0 = proj(p, P3([172.0], [a]))[0]; print("levre du modele a x 172 :", round(a, 2), "; dans la photo la ligne noire coupe la corde de la ferrure", round(113.8 / 4 / np.linalg.norm(J[:, 1]), 2), "in derriere la ferrure")
