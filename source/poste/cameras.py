# -*- coding: utf-8 -*-
"""Cameras tirees au hasard la ou un joueur peut se mettre, et comptage des pixels que recoit chaque triangle."""
import os, subprocess
import numpy as np
import scene as S

SOL = -1.372                                          # metres, sous l'axe de l'helice, train sorti


def camera(oeil, vise, champ):
    """champ : tangente du demi-angle de vue."""
    a = vise - oeil; a /= np.linalg.norm(a, axis=1)[:, None]; h = np.tile([0., 1, 0], (len(a), 1)); h[np.abs(a[:, 1]) > .98] = (0, 0, 1); r = np.cross(a, h); r /= np.linalg.norm(r, axis=1)[:, None]; return np.c_[oeil, a, r, champ].astype(np.float32)


_PROFIL = None


def profil():
    """Rayon de l'enveloppe fermee du nez (capot, cone, avant du fuselage), par tranche de 4 cm le long du nez et par secteur de 5 degres : dedans, personne ne regarde."""
    global _PROFIL
    if _PROFIL is None:
        s = S.Scene(); s.ajoute("TBM960_CAPOT", 1, sans=("TIRANT_G", "TIRANT_D")); s.ajoute("TBM960_HELICE", 1, seulement=("CONE_HELICE",)); s.ajoute("TBM960_FUSELAGE", 2); X = np.vstack(s.P).reshape(-1, 3, 3).astype(float); X = X[X[:, :, 2].min(1) > -3.6]
        g = np.random.default_rng(0).dirichlet((1, 1, 1), 12); X = np.vstack([np.vstack([X[:, 0], X[:, 1], X[:, 2]]), np.einsum("kb,tbd->tkd", g, X).reshape(-1, 3)]); X = X[(X[:, 2] > -3.6) & (X[:, 1] < .62)]
        i = ((X[:, 2] + 3.6) / .04).astype(int); j = ((np.degrees(np.arctan2(X[:, 1], X[:, 0])) + 180) / 5).astype(int) % 72; R = np.zeros((120, 72)); np.maximum.at(R, (i, j), np.hypot(X[:, 0], X[:, 1])); Q = R.copy()
        for a in (-1, 0, 1):
            for b in (-1, 0, 1): Q = np.maximum(Q, np.roll(np.roll(R, a, 0), b, 1))
        _PROFIL = Q
    return _PROFIL


def dehors(o, marge=.02):
    R = profil(); i = np.clip(((o[:, 2] + 3.6) / .04).astype(int), 0, 119); j = ((np.degrees(np.arctan2(o[:, 1], o[:, 0])) + 180) / 5).astype(int) % 72; return (np.hypot(o[:, 0], o[:, 1]) > R[i, j] + marge) | (o[:, 2] > .62)


def autour(n, g, rayon, axe, elev, vise_z, vise_r, champ, sol=True):
    """Yeux a une distance rayon (min, max) de l'axe du moteur, a la place axe (min, max) le long du nez, elevation elev en degres (0 = a l'horizontale, 90 = au-dessus), des deux cotes."""
    L = []
    while sum(map(len, L)) < n:
        r = np.exp(g.uniform(np.log(rayon[0]), np.log(rayon[1]), n)); e = np.radians(g.uniform(*elev, n)); s = np.where(g.random(n) < .5, 1, -1); o = np.c_[s * r * np.cos(e), r * np.sin(e), g.uniform(*axe, n)]
        if sol: o = o[o[:, 1] > SOL + .05]
        L.append(o[dehors(o)])
    o = np.vstack(L)[:n]; a = g.uniform(0, 2 * np.pi, n); q = vise_r * np.sqrt(g.random(n)); v = np.c_[q * np.cos(a), q * np.sin(a) - .05, g.uniform(*vise_z, n)]; return camera(o, v, g.uniform(*champ, n))


def dessous(n, g, champ=(.12, .55), sol=True):
    """Yeux sous le nez, autour de l'ouverture du puits de train avant (de -1,1 a -2,3 m), qui regardent dedans."""
    o = np.c_[g.normal(0, .55, 3 * n), g.uniform(SOL + .04, -.55, 3 * n), g.uniform(-3.4, .3, 3 * n)]; o = o[dehors(o)][:n]; assert len(o) == n; v = np.c_[g.uniform(-.24, .24, n), g.uniform(-.62, -.40, n), g.uniform(-2.35, -1.05, n)]; return camera(o, v, g.uniform(*champ, n))


def bouches(n, g, points, dist=(.15, 1.6), champ=(.03, .30)):
    """Yeux devant des ouvertures : points = liste de (centre, direction vers l'exterieur, ouverture du cone en degres, rayon de l'ouverture)."""
    out = []
    for c, d, cone, r in points:
        m = n // len(points); d = np.asarray(d, float) / np.linalg.norm(d); x = np.cross(d, (0, 1, 0) if abs(d[1]) < .9 else (1, 0, 0)); x /= np.linalg.norm(x); y = np.cross(d, x); co = g.uniform(np.cos(np.radians(cone)), 1, m); si = np.sqrt(1 - co ** 2); a = g.uniform(0, 2 * np.pi, m); D = d * co[:, None] + x * (si * np.cos(a))[:, None] + y * (si * np.sin(a))[:, None]
        b = g.uniform(0, 2 * np.pi, m); q = r * np.sqrt(g.random(m)); v = np.asarray(c, float) + x * (q * np.cos(b))[:, None] + y * (q * np.sin(b))[:, None]; L = np.exp(g.uniform(np.log(dist[0]), np.log(dist[1]), m)); out.append(camera(v + D * L[:, None], v, g.uniform(*champ, m)))
    return np.vstack(out)


def vues(nom, sc, K, cote=200, fils=5, retire=None, garde=False):
    """Pixels par triangle, puis pixels sur un triangle retire et pixels sur les cibles, par camera."""
    t, d = sc.ecrit(nom, retire); f, s = os.path.join(S.TRAVAIL, nom + ".cam"), os.path.join(S.TRAVAIL, nom + ".vu"); open(f, "wb").write(np.int32(len(K)).tobytes() + K.astype(np.float32).tobytes())
    r = subprocess.run([os.path.join(S.ICI, "rayons.exe"), "vues", t, d, s, f, str(cote), str(fils)], capture_output=True, text=True, encoding="cp850"); print("  ", nom, ":", r.stdout.strip().replace("\n", " | "), r.stderr[-400:], flush=True); assert r.returncode == 0
    v = np.fromfile(s, np.int32); c = np.fromfile(s + ".cam", np.int32).reshape(4, -1)
    if garde: garde[0] = np.fromfile(s + ".trou", np.int32)      # par triangle retire : 4 par pixel de trou, 1 par pixel de creux
    for q in (t, d, f, s, s + ".cam", s + ".trou"): os.remove(q)
    return v, c      # c : par camera, pixels sur un triangle retire, sur les cibles, sur un trou (rien derriere), sur un creux (autre piece a plus de 5 cm derriere)
