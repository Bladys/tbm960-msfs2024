# -*- coding: utf-8 -*-
"""Mesures sur l'image cible : pas, longueur et largeur des points ; taille du grain ; ombres ; reflets."""
import numpy as np
from PIL import Image
from scipy import ndimage as nd
T = "H:/TBM 980/TBM 960/TBM projet tempo/"
A = np.asarray(Image.open(T + "pause_2412/retour_2512/cible_10_qualite_des_sieges.png").convert("RGB")).astype(float) / 255
G = A @ [.2126, .7152, .0722]
H = G - nd.gaussian_filter(G, 6)

def couture(nom, P, demi=9):
    """P : points de passage (x, y). Suit la ligne claire puis mesure la periode le long de la ligne."""
    P = np.array(P, float); xs = np.arange(P[0, 0], P[-1, 0]); y0 = np.interp(xs, P[:, 0], P[:, 1]); ys = []
    M = nd.gaussian_filter1d(nd.maximum_filter1d(H, 13, axis=1), 2, axis=1)
    y = y0[0]
    for x, yb in zip(xs, y0):
        Y = np.arange(int(yb) - demi, int(yb) + demi + 1); ys.append(Y[np.argmax(M[Y, int(x)] - .0025 * abs(Y - yb))])
    ys = nd.gaussian_filter1d(nd.median_filter(np.array(ys, float), 25), 6)
    d = np.r_[0, np.cumsum(np.hypot(np.diff(xs), np.diff(ys)))]; s = np.arange(0, d[-1], .25); X, Yc = np.interp(s, d, xs), np.interp(s, d, ys)
    prof = np.max([nd.map_coordinates(G, [Yc + k, X], order=1) for k in (-1, -.5, 0, .5, 1)], axis=0); fond = nd.percentile_filter(prof, 10, 161); p = prof - fond; p0 = p - nd.gaussian_filter1d(p, 60)
    ac = np.correlate(p0, p0, "full")[len(p0) - 1:]; ac /= ac[0]; k0 = int(6 / .25); k1 = int(30 / .25); k = k0 + np.argmax(ac[k0:k1]); pas = k * .25
    haut = np.percentile(p, 90); on = p > haut / 2; L, n = nd.label(on); lon = nd.sum(on, L, range(1, n + 1)) * .25; esp = len(p) * .25 / max(n, 1)
    # largeur : coupe en travers au milieu des points
    t = np.gradient(Yc, s); nx, ny = -t, np.sqrt(np.clip(1 - t * t, 0, 1)); U = np.arange(-8, 8.01, .25); C = np.stack([nd.map_coordinates(G, [Yc + u * ny, X + u * nx], order=1) for u in U]); milieu = C[:, p > .8 * haut].mean(1); base = np.r_[milieu[:12], milieu[-12:]].mean(); q = milieu - base; larg = (q > q.max() / 2).sum() * .25
    creux = C[:, p < .25 * haut].mean(1)
    print("%-14s longueur suivie %4.0f px  pas (autocorrelation) %.2f px (r %.2f)  pas moyen compte %.2f  point %.2f px (median)  rapport %.2f  largeur vue %.2f px  eclat point/fond %.3f / %.3f" % (nom, s[-1], pas, ac[k], esp, np.median(lon), np.median(lon) / pas, larg, prof[p > .8 * haut].mean(), fond.mean()))
    # pas par tiers (perspective)
    for i, z in enumerate(np.array_split(np.arange(len(s)), 4)):
        q = p[z] - nd.gaussian_filter1d(p[z], 60); a = np.correlate(q, q, "full")[len(q) - 1:]; a /= a[0]; k = k0 + np.argmax(a[k0:k1]); print("     quart %d  x %4.0f a %4.0f  pas %.2f px (r %.2f)" % (i + 1, X[z[0]], X[z[-1]], k * .25, a[k]))
    print("     profil en travers au droit des points (de -8 a +8 px, pas 1) :", " ".join("%.3f" % v for v in milieu[::4])); print("     entre les points                                            :", " ".join("%.3f" % v for v in creux[::4]))
couture("haut du bourrelet", [(150, 338), (210, 340), (400, 350), (520, 363), (620, 378), (700, 392), (800, 420), (860, 441)])
couture("bas du bourrelet", [(150, 599), (300, 621), (430, 638), (530, 655), (620, 672), (700, 686), (800, 707), (860, 720)])
couture("dossier (haut)", [(1100, 262), (1118, 225), (1135, 175), (1160, 100), (1185, 40)], 8) if False else None

def grain(nom, a, b, c, d):
    Q = H[b:d, a:c]; Q = Q - Q.mean(); F = np.fft.fftshift(np.abs(np.fft.fft2(Q * np.outer(np.hanning(d - b), np.hanning(c - a)))) ** 2); fy, fx = np.meshgrid(np.fft.fftshift(np.fft.fftfreq(d - b)), np.fft.fftshift(np.fft.fftfreq(c - a)), indexing="ij"); r = np.hypot(fx, fy); m = (r > .04) & (r < .45)
    cen = np.exp((F[m] * np.log(r[m])).sum() / F[m].sum()); th = np.angle((F[m] * np.exp(2j * np.arctan2(fy[m], fx[m]))).sum()) / 2; ani = abs((F[m] * np.exp(2j * np.arctan2(fy[m], fx[m]))).sum()) / F[m].sum()
    loc = nd.gaussian_filter(G, 8)[b:d, a:c]
    print("grain %-18s longueur d'onde moyenne %.1f px  contraste efficace %.4f (%.0f %% de l'eclat local %.3f)  sens dominant du pli %.0f deg, force %.2f" % (nom, 1 / cen, Q.std(), 100 * Q.std() / loc.mean(), loc.mean(), np.degrees(th) + 90, ani))
grain("face avant gauche", 60, 400, 260, 500); grain("milieu clair", 540, 385, 720, 440); grain("bas a droite", 820, 480, 1000, 560); grain("dossier dedans", 920, 60, 1040, 180); grain("dossier dehors", 1150, 100, 1240, 250); grain("bourrelet lointain", 300, 150, 460, 240); grain("coque", 300, 760, 500, 850); grain("moquette", 10, 760, 90, 860)
for n, (x, y) in dict(bourrelet_reflet=(660, 395), bourrelet_face=(500, 540), bourrelet_bas=(600, 640), fente_coque=(560, 668), coque=(500, 760), centre=(560, 310), creux_cannelure=(487, 300), pli_noir=(960, 465), jonction_dossier=(1090, 470), dossier_clair=(960, 60)).items():
    q = A[y - 3:y + 4, x - 3:x + 4].reshape(-1, 3).mean(0) * 255; print("%-18s rvb %s" % (n, q.round().astype(int)))
