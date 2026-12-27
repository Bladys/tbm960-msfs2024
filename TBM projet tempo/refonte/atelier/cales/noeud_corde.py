# -*- coding: utf-8 -*-
"""Noeud simple serre au bout d'une corde de diametre 1 : ligne moyenne trouvee en tirant sur les deux brins jusqu'a ce que la corde se touche elle-meme.
python noeud_corde.py  -> noeud.npy : points (n, 3), brin libre au debut, brin tendu a la fin, axe tendu = +Z, noeud pres de l'origine."""
import numpy as np, os
D, PAS = 1.0, .20


def depart(n=190):
    """noeud lache : trefle ouvert a la pointe d'un lobe, prolonge par deux brins droits."""
    t = np.linspace(0, 2 * np.pi, 4000); R = np.hypot(np.sin(t) + 2 * np.sin(2 * t), np.cos(t) - 2 * np.cos(2 * t)); t0 = t[R.argmax()]; t = np.linspace(t0 + .01, t0 + 2 * np.pi - .01, 500); P = 1.15 * np.stack([np.sin(t) + 2 * np.sin(2 * t), np.cos(t) - 2 * np.cos(2 * t), -1.2 * np.sin(3 * t)], 1)
    d0, d1 = P[0] - P[1], P[-1] - P[-2]; d0 /= np.linalg.norm(d0); d1 /= np.linalg.norm(d1); A = P[0] + d0 * np.linspace(9, .1, 60)[:, None]; B = P[-1] + d1 * np.linspace(.1, 9, 60)[:, None]; return reech(np.vstack([A, P, B]), n)


def reech(Q, n=None, pas=None):
    l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]; u = np.linspace(0, l[-1], n) if n else np.arange(0, l[-1], pas); return np.stack([np.interp(u, l, Q[:, k]) for k in range(3)], 1)


def enlace(P):
    """nombre d'enlacement approche d'une courbe ouverte avec elle-meme (ecriture) : sert a verifier que le noeud ne s'est pas defait en se traversant."""
    d = np.diff(P, axis=0); m = (P[1:] + P[:-1]) / 2; r = m[:, None] - m[None]; n = np.linalg.norm(r, axis=2) ** 3 + 1e-9; c = np.cross(d[:, None], d[None]); w = (c * r).sum(2) / n; np.fill_diagonal(w, 0); return float(w.sum() / (4 * np.pi))


def serre(P, tours=30000):
    n = len(P); l0 = np.linalg.norm(np.diff(P, axis=0), axis=1).mean(); ecart = int(np.ceil(1.35 * D / l0)); i, j = np.triu_indices(n, ecart + 1); V = np.zeros_like(P); u = P[-1] - P[0]; u /= np.linalg.norm(u)
    for k in range(tours):
        f = .03 if k < tours * .85 else .004; P[0] -= u * f; P[-1] += u * f                                                                                  # on tire
        P[1:-1] += (.10 if k < tours * .5 else .05) * (P[:-2] + P[2:] - 2 * P[1:-1])                                                                                                      # raideur
        for _ in range(4):
            for q in (0, 1):                                                                                                                                 # longueur des maillons
                a = np.arange(q, n - 1, 2); d = P[a + 1] - P[a]; l = np.linalg.norm(d, axis=1, keepdims=True); c = .5 * (l - l0) / l * d; P[a] += c; P[a + 1] -= c
            d = P[j] - P[i]; l = np.linalg.norm(d, axis=1); m = l < D
            if m.any(): c = (.5 * (D - l[m]) / l[m])[:, None] * d[m] * .7; w = np.bincount(np.r_[i[m], j[m]], minlength=n); w = np.maximum(w, 1); np.add.at(P, i[m], -c / w[i[m]][:, None] ** .5); np.add.at(P, j[m], c / w[j[m]][:, None] ** .5)
        T = np.linalg.norm(np.diff(P, axis=0), axis=1)
        if T.max() > 1.25 * l0: P[0] += u * f * .9; P[-1] -= u * f * .9                                                                                      # serre a fond : la corde ne s'allonge pas
    return P


if __name__ == "__main__":
    P = depart(); print("ecriture au depart", round(enlace(P), 2)); P = serre(P); print("ecriture serree", round(enlace(P), 2)); n = len(P); i, j = np.triu_indices(n, 1); l0 = np.linalg.norm(np.diff(P, axis=0), axis=1).mean(); d = np.linalg.norm(P[i] - P[j], axis=1); loin = (j - i) * l0 > 1.6 * D
    print("maillon %.3f ; plus petite distance entre brins %.3f ; bouts %.2f" % (l0, d[loin].min(), np.linalg.norm(P[0] - P[-1])))
    z = P[-1] - P[-12]; z /= np.linalg.norm(z); x = np.cross((0, 1, 0), z); x /= np.linalg.norm(x); y = np.cross(z, x); c = P[(np.linalg.norm(P - P.mean(0), axis=1) < 3)].mean(0); Q = (P - c) @ np.stack([x, y, z], 1); np.save(os.path.join(os.path.dirname(os.path.abspath(__file__)), "noeud.npy"), Q)
    k = 1 / np.maximum(1e-6, np.array([np.linalg.norm(np.cross(Q[a + 1] - Q[a], Q[a + 2] - Q[a + 1])) / l0 ** 3 for a in range(n - 2)])); print("rayon de courbure le plus petit %.2f D ; encombrement" % k.min(), np.ptp(Q[20:-20], axis=0).round(2))
