# -*- coding: utf-8 -*-
"""Choix des triangles a garder, d'apres les pixels comptes par compte.py.
On garde ce qui se voit, plus une rangee autour ; on retire ce que personne ne voit, puis les petites pieces entieres qui ne montrent presque rien pour ce qu'elles coutent."""
import os, sys
import numpy as np
import scene as S
from gltf_np import Modele


def soude(P, pas=1e-5):
    """Numero de sommet par position (les sommets dedoubles par les UV ou les normales sont reunis)."""
    _, i = np.unique(np.round(P / pas).astype(np.int64), axis=0, return_inverse=True); return i.ravel()


def composantes(I, n):
    """Numero de morceau de chaque triangle ; I : sommets soudes par triangle."""
    l = np.arange(n)
    while True:
        m = l[I].min(1); q = l.copy()
        for k in range(3): np.minimum.at(q, l[I[:, k]], m)
        while True:
            r = q[q]
            if (r == q).all(): break
            q = r
        if (q == l).all(): break
        l = q[l]
    _, c = np.unique(l[I[:, 0]], return_inverse=True); return c.ravel()


class Piece:
    """Une primitive d'un noeud, avec ses pixels."""

    def __init__(self, m, i, k, px):
        self.cle, self.nom = (i, k), m.N[i]["name"]; p = m.j["meshes"][m.N[i]["mesh"]]["primitives"][k]; self.mat = m.j["materials"][p["material"]]["name"]; P = m.lit(p["attributes"]["POSITION"]).astype(float); I = m.lit(p["indices"]).astype(np.int64).reshape(-1, 3); s = soude(P); self.S = s[I]; self.n = int(s.max()) + 1; self.px = px.astype(np.int64)
        Q = P[I]; self.aire = np.linalg.norm(np.cross(Q[:, 1] - Q[:, 0], Q[:, 2] - Q[:, 0]), axis=1) / 2 / .0254 ** 2; self.c = composantes(self.S, self.n); self.nc = int(self.c.max()) + 1; lo, hi = np.full((self.nc, 3), 1e9), np.full((self.nc, 3), -1e9)
        for a in range(3): np.minimum.at(lo, self.c, Q[:, a]); np.maximum.at(hi, self.c, Q[:, a])
        self.taille = np.linalg.norm(hi - lo, axis=1) / .0254; self.lo, self.hi = lo / .0254, hi / .0254

    def voisins(self, g):
        """Triangles qui touchent un triangle choisi par un sommet."""
        v = np.zeros(self.n, bool); v[self.S[g].ravel()] = True; return v[self.S].any(1)

    def choisit(self, vu=1, ferme=3, anneau=3):
        """vu : pixels a partir desquels un triangle est garde ; anneau : pixels a partir desquels ses voisins le sont aussi ; ferme : tours de comblement des trous d'un triangle."""
        g = self.px >= vu; g |= self.voisins(self.px >= anneau) & (self.px >= 0) if anneau else False
        E = np.sort(np.stack([self.S, np.roll(self.S, -1, 1)], 2).reshape(-1, 2), 1); _, e = np.unique(E[:, 0] * self.n + E[:, 1], return_inverse=True); e = e.reshape(-1, 3); ne = int(e.max()) + 1
        for _ in range(ferme):
            v = np.bincount(e[g].ravel(), minlength=ne); w = (v[e] > 0).sum(1); h = g | (w >= 2)
            if (h == g).all(): break
            g = h
        return g
