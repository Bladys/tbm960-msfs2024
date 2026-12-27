import sys, json, time; sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/ailerons2/outils")
import numpy as np
from mes_fen import M, T, U, PH, proj, densifie, FIC
from cale_fen import X3, rayons, courbe_lisse, resume
from ray_fen import cercle_local
from scipy.interpolate import CubicSpline
from scipy.optimize import least_squares
from scipy.spatial import cKDTree
R = json.load(open(U + "outils/fen_releve.json")); C0 = np.array(R["C"]); n0 = len(C0)
def courbe_P(p, n=300):
    K = p.reshape(-1, 2); X = X3(K); l = np.linalg.norm(np.roll(X, -1, 0) - X, axis=1); s = np.r_[0, np.cumsum(l)]; cs = CubicSpline(s, np.vstack([K, K[:1]]), bc_type="periodic"); return cs(np.arange(n) * s[-1] / n)
def dist_sig(P2, Y):
    """distance signee (px) des points photo Y a la courbe projetee P2 (fermee)"""
    A, B = P2, np.roll(P2, -1, 0); D = B - A; l2 = (D ** 2).sum(1); t = np.clip(((Y[:, None] - A) * D).sum(2) / l2, 0, 1); Q = A + t[..., None] * D; d = np.linalg.norm(Y[:, None] - Q, axis=2); j = d.argmin(1); c = D[j, 0] * (Y[:, 1] - A[j, 1]) - D[j, 1] * (Y[:, 0] - A[j, 0]); return np.sign(c) * d[np.arange(len(Y)), j]
q0, v0 = C0[:, 0], C0[:, 1]
haut_reflet = (v0 < -2.9) & (q0 > 235.6) & (q0 < 239.4)      # N2PD : reflet a cheval sur le bord
m2 = ~haut_reflet; mh = (q0 > 239.5) & ~((v0 > 2.6) | ((q0 < 240) & (v0 > 0)))      # F-HAHF : seulement le bout exterieur et le dessus, nets
mh |= haut_reflet & (q0 > 237)
ras = (v0 > 2.3) & (q0 < 240.6); SN = np.where(ras, 9.0, 1.8)[m2][::2]
Yn, Yd, Yh = np.array(R["n2pd"]["Y"])[m2][::2], np.array(R["n960dh"]["Y"])[::2], np.array(R["hahf651"]["Y"])[mh][::2]
S_N, S_D, S_H = 3.0, 1.0, .5
K = 20; i = np.round(np.arange(K) * n0 / K).astype(int); p0 = courbe_lisse(C0, .5)[i].ravel()
RM = 1.2; FAIR = float(sys.argv[1]) if len(sys.argv) > 1 else 4.0
VU = []
for D in ((.70, .05, .71), (.92, .06, .40), (.45, .75, .5), (.45, -.75, .5)): z = np.array(D) / np.linalg.norm(D); x = np.cross([0, 1, 0], z); x /= np.linalg.norm(x); VU.append(np.stack([x, np.cross(z, x)], 1))
def plan_k(X, A): Q = X @ A; d1 = Q - np.roll(Q, 1, 0); d2 = np.roll(Q, -1, 0) - Q; l1, l2 = np.linalg.norm(d1, axis=1), np.linalg.norm(d2, axis=1); return np.arctan2(d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0], (d1 * d2).sum(1)) / ((l1 + l2) / 2), (l1 + l2) / 2
def fair(X):
    r = []
    for A in VU: k, l = plan_k(X, A); r.append(np.clip((np.roll(k, -1) - k) / l * np.sqrt(l), -4, 4))
    return r
