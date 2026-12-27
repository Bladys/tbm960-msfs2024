# -*- coding: utf-8 -*-
"""Cable alternatif O 20 du bac gauche : deux boucles dressees, du raccord coude de la paroi interieure au dessous de la fiche a six broches. Equilibre (flexion, poids, contacts). mm ; (x, h, a)."""
from commun_cable import *
from scipy.optimize import minimize
from rouleau import lisse_, pas
D, R, EI = 20.0, 10.0, 280.0 ** 3; J = .7; AV = min(G.BAC_G["a"][1], G.ARCEAU_AV["a"] - G.ARCEAU_AV["d"] / 2 - 1.6)                                         # J : jeu contre les parois
RACC = np.array([209.0, 622.0, -17.0]); FICHE = np.array([253.5, 656.0, 3.5]); CUL = 656.0 - 184.0      # AV : bout avant du bac, meme calcul que le module carrosserie ; sortie du raccord coude (vers le haut) ; face des contacts de la fiche ; fin de son manchon


def interieur(h): return np.where(h > 558, 183.5, np.where(h < 508, 233.5, 233.5 - (h - 508)))      # paroi interieure du bac (module carrosserie)
def fond(a): return np.where(a < -108, 318.5, np.where(a > -58, 279.5, 318.5 - 39.0 * (a + 108) / 50))
def dehors(h, a): return np.where((h > 452) & (h < 594) & (a > -224) & (a < 54), 283.6, 295.5)      # tole noire derriere les persiennes


def energie(Y, l0, ks, kb, kc, I, K):
    g = np.zeros_like(Y); e = np.diff(Y, axis=0); l = np.linalg.norm(e, axis=1); t = e / l[:, None]; E = .5 * ks * ((l - l0) ** 2).sum(); z = ks * (l - l0)[:, None] * t; g[1:] += z; g[:-1] -= z
    d = np.diff(t, axis=0); E += .5 * kb * (d ** 2).sum(); gt = np.zeros_like(t); gt[1:] += kb * d; gt[:-1] -= kb * d; gt = (gt - (gt * t).sum(1)[:, None] * t) / l[:, None]; g[1:] += gt; g[:-1] -= gt; E += l0 * Y[:, 1].sum(); g[:, 1] += l0
    def plan(p, ax, s):
        nonlocal E; q = np.minimum(p, 0); E += .5 * kc * (q ** 2).sum(); g[:, ax] += s * kc * q
    plan(Y[:, 0] - interieur(Y[:, 1]) - R - J, 0, 1); plan(dehors(Y[:, 1], Y[:, 2]) - R - J - Y[:, 0], 0, -1); plan(Y[:, 1] - fond(Y[:, 2]) - R - J, 1, 1); b = (Y[:, 1] > 590) & (Y[:, 1] < 668); plan(Y[:, 2] - np.where(b, -266.0, -278.5) - R - J, 2, 1); plan(np.where(b, AV - 13.8, AV - 1.5) - R - J - Y[:, 2], 2, -1); plan(np.where(b, 283.0, 295.5) - R - J - Y[:, 0], 0, -1)
    v = Y[I] - Y[K]; r = np.linalg.norm(v, axis=1); k = np.nonzero(r < D + .5)[0]; p = r[k] - D - .5; E += .5 * kc * (p ** 2).sum(); w = (kc * p / np.maximum(r[k], 1e-6))[:, None] * v[k]; np.add.at(g, I[k], w); np.add.at(g, K[k], -w)
    # la fiche elle-meme (boite 92 x 53, axe vertical) : le cable reste dehors
    m = (Y[:, 1] > CUL + 30) & (np.abs(Y[:, 0] - FICHE[0]) < 26.5 + R + J) & (np.abs(Y[:, 2] - FICHE[2]) < 46 + R + J); m[-14:] = False
    if m.any(): p = np.where(m, np.abs(Y[:, 2] - FICHE[2]) - 46 - R - J, 0); E += .5 * kc * (p ** 2).sum(); g[:, 2] += kc * p * np.sign(Y[:, 2] - FICHE[2])
    return E, g


