# -*- coding: utf-8 -*-
"""Module `porte_pilote` : porte d'acces du pilote (groupe PORTE_PILOTE), son encadrement et ses charnieres (groupe FUSELAGE), leviers, bouton, penes, cordon.
Tout est dessine dans l'etat FERME, repere H = (x, y, a) en pouces.
  (u, a) : carte de tolerie K (theta0 = 85) ; e : ecart au contour de la porte (negatif = dans la baie) ; d : hauteur sur la peau (negatif = dans le fuselage) ; w : ecart au contour de la glace (positif = hors de la glace)
  s : abscisse le long du contour de la porte, sens direct vu de dehors : bas avant (0), bas (3 a 12), pan arriere bas (12 a 40), arriere (40 a 60), haut (62 a 74), pan oblique (76 a 95), avant (98 a 119)
Formes mesurees sur les photos calees ho_pilote, dh_pilote, hf_pilote et sur trois photos calees par moi (t980_pilote_z, n330kt_ml_pil, hls_vyb), et sur la figure du manuel (g980_pil).
Construction partielle pour les essais : variable d'environnement PP=tole,cadre,charnieres,leviers,phare,haut,bas,accoudoir,details."""
import os, math, time
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from geo import *
import formes as X
import fonte as C
import tolerie as T
import surface_fuselage as S
import cotes_fuselage as F
import mouv_fus_porte_pilote as MV
import trous_fus_porte_pilote as TR
import dessins_fus_porte_pilote as DE

PP, FU = "PORTE_PILOTE", "FUSELAGE"
DECORS, LIGNES, FEUX = [], [], []
K, C0 = F.contour("pilote"); V0 = F.dans(K, "vitre_pilote")
CF = T.serre(C0, .2, .2); LS = T.longueur(CF); TOUR = float(LS[-1]); WF = T._dehors(CF)


def _n(v): v = np.asarray(v, float); return v / np.linalg.norm(v)
def lisse_(x, a, b): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def pch(x, table):
    """courbe lisse sans depassement (cubique monotone) par une table [(x, y), ...]"""
    t = np.asarray(sorted(table), float); X0, Y = t[:, 0], t[:, 1]; h = np.diff(X0); s = np.diff(Y) / h; m = np.zeros(len(X0)); m[0], m[-1] = s[0], s[-1]
    for i in range(1, len(X0) - 1):
        m[i] = 0 if s[i - 1] * s[i] <= 0 else 3 * (h[i - 1] + h[i]) / ((2 * h[i] + h[i - 1]) / s[i - 1] + (h[i] + 2 * h[i - 1]) / s[i])
    x = np.clip(np.asarray(x, float), X0[0], X0[-1]); i = np.clip(np.searchsorted(X0, x) - 1, 0, len(h) - 1); u = (x - X0[i]) / h[i]
    return (2 * u ** 3 - 3 * u ** 2 + 1) * Y[i] + (u ** 3 - 2 * u ** 2 + u) * h[i] * m[i] + (-2 * u ** 3 + 3 * u ** 2) * Y[i + 1] + (u ** 3 - u ** 2) * h[i] * m[i + 1]


# ================================================================== contours
def epure(Q, tol=.008, ferme=True):
    """retire les points superflus d'un contour (Douglas-Peucker)."""
    Q = np.asarray(Q, float); n = len(Q)

    def rec(i, j):
        if j <= i + 1: return []
        P = Q[np.arange(i, j + 1) % n]; d = P[-1] - P[0]; l = np.linalg.norm(d); r = np.abs((P[1:-1, 0] - P[0, 0]) * d[1] - (P[1:-1, 1] - P[0, 1]) * d[0]) / l if l > 1e-9 else np.linalg.norm(P[1:-1] - P[0], axis=1); k = int(r.argmax())
        return rec(i, i + 1 + k) + [i + 1 + k] + rec(i + 1 + k, j) if r[k] > tol else []
    if ferme:
        m = int(np.linalg.norm(Q - Q[0], axis=1).argmax()); I = [0] + rec(0, m) + [m] + rec(m, n)
    else:
        I = [0] + rec(0, n - 1) + [n - 1]
    return Q[np.array(I) % n]


CE = epure(C0)


def au(s, e=0.0):
    """points du contour de porte a l'abscisse s, decales de e : (q (n, 2), normale sortante, tangente)."""
    s = np.atleast_1d(np.asarray(s, float)) % TOUR; q = T.au_long(CF, s); h = .15; t = T.au_long(CF, s + h) - T.au_long(CF, s - h); t /= np.linalg.norm(t, axis=1, keepdims=True); w = np.stack([t[:, 1], -t[:, 0]], 1); return q + np.asarray(e, float).reshape(-1, 1) * w, w, t


def troncon(s0, s1, pas=(1.0, 3.0), tol=.008):
    """ligne ouverte du contour, de s0 a s1 dans le sens direct (s1 peut depasser le tour)."""
    n = max(2, int((s1 - s0) / .2)); return T.serre(epure(au(np.linspace(s0, s1, n))[0], tol, False), *pas, False)


