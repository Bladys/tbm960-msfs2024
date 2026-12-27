# jeu (mm) entre les profils des ferrures du spoiler et la peau, sur toute la course ; dessin de controle
import sys, math; sys.path[:0] = [sys.argv[1]]
import numpy as np, cotes_aile as G, mouv_aile_gauchissement as K
from PIL import Image, ImageDraw
def rep(x):
    z = K.AXE_SPOILER; t = np.array([0, float(G.y_haut(x, G.SPOILER_AR(x)) - G.y_haut(x, G.SPOILER_AV(x))), float(G.SPOILER_AR(x) - G.SPOILER_AV(x))]); t = K.norme(t - (t @ z) * z); return K.mat(K._axs(x), t, np.cross(z, t), z)
def dedans(P, C):
    x, y = P[:, 0], P[:, 1]; r = np.zeros(len(P), bool)
    for (x0, y0), (x1, y1) in zip(C, C[1:] + C[:1]):
        k = (y0 > y) != (y1 > y); r ^= k & (x < (x1 - x0) * (y - y0) / ((y1 - y0) or 1e-9) + x0)
    return r
def dist(P, C):
    d = np.full(len(P), 1e9)
    for a, b in zip(C, C[1:] + C[:1]):
        a, b = np.array(a, float), np.array(b, float); u = b - a; t = np.clip(((P - a) @ u) / (u @ u), 0, 1); d = np.minimum(d, np.linalg.norm(P - a - t[:, None] * u, axis=1))
    return np.where(dedans(P, C), -d, d)
exec(open(sys.argv[2], encoding="utf-8").read())      # JOUE, GRIFFE
R15 = G.tourne_spoiler(G.SPOILER_REPOS)
for nom, x, C, av in (("JOUE", G.X_SPOILER_COMMANDE, JOUE, 18.5 + 3.3), ("GRIFFE", G.X_SPOILER_APPUI, GRIFFE, 3.3)):
    M = rep(x); bord = float(G.SPOILER_AV(x)) + av / 25.4; a = np.linspace(bord, bord + 2.4, 60); S = np.concatenate([np.stack([np.full(60, x), G.y_haut(np.full(60, x), a) - d, a], 1) for d in (0, .03, .06)]); pire = (1e9, 0); W = 900; im = Image.new("RGB", (W, W), "white"); D = ImageDraw.Draw(im); f = lambda q: (150 + 6.5 * q[0], 420 - 6.5 * q[1])
    for g in range(-140, 160, 5): D.line([f((g, -200)), f((g, 200))], (240, 240, 240)); D.line([f((-200, g)), f((200, g))], (240, 240, 240) if g else (200, 200, 200))
    for v in np.linspace(-20, 15, 141):
        T = G.tourne_spoiler(G.loi_spoiler(v)) @ R15 @ M; q = ((S - T[:3, 3]) @ T[:3, :3] * 25.4)[:, :2]; d = dist(q, C); i = int(d.argmin())
        if d[i] < pire[0]: pire = (float(d[i]), float(v), q[i].round(1).tolist())
        if abs(v / 2.5 - round(v / 2.5)) < 1e-6 and v >= -2.5: D.line([f(p) for p in q[:60]], (200, 60, 60)); D.line([f(p) for p in q[120:]], (230, 150, 150))
    D.polygon([f(p) for p in C], outline=(0, 0, 200)); im.save(sys.argv[3] + "/profil_%s.png" % nom); xs = np.array(C); H = np.interp(xs[:, 0], [0, 27, 107], [18.0, 18.15, 18.2]) - xs[:, 1]; print(nom, "jeu minimal avec la peau %.2f mm a l'aileron %.1f, au point %s" % pire, "; profondeur maximale sous l'extrados %.1f mm = %.2f in" % (H.max(), H.max() / 25.4))
    # profil de la plaque (face, dessous) dans le repere : pour poser les semelles
    c = np.array([1.5, 10, 20, 40, 60, 79]); a = float(G.SPOILER_AV(x)) - c / 25.4; q = ((np.stack([np.full(6, x), G.y_haut(np.full(6, x), a), a], 1) - M[:3, 3]) @ M[:3, :3] * 25.4)[:, :2]; print("   face de la plaque :", q.round(2).tolist())
Q = (K.Q_H - (R15 @ rep(G.X_SPOILER_COMMANDE))[:3, 3]) @ (R15 @ rep(G.X_SPOILER_COMMANDE))[:3, :3] * 25.4; print("Q_F", Q.round(2))
