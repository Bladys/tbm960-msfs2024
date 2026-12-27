# -*- coding: utf-8 -*-
"""Pose des bandes de tole (rubans.py, planche commun/tole) sur les peaux deja construites, avec les normales exactes de la surface lisse : le relief se voit dans un reflet, pas la bande.

  sol = Sol([objet, ...])                     facettes sur lesquelles les bandes s'appuient (dehors des toles)
  Pose(sol, normale)                          chantier : .ligne(P, "joint_tole"), .rang(P, "rivets_peau_19"), .vis([p, ...], "vis_peinte_4") ; une bande s'arrete devant celles qui sont deja posees
  .objet("PEAU_JOINTS_AV")                    objet Blender pret pour pieces() ; .lettre : planche

Chaque bande a un point a chaque changement de facette, et seulement la : elle ne plonge jamais sous la tole (decollement .006 po = 0,15 mm, ecart au plus .0015 po)."""
import math
import numpy as np
import rubans as RB
import tolerie as T
import surface_fuselage as S
import surface_lisse as SL
import maille_peau as MP

IN = .0254; LEVE = .006


def angle_de(P):
    """(theta, a) d'un point voisin de la peau."""
    P = np.asarray(P, float); return np.arctan2(P[..., 0], P[..., 1] - S.YC(P[..., 2])), P[..., 2]


def normale_peau(P): t, a = angle_de(P); return SL.normale(t, a)


class Carte(T.Carte):
    """carte (u, a) posee sur la surface reellement maillee (maille_peau.surface) et non sur S : pour toute piece qui touche la peau avant, jusqu'a 2,5 mm plus loin au coin du pare-brise."""

    def point(self, P, d=0.0): P = np.asarray(P, float).reshape(-1, 2); return MP.surface(T.tour(self.theta(P[:, 0], P[:, 1])), P[:, 1], d)

    def normale(self, P): P = np.asarray(P, float).reshape(-1, 2); return SL.normale(T.tour(self.theta(P[:, 0], P[:, 1])), P[:, 1])


def lisse(k): c = Carte(); c.t0 = k.t0; return c


def recale(o, seuil=.9995):
    """piece faite par tolerie.tole sur S : la remet sur la surface maillee. Sommets deplaces de l'ecart entre les deux surfaces, le long du rayon ; coins dont la normale est celle de S (dehors ou dos) : normale de la surface lisse. Rend l'objet."""
    me = o.data; n = len(me.vertices); c = np.empty(3 * n); me.vertices.foreach_get("co", c); c = c.reshape(-1, 3) / IN; V = np.c_[c[:, 0], c[:, 2], -c[:, 1]]; t, a = angle_de(V); e = MP.rayon(t, a) - S.rayon(np.abs(t), a); V = V + e[:, None] * np.stack([np.sin(t), np.cos(t), 0 * t], 1); me.vertices.foreach_set("co", (np.c_[V[:, 0], -V[:, 2], V[:, 1]] * IN).ravel())
    l = np.empty(len(me.loops), int); me.loops.foreach_get("vertex_index", l); N = np.empty(3 * len(l)); me.corner_normals.foreach_get("vector", N); N = N.reshape(-1, 3); N = np.c_[N[:, 0], N[:, 2], -N[:, 1]]; A, B = S.normale(t, a)[l], SL.normale(t, a)[l]; s = (N * A).sum(1); m = np.abs(s) > seuil; N[m] = np.sign(s[m])[:, None] * B[m]; me.normals_split_custom_set(np.c_[N[:, 0], -N[:, 2], N[:, 1]].tolist()); me.update(); o["normales"] = "champ"; return o


def poser_normales(o, seuil=.9995):
    """seulement les normales : pour les portes, posees par leurs auteurs sur S. Leurs reflets se raccordent alors a ceux de la peau, sans deplacer un point."""
    me = o.data; n = len(me.vertices); c = np.empty(3 * n); me.vertices.foreach_get("co", c); c = c.reshape(-1, 3) / IN; t, a = angle_de(np.c_[c[:, 0], c[:, 2], -c[:, 1]]); l = np.empty(len(me.loops), int); me.loops.foreach_get("vertex_index", l); N = np.empty(3 * len(l)); me.corner_normals.foreach_get("vector", N); N = N.reshape(-1, 3); N = np.c_[N[:, 0], N[:, 2], -N[:, 1]]; A, B = S.normale(t, a)[l], SL.normale(t, a)[l]; s = (N * A).sum(1); m = np.abs(s) > seuil; N[m] = np.sign(s[m])[:, None] * B[m]
    me.normals_split_custom_set(np.c_[N[:, 0], -N[:, 2], N[:, 1]].tolist()); me.update(); o["normales"] = "champ"; return int(m.sum())


