# -*- coding: utf-8 -*-
"""repere.py : du repere H du poste (pouces) vers Blender et vers le jeu, et plans des toles. Sans bpy : marche aussi hors de Blender.

H        : x > 0 vers la gauche de l'avion, y vers le haut, a vers le nez, en POUCES (repere direct).
Blender  : X = x, Y = -a, Z = y, en metres.
Jeu      : glTF X = x, Y = y, Z = a, en metres.
Piece    : repere local en MILLIMETRES. X vers la DROITE de celui qui regarde la piece, Y vers le HAUT, Z vers LUI (sort de la tole).
Plan     : une tole. plan.M(u, v, n) = matrice 4 x 4 qui pose une piece locale (mm) dans H (pouces) au point u (droite), v (haut), n (saillie), en mm."""
import math
import numpy as np

IN = .0254; MM = 1 / 25.4                              # metres par pouce ; pouces par millimetre
VERS_BLENDER = np.array([[1, 0, 0, 0], [0, 0, -1, 0], [0, 1, 0, 0], [0, 0, 0, 1.0]]); B4 = VERS_BLENDER @ np.diag([IN, IN, IN, 1.0]); B4I = np.linalg.inv(B4)
OEIL = np.array([11.4, 25.2, -135.0]); OEIL_JEU = np.array([12.6, 22.3, -142.5]); CAP_JEU, SITE_JEU = -5.4, -6.7; OEIL_DROIT = np.array([-11.4, 25.2, -135.0])      # oeil de la consigne ; oeil regle dans le jeu (lacet et tangage en degres)
PLANCHER = -15.6


def _u(v):
    v = np.asarray(v, float); return v / np.linalg.norm(v)


def h_vers_blender(P):
    """Points H (pouces) -> Blender (metres)."""
    P = np.asarray(P, float); return np.stack([P[..., 0], -P[..., 2], P[..., 1]], -1) * IN


def blender_vers_h(P):
    P = np.asarray(P, float) / IN; return np.stack([P[..., 0], P[..., 2], -P[..., 1]], -1)


def h_vers_jeu(P):
    """Points H (pouces) -> glTF du jeu (metres)."""
    return np.asarray(P, float) * IN


def dir_blender(d):
    """Direction H -> Blender (sans echelle)."""
    d = np.asarray(d, float); return np.stack([d[..., 0], -d[..., 2], d[..., 1]], -1)


def matrice_blender(M):
    """Matrice d'une piece locale (mm -> H pouces) -> matrice d'objet Blender dont la maille est en metres : rotation et place, echelle 1."""
    M = np.asarray(M, float); R = M[:3, :3] / np.linalg.norm(M[:3, :3], axis=0); O = np.eye(4); O[:3, :3] = VERS_BLENDER[:3, :3] @ R; O[:3, 3] = h_vers_blender(M[:3, 3]); return O


def cadre(o, u, v, n):
    """Matrice locale (mm) -> H (pouces) d'origine o et d'axes unitaires u, v, n."""
    M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = np.asarray(u) * MM, np.asarray(v) * MM, np.asarray(n) * MM, o; return M


class Plan:
    """Tole plane. o : origine dans H (pouces) ; v : direction du haut ; n : normale vers l'oeil. u (droite) = v x n."""

    def __init__(self, nom, o, v, n):
        self.nom, self.o, self.v, self.n = nom, np.asarray(o, float), _u(v), _u(n); self.u = np.cross(self.v, self.n)

    def M(self, u=0.0, v=0.0, n=0.0, tourne=0.0):
        """Matrice (mm locaux -> H) au point (u, v, n) ; tourne : rotation de la piece autour de la normale, en degres, sens antihoraire vu de l'oeil."""
        U, V, N, P = self.axes(u, v); c, s = math.cos(math.radians(tourne)), math.sin(math.radians(tourne)); return cadre(P + N * n * MM, U * c + V * s, V * c - U * s, N)

    def axes(self, u, v):
        return self.u, self.v, self.n, self.o + (self.u * u + self.v * v) * MM

    def p(self, u=0.0, v=0.0, n=0.0):
        """Point H (pouces) de coordonnees (u, v, n) en mm."""
        U, V, N, P = self.axes(u, v); return P + N * n * MM

    def uv(self, P):
        """Point H (pouces) -> (u, v, n) en mm sur la tole."""
        d = (np.asarray(P, float) - self.o) / MM; return np.stack([d @ self.u, d @ self.v, d @ self.n], -1)

    def en(self, x=None, y=None, a=None, n=0.0, tourne=0.0):
        """Matrice de pose au point de la tole le plus proche de (x, y, a), comme dans les tableaux de faits_cotes. y ou a peut manquer."""
        if y is None or a is None: u, v = self._manque(x, y, a)
        else: u, v, _ = self.uv((x, y, a))
        return self.M(u, v, n, tourne)

    def _manque(self, x, y, a):
        P0, P1 = self.o, self.o + self.v; k = 1 if a is None else 2; t = ((y if a is None else a) - P0[k]) / (P1[k] - P0[k]); q = P0 + (P1 - P0) * t; q[0] = x; r = self.uv(q); return r[0], r[1]


