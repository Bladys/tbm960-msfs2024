# -*- coding: utf-8 -*-
"""La barre rangee contre la porte (instant 2,2 s : meme place que porte fermee) : vue de dessous, crochet actuel, puis crochet propose en jaune."""
import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/refonte/moteur/travail")
src = open("H:/TBM 980/TBM 960/TBM projet tempo/refonte/moteur/travail/crochet_course.py", encoding="utf-8").read().split("S1 = capot")[0]; exec(src)
A = tige(capot(3.33)); S = capot(2.2); B = tige(S); a, b = A.mean(0), B.mean(0); u, _, w = np.linalg.svd((A - a).T @ (B - b)); d = np.sign(np.linalg.det(w.T @ u.T)); R = w.T @ np.diag([1, 1, d]) @ u.T; T_ = lambda P: (np.atleast_2d(P) - a) @ R.T + b
def tube3(P, r, n=12):
    P = np.asarray(P, float); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; x = np.cross(T, (.3, .5, .8)); x /= np.linalg.norm(x, axis=1)[:, None]; y = np.cross(T, x); g = np.linspace(0, 2 * np.pi, n, endpoint=False); C = P[:, None] + r * (np.cos(g)[None, :, None] * x[:, None] + np.sin(g)[None, :, None] * y[:, None]); F = []
    for i in range(len(P) - 1):
        for j in range(n): k = (j + 1) % n; F += [[C[i, j], C[i + 1, j], C[i + 1, k]], [C[i, j], C[i + 1, k], C[i, k]]]
    return np.array(F)
Z_ = T_(Z); foot = Z_[0]; ce = np.array([0, 4.0, foot[2]]); v = ce - foot; v /= np.linalg.norm(v); m = dict(S[0]); m.update(noeud="PROPOSE", mat="X", V=tube3(Z_, .14) * IN, UV=np.zeros((len(tube3(Z_, .14)), 3, 2)), im=None, fac=np.array([.9, .75, .05, 1]), deux=True, trou=False, dec=False)
R_ = []
for nom, S_, off in (("actuel, face a la porte", S, v * 11), ("propose en jaune, face a la porte", S + [m], v * 11), ("actuel, de biais", S, v * 6 + np.array([0, 0, 8.0])), ("propose, de biais", S + [m], v * 6 + np.array([0, 0, 8.0]))):
    o = (foot + off) * IN; c = (Z_[20]) * IN; im, Q, X = rend(S_, regarde(o, c, 3.2 * IN / np.linalg.norm(o - c)), 800, 560, None, soleil=tuple(v + np.array([.3, .2, .5]))); R_.append(legende(im, nom)); print(nom, flush=True); noms(S_, Q, .01)
P = Image.new("RGB", (1606, R_[0].height * 2 + 6), (255, 255, 255))
for i, r in enumerate(R_): P.paste(r, ((i % 2) * 806, (i // 2) * (r.height + 6)))
P.save(TR + "barre_rangee.png"); print(P.size)