def abscisse(P):
    """abscisse s du point du contour le plus proche d'un point H voisin de la peau."""
    q = K.de_points(np.atleast_2d(np.asarray(P, float))); return LS[((q[:, None] - CF) ** 2).sum(2).argmin(1)]


def rep_chant(s, d, e, tourne=0.0):
    """repere sur le chant de la porte : Z sort de la porte (vers l'encadrement), X suit le contour (sens direct), Y vers l'exterieur de l'avion."""
    q, w, t = au(s, e); P = K.point(np.r_[q, q + .05 * w, q + .05 * t], d); z = _n(P[1] - P[0]); x = P[2] - P[0]; x = _n(x - (x @ z) * z); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = x, np.cross(z, x), z, P[0]; return M @ rot("Z", tourne)


def rep_peau(P, d=0.0, dedans=False, sens=(0.0, 1.0)):
    """reperes poses sur la peau aux points (u, a) : Z vers l'exterieur (ou vers la cabine), X suivant sens."""
    M = T.reperes(K, P, d, sens)
    if dedans: M = np.array([m @ rot("X", 180) for m in M])
    return M


def ay(P): return K.flanc(np.atleast_2d(np.asarray(P, float)))                      # (a, y) -> (u, a)


# ================================================================== moulure a section variable
def moulure_v(Q, PR, fin, ferme=False, fins=None, bouts=True, W=None):
    """Comme T.moulure, avec une section par point : PR (k, m, 2) = (e, d) de chaque point de section, ou fonction(k points) ; Q ligne (k, 2) deja subdivisee, sens direct."""
    Q = np.asarray(Q, float); W = T._dehors(Q, ferme) if W is None else W; k = len(Q); PR = np.broadcast_to(np.asarray(PR, float), (k,) + np.shape(PR)[-2:]); m = PR.shape[1]; V = np.stack([K.point(Q + PR[:, q, :1] * W, PR[:, q, 1]) for q in range(m)], 1)
    return coque(V, fin, ferme, fins, bouts)


def coque(V, fin, ferme=False, fins=None, bouts=True, boucle=True):
    """Solide tendu sur une grille V (k sections, m points de section ferme, 3)."""
    V = np.asarray(V, float); k, m, _ = V.shape; L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.r_[V, V[:1]], axis=0), axis=2).max(1))]; H = np.r_[0, np.cumsum(np.linalg.norm(np.roll(V, -1, 1) - V, axis=2).max(0))]
    F_, U, M_ = [], [], []; ns = m if boucle else m - 1
    for i in range(k if ferme else k - 1):
        j = (i + 1) % k; b = math.floor(L[i] / 90.0) * 500.0
        for q in range(ns):
            r = (q + 1) % m; F_.append((i * m + q, i * m + r, j * m + r, j * m + q)); U.append([(b + L[i], H[q]), (b + L[i], H[q + 1]), (b + L[i + 1], H[q + 1]), (b + L[i + 1], H[q])]); M_.append(fins[q] if fins else fin)
    if not ferme and boucle and bouts:
        for i, sg in ((0, -1), (k - 1, 1)):
            f = [i * m + q for q in range(m)]; c = V[i].mean(0); e1 = _n(V[i][m // 2] - V[i][0]); n_ = np.zeros(3)
            for q in range(m): n_ += np.cross(V[i][q] - c, V[i][(q + 1) % m] - c)
            e2 = np.cross(_n(n_), e1); u = [(9000 + sg * 40 + float((p - c) @ e1), float((p - c) @ e2)) for p in V[i]]; F_.append(tuple(f if sg > 0 else f[::-1])); U.append(u if sg > 0 else u[::-1]); M_.append(fins[0] if fins else fin)
    p = Piece(); return p.ajoute(V.reshape(-1, 3), F_, U, M_)                          # l'orientation est refaite par objet() (coques fermees)


def gobelet(C, z0, z1, fin, trou=None):
    """creux borgne vu de l'interieur : paroi de z0 (fond) a z1 (ouverture) et fond, normales vers le vide ; trou : ouverture laissee dans le fond"""
    C = [tuple(q) for q in C]; C = C if aire(C) > 0 else C[::-1]; m = len(C); p = Piece(); V = [(x, y, z0) for x, y in C] + [(x, y, z1) for x, y in C]; F_, U, a = [], [], 0.0
    for i in range(m):
        j = (i + 1) % m; l = math.dist(C[i], C[j]); F_.append((j, i, m + i, m + j)); U.append([(6000 + a + l, 0), (6000 + a, 0), (6000 + a, z1 - z0), (6000 + a + l, z1 - z0)]); a += l
    p.ajoute(V, F_, U, fin); e = extrusion(C, z0 - 1.0, z0, trous=[trou] if trou else [], fin=fin); n = m + (len(trou) if trou else 0); k = [i for i, f in enumerate(e.f) if all(v < n for v in f)]; f = Piece(); f.v = e.v; f.f = [e.f[i] for i in k]; f.uv = [e.uv[i] for i in k]; f.m = [fin] * len(k); return p + X.propre(f)