class BombeAncienne(Plan):
    """Montage d'avant le 28/12/2026 (montants tous paralleles a l'axe : le trace penchait de 0 au centre a 10 degres aux bouts). Garde pour convertir ce qui a ete construit avec. Panneau superieur, bombe suivant x. u = -arc (mm, vers la droite) ; v = s (mm, vers l'arriere et le haut depuis le bas des cadres). arc et s : colonnes de faits_cotes ch. 5."""

    def __init__(self):
        t = math.radians(36.8); super().__init__("superieur", (0, 30.209, -130.913), (0, math.sin(t), -math.cos(t)), (0, -math.cos(t), -math.sin(t))); X = np.linspace(-14, 14, 5601); d = np.stack([np.ones_like(X), -2 * .00883 * X, -2 * .01798 * X], -1); d -= (d @ self.v)[:, None] * self.v; l = np.linalg.norm(d, axis=1); A = np.r_[0, np.cumsum((l[1:] + l[:-1]) / 2 * np.diff(X))]; self._X, self._A = X, (A - np.interp(0, X, A)) / MM

    def _base(self, x):
        return np.array([x, 30.209 - .00883 * x * x, -130.913 - .01798 * x * x])

    def axes(self, u, v):
        x = float(np.interp(-u, self._A, self._X)); d = np.array([1, -2 * .00883 * x, -2 * .01798 * x]); d = _u(d - (d @ self.v) * self.v); U = -d; return U, self.v, np.cross(U, self.v), self._base(x) + self.v * v * MM

    def uv(self, P):
        P = np.asarray(P, float); x = float(P[0]); u, v = -float(np.interp(x, self._X, self._A)), 0.0
        for _ in range(4):                               # projection sur la tole, le long de sa normale
            U, V, N, Q = self.axes(u, v); d = (P - Q) / MM; u += float(d @ U); v += float(d @ V)
        U, V, N, Q = self.axes(u, v); return np.array([u, v, float((P - Q) @ N) / MM])

    def en(self, x=None, y=None, a=None, n=0.0, tourne=0.0):
        u, v, _ = self.uv((x, y, a)); return self.M(u, v, n, tourne)


class Bombe(BombeAncienne):
    """Panneau superieur, meme surface et meme bord avant que BombeAncienne, mais d'equerre partout : u suit la ligne du bas des cadres, v lui est perpendiculaire dans la tole (montants en eventail).
    Mesure du 28/12/2026 sur trois photos calees du vrai 960 (refonte/retours_copie8/plafond) : montants, platine de la balise, touches et textes y sont paralleles entre eux ; platine retrouvee a 26,6 x 43,9 mm (vraie : 26,4 x 43,9) avec des coins droits, contre 27,0 x 45,2 et 95 degres avec l'ancien montage. Les nombres (u, v) gardent leur sens et leurs valeurs."""

    def axes(self, u, v):
        x = float(np.interp(-u, self._A, self._X)); d = np.array([1, -2 * .00883 * x, -2 * .01798 * x]); N = np.cross(-_u(d - (d @ self.v) * self.v), self.v); U = -_u(d); V = np.cross(N, U); return U, V, N, self._base(x) + V * v * MM

    def uv(self, P):
        P = np.asarray(P, float); u, v = -float(np.interp(float(P[0]), self._X, self._A)), 0.0
        for _ in range(9):
            U, V, N, Q = self.axes(u, v); d = (P - Q) / MM; u += float(d @ U); v += float(d @ V)
        U, V, N, Q = self.axes(u, v); return np.array([u, v, float((P - Q) @ N) / MM])


_k = lambda s: ((0, 1, s), (0, s, -1))                 # tole a = a0 + s (y - y0) : haut et normale vers l'oeil
PLANS = {
    "ecran": Plan("ecran", (0, 13.53, -113.18), *_k(.1078)), "bandeau": Plan("bandeau", (0, 19.15, -113.99), *_k(.1078)), "colonne": Plan("colonne", (0, 13.52, -113.12), *_k(.1078)), "bas": Plan("bas", (0, 6.83, -114.58), *_k(.4537)),
    "console_dessus": Plan("console_dessus", (0, 2.24, -120.0), (0, .1642, 1), (0, 1, -.1642)), "console_avant": Plan("console_avant", (0, 3.84, -116.0), (0, 1.2898, 1), (0, 1, -1.2898)),
    "console_arriere": Plan("console_arriere", (0, -2.77, -123.85), (0, 1, 0), (0, 0, -1)), "superieur": Bombe(),
    "disj_plaque": Plan("disj_plaque", (-22.15, -6.3, -119.4), (-.80, 8.40, 0), (8.40, .80, 0)), "disj_bande": Plan("disj_bande", (-23.08, -1.16, -119.4), (-.76, 1.04, 0), (1.04, .76, 0))}


def controle(f="H:/TBM 980/TBM 960/TBM projet tempo/cockpit/faits/faits_cotes.json"):
    """Ecart entre les places de faits_cotes.json et les plans d'ici, plan par plan (mm)."""
    import json, collections
    j = json.load(open(f, encoding="utf-8")); R = collections.defaultdict(list); E = j.get("elements") or j.get("pieces") or next(v for v in j.values() if isinstance(v, list) and len(v) > 200)
    for e in E:
        if not all(isinstance(e.get(k), (int, float)) for k in ("x", "y", "a")): continue
        P = (e["x"], e["y"], e["a"]); d = {n: abs(float(p.uv(P)[2])) for n, p in PLANS.items()}; n = min(d, key=d.get); R[str(e.get("plan"))].append((n, d[n]))
    for k, L in sorted(R.items()): print("%-28s %3d places  plan le plus proche : %-60s ecart moyen %.2f mm, pire %.2f" % (k, len(L), dict(collections.Counter(n for n, _ in L).most_common(3)), np.mean([d for _, d in L]), max(d for _, d in L)))


if __name__ == "__main__":
    for n, p in PLANS.items(): assert abs(np.linalg.det(p.M(10, 20)[:3, :3]) / MM ** 3 - 1) < 1e-9, n
    U, V, N, P = PLANS["superieur"].axes(-260.7, 32.6); print("TEST attendu 10.04 30.09 -133.75 ; trouve", np.round(P, 2)); controle()