class Sol:
    def __init__(self, objets, garde=None):
        """garde(objet, face) : faces a prendre ; par defaut le dehors des toles (ilots d'UV de moins de 1000 po)."""
        from mathutils.bvhtree import BVHTree
        V, Fa, k = [], [], 0
        for o in objets:
            me = o.data; c = np.empty(3 * len(me.vertices)); me.vertices.foreach_get("co", c); c = c.reshape(-1, 3) / IN; V.append(np.c_[c[:, 0], c[:, 2], -c[:, 1]]); uv = me.uv_layers[0].data
            Fa += [tuple(i + k for i in p.vertices) for p in me.polygons if (garde(o, p) if garde else uv[p.loop_start].uv[0] < 1000)]; k += len(c)
        # deux triangles par quadrangle, comme dans le jeu : la diagonale compte
        self.V = np.concatenate(V); tr = [];
        for f in Fa: tr += [f] if len(f) == 3 else [(f[0], f[1], f[2]), (f[0], f[2], f[3])]
        self.F = np.array(tr); self.t = BVHTree.FromPolygons(self.V.tolist(), self.F.tolist())

    def sur(self, p):
        q, n, i, d = self.t.find_nearest(p); return np.array(q), i, d

    def ligne(self, P, tol=.0012, fin=.12, ecart=.12):
        """points de la polyligne P poses sur les facettes, un a chaque changement de facette ; rend une liste de morceaux (la ligne est coupee la ou il n'y a pas de tole)."""
        P = np.asarray(P, float); L = RB.longueurs(P); n = max(2, int(math.ceil(L[-1] / fin))); s = np.linspace(0, L[-1], n + 1); f = lambda x: np.array([np.interp(x, L, P[:, i]) for i in range(3)]); R, m = [], []; g0 = None
        for x in s:
            q, i, d = self.sur(f(x))
            if d > ecart:
                if len(m) > 1: R.append(m)
                m, g0 = [], None; continue
            if g0 is not None and i != g0[1]:       # changement de facette : le point de passage, par dichotomie
                a, b = g0[0], x
                for _ in range(9):
                    c = (a + b) / 2; z, k, _ = self.sur(f(c)); a, b = (c, b) if k == g0[1] else (a, c)
                m.append(self.sur(f((a + b) / 2))[0])
            m.append(q); g0 = (x, i)
        if len(m) > 1: R.append(m)
        return [simplifie(np.array(m), tol) for m in R]


def simplifie(P, tol):
    """garde les points utiles (Douglas et Peucker)."""
    g = np.zeros(len(P), bool); g[[0, -1]] = True; pile = [(0, len(P) - 1)]
    while pile:
        a, b = pile.pop()
        if b - a < 2: continue
        d = P[b] - P[a]; l = float(np.linalg.norm(d)); q = P[a + 1:b] - P[a]; e = np.linalg.norm(np.cross(q, d / l), axis=1) if l > 1e-9 else np.linalg.norm(q, axis=1); i = int(e.argmax())
        if e[i] > tol: g[a + 1 + i] = True; pile += [(a, a + 1 + i), (a + 1 + i, b)]
    return P[g]


