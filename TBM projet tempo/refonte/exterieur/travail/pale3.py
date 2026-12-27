from rendu import *
from cam import base, proj
from scipy.optimize import least_squares
import cale6
from PIL import ImageDraw
P = cale6.fix + [((.445 - .0217 * (2 + i), .250, -2.888), (335.3 + 44.75 * i, 776 + 1.0 * i)) for i in range(7)]; XP = np.array([c[0] for c in P]); UP = np.array([c[1] for c in P], float)
S = Scene(["HELICE"], FERME, q=512); g = np.array([("DETAIL" in q["noeud"]) for q in S.pieces])[S.M]; X = S.P[g]; c = np.unique(X.reshape(-1, 3).round(5), axis=0); az = np.degrees(np.arctan2(c[:, 1], c[:, 0])); r = np.hypot(c[:, 0], c[:, 1])
b = c[(np.abs(az - 13) < 25) & (r > .5)]; ab = np.radians(13); er = np.array([np.cos(ab), np.sin(ab), 0]); et = np.array([-np.sin(ab), np.cos(ab), 0]); s = b @ er; ch = b @ et; bout = b[s > s.max() - .06]
coin1 = bout[np.argmax(bout @ et)]; coin2 = bout[np.argmin(bout @ et)]; print("coins du bout", coin1.round(3), coin2.round(3), "corde projetee", (coin1 - coin2).round(3))
def rot(V, t): ca, sa = np.cos(t), np.sin(t); return np.c_[ca * V[:, 0] - sa * V[:, 1], sa * V[:, 0] + ca * V[:, 1], V[:, 2]]
U = Image.open(REF + "user_2.png").convert("RGB"); p0 = np.load(W + "cam2b.npy"); best = []
for ordre in ((0, 1), (1, 0)):
    cible = np.array([(164, 238.5), (178, 223)], float)[list(ordre)]
    f = lambda q: np.r_[(proj(q[:9], XP) - UP).ravel(), 3 * (proj(q[:9], rot(np.array([coin1, coin2]), q[9])) - cible).ravel(), q[5] * 100]
    s_ = least_squares(f, np.r_[p0, 0.15], x_scale=[.1, .1, .1, .1, .1, .05, 300, 200, 200, .1], max_nfev=2000); q = s_.x; print(ordre, "cout", round(s_.cost, 1), "oeil", q[:3].round(3), "angles", np.degrees(q[3:6]).round(1), "focale", q[6].round(0), "azimut pale", np.degrees(q[9]).round(1), "ecarts panneau max %.1f" % np.abs(proj(q[:9], XP) - UP).max(), "bout", np.abs(proj(q[:9], rot(np.array([coin1, coin2]), q[9])) - cible).max().round(1)); best.append((s_.cost, q))
q = min(best, key=lambda e: e[0])[1]; np.save("cam2c.npy", q); Y = rot(X.reshape(-1, 3), q[9]); u = proj(q[:9], Y).reshape(-1, 3, 2); im = Image.new("L", U.size); d = ImageDraw.Draw(im)
for e in u: d.polygon([tuple(z) for z in e], fill=1)
m = np.asarray(im) > 0; e = m ^ (np.roll(m, 1, 0) & np.roll(m, -1, 0) & np.roll(m, 1, 1) & np.roll(m, -1, 1) & m); a = np.asarray(U).copy(); a[e] = (255, 0, 0); Image.fromarray(a).crop((0, 120, 620, 420)).resize((1240, 600), Image.LANCZOS).save(W + "z_pale3.png")
