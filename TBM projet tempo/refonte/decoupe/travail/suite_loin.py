# -*- coding: utf-8 -*-
"""Remplace la fonction dernier() de src/loin.py par la silhouette par carreaux."""
import os, re
f = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "avion", "src", "loin.py"); t = open(f, encoding="utf-8").read(); t = t[:t.index("def dernier(")]
t = t.replace('OPTIONS = {1: {}, 2: {}, 3: dict(bord=1, couture=.2, image=.1), 4: dict(bord=.5, couture=.02, image=.02, pli=50)}      # de pres, bords et coutures d\'image tenus serres ; au-dela de 70 m, un pixel fait 4 cm', 'OPTIONS = {1: {}, 2: {}, 3: dict(bord=1, couture=.2, image=.1)}      # de pres, bords et coutures d\'image tenus serres ; au-dela de 70 m, un pixel fait 4 cm')
t += '''def decoupe(X, T, pas):
    """triangles aux aretes de longueur `pas` au plus, coupees en deux en leur milieu ; rend aussi le triangle d'origine de chacun. Une arete commune est coupee aux memes endroits des deux cotes."""
    Y = X[T].astype(float); src = np.arange(len(T)); fini, fs = [], []
    while len(Y):
        l = np.linalg.norm(Y[:, (1, 2, 0)] - Y, axis=2); k = l.argmax(1); long_ = l.max(1) > pas; fini.append(Y[~long_]); fs.append(src[~long_]); Y, src, k = Y[long_], src[long_], k[long_]; i = np.arange(len(Y)); a, b, c = Y[i, k], Y[i, (k + 1) % 3], Y[i, (k + 2) % 3]; m = .5 * (a + b); Y = np.concatenate([np.stack([a, m, c], 1), np.stack([m, b, c], 1)]); src = np.concatenate([src, src])
    return np.concatenate(fini), np.concatenate(fs)


def carreaux(Y, pas):
    """soude les sommets d'un meme carreau de cote `pas` a leur moyenne : tole double, montants, joints et recoins ne font plus qu'une peau. Rend sommets et triangles, sans ceux qui se sont ecrases ni les doubles."""
    a = np.linalg.norm(np.cross(Y[:, 1] - Y[:, 0], Y[:, 2] - Y[:, 0]), axis=1); P = Y.reshape(-1, 3); k = np.unique(np.floor(P / pas).astype(np.int64), axis=0, return_inverse=True)[1].reshape(-1); w = np.repeat(a + 1e-12, 3); s = np.bincount(k, w); X = np.stack([np.bincount(k, w * P[:, j]) / s for j in range(3)], 1); T = k.reshape(-1, 3)
    i = np.nonzero((T[:, 0] != T[:, 1]) & (T[:, 1] != T[:, 2]) & (T[:, 0] != T[:, 2]))[0]; d = T[i].argmin(1); T_ = np.stack([T[i, (d + j) % 3] for j in range(3)], 1); u = np.unique(T_, axis=0, return_index=True)[1]; return X, T[i[u]], i[u]


def dernier(g, tous, px, dens, budget, dossier, force=None, pas=.06, part=.25, fils=6, dit=print):
    """dernier niveau : la silhouette, portes fermees, en `budget` sommets au plus. A la distance ou il se montre, un pixel fait 4 a 10 cm : la tole bien degagee est d'abord resoudee par carreaux de 6 cm (plus de tole double, plus de
    recoins qui arretent l'outil), puis allegee, puis chaque triangle reprend l'image de l'ilot qu'il couvre le plus. dens : (densite, repere) ; force : triangles pris d'office (vitres)."""
    d, m = dens; f = np.zeros(len(g.C), bool) if force is None else force; i = np.nonzero(tous & g.vu & (((px > 0) & (d >= part * m)) | f))[0]; Y, s = decoupe(g.X[i].reshape(-1, 3), np.arange(3 * len(i)).reshape(-1, 3), pas); X, T, k = carreaux(Y, pas); s = i[s[k]]; F = X[T]; a = np.linalg.norm(np.cross(F[:, 1] - F[:, 0], F[:, 2] - F[:, 0]), axis=1) / 2; c = RD.morceaux(T); gros = (np.bincount(c, a) > 6 * pas ** 2)[c]; T, s = T[gros], s[gros]; cible = 1.5 * budget; nc = int(T.max()) + 1
    B = np.array([(1, 1, 1), (4, 1, 1), (1, 4, 1), (1, 1, 4), (2, 2, .3), (.3, 2, 2), (2, .3, 2)], float); B /= B.sum(1)[:, None]
    for essai in range(16):
        r = RD.allege(X, T, g.N[s], g.U[s], np.zeros(len(T), int), None, None, None, dossier, cible=int(cible), fils=fils, bord=.3, couture=0, image=0, pli=60, libre=1); F = r["P"][r["T"]].astype(float); n = np.cross(F[:, 1] - F[:, 0], F[:, 2] - F[:, 0]); a = np.linalg.norm(n, axis=1); F, n = F[a > 1e-7], (n / np.maximum(a, 1e-30)[:, None])[a > 1e-7]; q = np.einsum("kj,tjc->tkc", B, F).reshape(-1, 3)
        t = RD.proches(g.X[i], g.case[i], q, np.repeat(n, len(B), 0), None, 50, fils, dossier)[0].reshape(-1, len(B)); case = np.array([np.bincount(x).argmax() for x in g.case[i][t]]); b, w, _ = RD.proches(g.X[i], g.case[i], (F + .02 * (F.mean(1, keepdims=True) - F)).reshape(-1, 3), np.repeat(n, 3, 0), np.repeat(case, 3), 50, fils, dossier); b = i[b]
        N, U = np.einsum("pj,pjc->pc", w, g.N[b].reshape(-1, 3, 3)), np.einsum("pj,pjc->pc", w, g.U[b].reshape(-1, 3, 2)); N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12); P = F.reshape(-1, 3); v = np.c_[np.round(P * 1e4), np.repeat(case, 3)].astype(np.int64); _, o, v = np.unique(v, axis=0, return_index=True, return_inverse=True); v = v.reshape(-1); z = np.bincount(v); U = np.stack([np.bincount(v, U[:, k]) / z for k in range(2)], 1); N = np.stack([np.bincount(v, N[:, k]) for k in range(3)], 1); N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12)
        dit("      silhouette, essai %d : %d triangles, %d par carreaux, %d gardes, %d sommets" % (essai, len(i), len(T), len(F), len(o)), flush=True)
        if len(o) <= budget or cible < 60: break
        cible *= max(.5, min(.97, budget / len(o) * .99))
    return dict(P=P[o], N=N, U=U, T=v.reshape(-1, 3), source=b[::3], texte=r["texte"], avant=len(i))
'''
open(f, "w", encoding="utf-8", newline="\n").write(t); print("ecrit", f)