def res(p, det=False):
    P = courbe_P(p); X = X3(P); k = rayons(P); l = np.linalg.norm(np.roll(X, -1, 0) - X, axis=1).mean(); r = [dist_sig(proj(PH["n2pd"], X), Yn) / SN, dist_sig(proj(PH["n960dh"], X), Yd) / S_D, dist_sig(proj(PH["hahf651"], X), Yh) / S_H * .7]
    r = [np.sign(x) * np.sqrt(2 * (np.sqrt(1 + x ** 2) - 1)) for x in r]      # soft L1
    dk = (np.roll(k, -1) - k) / l; r += [f * FAIR * g for f, g in zip(fair(X), (1, .5, .35, .35))]; r.append(dk * np.sqrt(l) * .15); r.append(np.maximum(k - 1 / RM, 0) * 60 * np.sqrt(l)); r.append(np.maximum(-k - 1 / 1.4, 0) * 25 * np.sqrt(l)); r.append(np.maximum(235.02 - P[:, 0], 0) * 8)
    K_ = p.reshape(-1, 2); X_ = X3(K_); lk = np.linalg.norm(np.roll(X_, -1, 0) - X_, axis=1); r.append((lk / lk.mean() - 1) * 12)
    return r if det else np.concatenate(r)
t = time.time(); s = least_squares(res, p0, x_scale=.1, max_nfev=30); P = courbe_P(s.x, 360); r = res(s.x, True); print("cout %.1f -> %.1f en %d s" % ((res(p0) ** 2).sum(), 2 * s.cost, time.time() - t))
resume("FEN actuel", densifie(M.FEN, .12)); resume("nouveau", P); j = int(P[:, 0].argmax()); print("bout exterieur", P[j].round(2), " ".join("w %.1f : %.2f" % (w, cercle_local(P, j, w)) for w in (.6, .9, 1.2, 1.6, 2.0)))
for nom, Y, ech in (("n2pd", Yn, 83.1), ("n960dh", Yd, 18.7), ("hahf651", Yh, 13.0)):
    a, b = dist_sig(proj(PH[nom], X3(densifie(M.FEN, .1))), Y), dist_sig(proj(PH[nom], X3(P)), Y); print("%-8s ecart en px, actuel : moyen abs %.2f max %.2f ; nouveau : %.2f max %.2f  -> %.3f in moyen, %.3f in max (echelle le long de l'aile)" % (nom, np.abs(a).mean(), np.abs(a).max(), np.abs(b).mean(), np.abs(b).max(), np.abs(b).mean() / ech, np.abs(b).max() / ech))
print("q", P[:, 0].min().round(3), P[:, 0].max().round(3), "v", P[:, 1].min().round(3), P[:, 1].max().round(3), "points de controle :"); print("[" + ", ".join("(%.3f, %.3f)" % tuple(x) for x in s.x.reshape(-1, 2)) + "]")
json.dump(dict(K=s.x.reshape(-1, 2).tolist(), P=P.tolist()), open(U + "outils/fen_c_%s.json" % sys.argv[1], "w"))
from PIL import Image, ImageDraw
ims = []
for nom, k in (("n2pd", 1), ("n960dh", 6), ("hahf651", 8)):
    im = Image.open(FIC[nom]).convert("RGB"); I = proj(PH[nom], X3(densifie(M.FEN, .12))); N = proj(PH[nom], X3(P)); m = 20 if k > 1 else 60; x0, y0 = np.floor(I.min(0) - m).astype(int); x1, y1 = np.ceil(I.max(0) + m).astype(int); v = im.crop((x0, y0, x1, y1)).resize(((x1 - x0) * k, (y1 - y0) * k), Image.LANCZOS); d = ImageDraw.Draw(v)
    for Q, col in ((I, (0, 160, 255)), (N, (255, 0, 0))): q = [tuple((x - [x0, y0]) * k) for x in Q]; d.line(q + q[:1], fill=col, width=2)
    ims.append(v)
W = max(v.width for v in ims); H = sum(v.height + 8 for v in ims); S_ = Image.new("RGB", (W, H), (255, 0, 255)); y = 0
for v in ims: S_.paste(v, (0, y)); y += v.height + 8
S_.save(U + "vues/fen_c_%s.png" % sys.argv[1]); print(S_.size)