class Pose:
    def __init__(self, sol, normale=normale_peau, leve=LEVE):
        self.sol, self.normale, self.leve = sol, normale, leve; self.p = {}; self.lon = {}; self.occ = np.zeros((0, 4))          # occ : points des bandes posees et leur demi-largeur

    def libre(self, P, l, sauf=0):
        """vrai la ou une bande de demi-largeur l tient a cote de celles deja posees."""
        if not len(self.occ): return np.ones(len(P), bool)
        g = np.ones(len(P), bool); O = self.occ; lo, hi = P.min(0) - .5, P.max(0) + .5; O = O[((O[:, :3] > lo) & (O[:, :3] < hi)).all(1)]
        for k in range(0, len(P), 400):
            if len(O): g[k:k + 400] = (np.linalg.norm(P[k:k + 400, None] - O[None, :, :3], axis=2) - O[None, :, 3]).min(1) > l
        return g

    def prend(self, P, l): q = RB.repartit(P, .10); self.occ = np.r_[self.occ, np.c_[q, np.full(len(q), l)]]

    def _ajoute(self, r, bande): k = RB.B[bande].get("lettre") or ("U" if RB.B[bande]["decal"] else "R"); self.p[k] = self.p[k] + r if k in self.p else r

    def morceaux(self, P, l, mini, bout=False):
        """decoupe la ligne devant les bandes deja posees. bout : joint ou cordon, ses extremites vont toucher la bande rencontree."""
        Q = RB.repartit(P, .08); g = self.libre(Q, l + .01); s = np.split(np.arange(len(Q)), np.nonzero(np.diff(g.astype(int)))[0] + 1); R = []
        if bout: pres = self.libre(Q, .012)
        for i in s:
            if not g[i[0]] or len(i) < 3 or RB.longueurs(Q[i])[-1] <= mini: continue
            a, b = i[0], i[-1]
            if bout:                                # les deux bouts avancent jusqu'au bord transparent de l'autre bande, pas au-dela
                n = int(1.6 * l / .08) + 1; k = 0
                while k < n and a > 0 and pres[a - 1]: a -= 1; k += 1
                k = 0
                while k < n and b < len(Q) - 1 and pres[b + 1]: b += 1; k += 1
            R.append(Q[a:b + 1])
        return R

    def ligne(self, P, bande, mini=1.0, ferme=False, effile=0.0):
        """joint ou cordon continu. effile : longueur sur laquelle un bout libre (qui ne touche aucune autre bande) se referme en pointe ; sans cela la gorge s'arrete net et son bout brille."""
        l = RB.B[bande]["haut_mm"] / 25.4 / 2
        for Q in ([P] if ferme else self.morceaux(P, l, mini, True)):
            for R in self.sol.ligne(np.r_[Q, Q[:1]] if ferme else Q):
                if RB.longueurs(R)[-1] < mini: continue
                r = None
                if effile and not ferme:
                    x = RB.longueurs(R); lib = self.libre(R[[0, -1]], .15); e = min(effile, x[-1] / 3)
                    if lib.any():
                        s = np.unique(np.r_[x, e, x[-1] - e]); R = np.stack([np.interp(s, x, R[:, i]) for i in range(3)], 1); k = np.minimum(np.clip(s / e, .06, 1) if lib[0] else 1.0, np.clip((s[-1] - s) / e, .06, 1) if lib[1] else 1.0); r = RB.ruban(R, self.normale(R), bande, leve=self.leve); V = np.asarray(r.v, float).reshape(len(R), 2, 3); c = V.mean(1, keepdims=True); r.v = (c + (V - c) * np.reshape(k, (-1, 1, 1))).reshape(-1, 3)
                self._ajoute(RB.ruban(R, self.normale(R), bande, leve=self.leve) if r is None else r, bande); self._note(bande, R)
            self.prend(np.r_[Q, Q[:1]] if ferme else Q, l)

    def rang(self, P, bande, mini=2.2, marge=.0):
        """rang de vis ou de rivets : la longueur tombe juste sur un nombre entier de motifs, aucun n'est coupe."""
        b = RB.B[bande]; l = b["haut_mm"] / 25.4 / 2; pas = b["tuile_mm"] / b["motifs"] / 25.4
        for Q in self.morceaux(P, l, mini):
            L = RB.longueurs(Q)[-1] - 2 * marge; n = int(L // pas)
            if n < 2: continue
            d = marge + (L - n * pas) / 2; Q = T_au_long(Q, d, d + n * pas)
            for R in self.sol.ligne(Q): self._ajoute(RB.ruban(R, self.normale(R), bande, leve=self.leve), bande); self._note(bande, R)
            self.prend(Q, l)

    def vis(self, P, bande, cote=None, normales=None):
        """tetes isolees. P : points voisins de la peau."""
        l = (cote or RB.B[bande]["haut_mm"]) / 25.4 / 2; Q = []
        for i, p in enumerate(np.asarray(P, float)): q, _, d = self.sol.sur(p); Q.append(q)
        Q = np.array(Q); N = self.normale(Q) if normales is None else np.asarray(normales, float); self._ajoute(RB.pastille([(q, n) for q, n in zip(Q, N)], bande, cote=cote, leve=self.leve), bande); self.occ = np.r_[self.occ, np.c_[Q, np.full(len(Q), l)]]; self._note(bande, None, len(Q))

    def _note(self, bande, R, n=None): x = self.lon.setdefault(bande, [0, 0.0, 0]); x[0] += n or 1; x[1] += 0 if R is None else RB.longueurs(R)[-1]; x[2] += 2 * n if n else 2 * (len(R) - 1)

    def objet(self, nom, lettre="H"):
        """un objet par planche ; normales de la surface lisse a chaque coin."""
        p = self.p.get(lettre)
        if p is None: return None
        N = self.normale(p.v); F = [tuple(f) for f in p.f]; o = T._objet(nom, p.v, F, N[np.concatenate([np.array(f) for f in F])], np.array([q for u in p.uv for q in u]), p.m); o["ouvert"] = 1; o["bande"] = 1; return o

    def affleure(self):
        """remonte les bords qui plongent sous la tole la ou la bande suit une pliure creuse (couture du pare-brise) : la bande est plate, sa largeur passait sous les deux pans."""
        n = 0
        for p in self.p.values():
            V = np.array(p.v, float); t = self.sol.V[self.sol.F]; N = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12)
            for _ in range(2):
                for j, v in enumerate(V):
                    q, i, d = self.sol.sur(v)
                    if d > .2: continue
                    m = N[i] if N[i] @ self.normale(q[None])[0] > 0 else -N[i]; h = float((v - q) @ m)
                    if h < self.leve - 1e-4: V[j] = v + (self.leve - h) * m; n += 1
            p.v = V
        return n

    def bilan(self): return " ; ".join("%s %d x, %.0f po, %d triangles" % (b, *x) for b, x in self.lon.items())


def T_au_long(P, s0, s1):
    """morceau de la ligne entre les abscisses s0 et s1."""
    L = RB.longueurs(P); m = (L > s0 + 1e-6) & (L < s1 - 1e-6); f = lambda s: np.array([np.interp(s, L, P[:, i]) for i in range(3)]); return np.r_[f(s0)[None], P[m], f(s1)[None]]