def relache(X, tours=4):
    X = X.copy(); n = len(X); l0 = np.linalg.norm(np.diff(X, axis=0), axis=1).mean(); ks, kb, kc = 40 * EI / l0 ** 3 + 3000, EI / l0, 4000.0; lib = np.arange(3, n - 3); I, K = np.triu_indices(n, int(np.ceil(2.4 * D / l0)))
    def f(q): Y = X.copy(); Y[lib] = q.reshape(-1, 3); E, g = energie(Y, l0, ks, kb, kc, I, K); return E, g[lib].ravel()
    for _ in range(tours): m = minimize(f, X[lib].ravel(), jac=True, method="L-BFGS-B", options=dict(maxiter=4000, maxfun=9000, maxcor=40, ftol=1e-13, gtol=1e-5)); X[lib] = m.x.reshape(-1, 3)
    return X


def bilan(X):
    e = np.diff(X, axis=0); l = np.linalg.norm(e, axis=1); t = e / l[:, None]; a = np.arccos(np.clip((t[1:] * t[:-1]).sum(1), -1, 1)); r = (l[1:] + l[:-1]) / 2 / np.maximum(a, 1e-6); I, K = np.triu_indices(len(X), int(np.ceil(2.4 * D / l.mean()))); c = np.linalg.norm(X[I] - X[K], axis=1); b = (X[:, 1] > 590) & (X[:, 1] < 668)
    print("long %.0f  rayon min %.0f (h %.0f a %.0f)  soi %.1f  interieur %.1f  dehors %.1f  fond %.1f  h %.0f a %.0f  a %.0f a %.0f  x %.0f a %.0f  au bord : a mini %.1f, x mini %.1f maxi %.1f  angle %.0f" % (l.sum(), r.min(), X[r.argmin() + 1, 1], X[r.argmin() + 1, 2], c.min(), (X[:, 0] - interieur(X[:, 1])).min() - R, (dehors(X[:, 1], X[:, 2]) - X[:, 0]).min() - R, (X[:, 1] - fond(X[:, 2])).min() - R, X[:, 1].min(), X[:, 1].max(), X[:, 2].min(), X[:, 2].max(), X[:, 0].min(), X[:, 0].max(), X[b, 2].min() - R + 266, X[b, 0].min() - R - 196, 283 - X[b, 0].max() - R, np.degrees(a.sum())))


if __name__ == "__main__":
    A = lambda c, r: (lambda k: c + r * np.cos(k)); P = [RACC, RACC + [0, 12, -1], RACC + [0, 28, -4]]; f1, f2 = A(-136.0, 116.0), A(-155.0, 97.0)
    P += [(212 + 16 * k / np.pi, 640 + 78 * np.sin(k), f1(k)) for k in np.linspace(.35, np.pi, 9)] + [(236, 560, -253), (245.5, 500, -253)]      # premiere arche, au-dessus de tout le bac
    P += [(245.5, 432 - 98 * np.sin(k), -154 - 98 * np.cos(k)) for k in np.linspace(.15, np.pi, 9)] + [(246, 520, -57), (243, 580, -58)]      # premier fond, remontee juste derriere la fiche
    P += [(243 + 14 * k / np.pi, 620 + 76 * np.sin(k), f2(k)) for k in np.linspace(.1, np.pi, 9)] + [(265, 560, -253), (268, 500, -253)]      # seconde arche, plus etroite
    P += [(268 - 2 * k / np.pi, 440 - 104 * np.sin(k), -125 - 128 * np.cos(k)) for k in np.linspace(.15, np.pi - .35, 8)] + [(254, 440, 3), (253.5, CUL - 14, 3.5), (253.5, CUL - 6, 3.5), (253.5, CUL + 8, 3.5)]
    X = lisse_(np.array(P, float), 11); X = np.vstack([X]); bilan(X); X0 = X.copy(); X = relache(X); bilan(X)
    f = T.replace("travail/gb23/cable/", "gb23/") + "mouv_gb23_cable.npz"; Q = dict(np.load(f)); Q.update(alternatif=X / G.IN, alt_raccord=RACC / G.IN, alt_fiche=FICHE / G.IN); np.savez_compressed(f, **Q); print("range dans", f, len(X)); print(np.round(X[::8]).astype(int).tolist())
