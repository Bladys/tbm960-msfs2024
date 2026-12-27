import sys, json; sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/integration/ailerons2/outils")
import numpy as np
from mes_fen import M, T, U, PH, proj, densifie, FIC
from cale_fen import X3, rayons, resume, courbe_lisse
from ray_fen import cercle_local
from PIL import Image, ImageDraw
def tour_egal(Q, n, part=.5):
    """n places d'une courbe fermee dense : a parts egales de longueur et de virage (mesures dans l'espace)"""
    X = X3(Q); E = np.roll(X, -1, 0) - X; l = np.linalg.norm(E, axis=1); e = E / l[:, None]; v = np.arccos(np.clip((e * np.roll(e, 1, 0)).sum(1), -1, 1)); k = np.ones(41) / 41; v = np.convolve(np.r_[v[-20:], v, v[:20]], k, "valid"); w = (1 - part) * l / l.sum() + part * v / v.sum(); W = np.r_[0, np.cumsum(w)]; y = np.interp(np.arange(n) * W[-1] / n, W, np.arange(len(Q) + 1)); f = np.floor(y).astype(int) % len(Q); return Q[f] + (y - np.floor(y))[:, None] * (np.roll(Q, -1, 0) - Q)[f]
def spline(K, nx=4000):
    K = np.asarray(K, float); m = len(K); h = np.linalg.norm(np.roll(K, -1, 0) - K, axis=1); g = np.roll(h, 1); A = np.zeros((m, m)); i = np.arange(m); A[i, i] = 2 * (h + g); A[i, (i + 1) % m] += h; A[i, i - 1] += g; D = (np.roll(K, -1, 0) - K) / h[:, None]; Z = np.linalg.solve(A, 6 * (D - np.roll(D, 1, 0)))
    s = np.r_[0, np.cumsum(h)]; x = np.arange(nx) * s[-1] / nx; j = np.clip(np.searchsorted(s, x, "right") - 1, 0, m - 1); t = (x - s[j])[:, None]; H = h[j][:, None]; k = (j + 1) % m; return K[j] + t * (D[j] - H / 6 * (2 * Z[j] + Z[k])) + t ** 2 * Z[j] / 2 + t ** 3 * (Z[k] - Z[j]) / (6 * H)
if __name__ == "__main__":
    A, B = [densifie(np.array(json.load(open(U + "outils/fen_c_%s.json" % f))["P"]), .02) for f in (".5", ".8")]; I = lambda C: C[np.linspace(0, len(C) - 1, 1400).astype(int)]; P = courbe_lisse((I(A) + I(B)) / 2, .10)
    for K in (30, 36, 42):
        C = tour_egal(P, K).round(3); Q = spline(C); d = np.min(np.linalg.norm(Q[::8][:, None] - P[None], axis=2), axis=1); print(K, "points de controle : ecart max %.3f in" % d.max())
    F = tour_egal(Q, 132, .45); X = X3(F); e = np.roll(X, -1, 0) - X; l = np.linalg.norm(e, axis=1); e /= l[:, None]; an = np.degrees(np.arccos(np.clip((e * np.roll(e, 1, 0)).sum(1), -1, 1))); print("points", len(F), "virage par sommet : max %.1f deg en" % an.max(), F[an.argmax()].round(2), "pas %.2f a %.2f in" % (l.min(), l.max()), "q", F[:, 0].min().round(3), F[:, 0].max().round(3), "v", F[:, 1].min().round(3), F[:, 1].max().round(3))
    G = densifie(Q, .06); resume("retenu", G); r = rayons(G); print("plus petits rayons en", [(G[i].round(2).tolist(), round(1 / abs(r[i]), 2)) for i in np.argsort(-np.abs(r))[:8]]); i = int(G[:, 0].argmax()); print("bout", G[i].round(2), " ".join("w %.1f : %.2f" % (w, cercle_local(G, i, w)) for w in (.6, .9, 1.2, 1.6, 2.0))); j = int(np.argmin(np.abs(G[:, 0] - 235.5) + np.abs(G[:, 1] - 2.9))); print("coin bas interieur", G[j].round(2), " ".join("w %.1f : %.2f" % (w, cercle_local(G, j, w)) for w in (.6, .9, 1.2)))
    print("[" + ", ".join("(%.3f, %.3f)" % tuple(x) for x in C) + "]"); json.dump(dict(P=F.tolist(), K=C.tolist()), open(U + "outils/fen_retenu.json", "w")); V = []
    for D in ((.7, .05, .71), (.95, .06, .3), (.3, .05, .95), (.45, .75, .5), (.45, -.75, .5), (.1, -.3, .95)):
        z = np.array(D) / np.linalg.norm(D); x = np.cross([0, 1, 0], z); x /= np.linalg.norm(x); y = np.cross(z, x); im = Image.new("RGB", (1000, 620), "white"); d = ImageDraw.Draw(im); X0 = M.pt(240.5, 0.3)
        for Q_, c in ((densifie(M.FEN, .1), (0, 90, 220)), (F, (220, 0, 0))): Y = M.pt(Q_[:, 0], Q_[:, 1]) - X0; q = [(480 + 76 * (p @ x), 300 - 76 * (p @ y)) for p in Y]; d.line(q + q[:1], fill=c, width=2)
        V.append(im)
    S = Image.new("RGB", (2000, 1860), "white"); [S.paste(v, (1000 * (i % 2), 620 * (i // 2))) for i, v in enumerate(V)]; S.save(U + "vues/fen_directions.png")
