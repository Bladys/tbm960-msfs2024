# -*- coding: utf-8 -*-
"""Volumes de collision du TBM 960, calcules sur les modeles glTF sources (lus, jamais modifies).

volumes(modele, noeuds) rend une liste de dictionnaires :
  nom      nom du noeud a creer (TBM960_COL_...)
  porteur  noeud existant qui portera ce noeud : le volume suit donc ses animations
  pose     instants d'animation (secondes) dans lesquels V est exprime
  V, F     sommets en pouces (repere H : x a gauche, y en haut, a vers le nez) et triangles, solides fermes, faces vers l'exterieur
noeuds : noms des noeuds du fichier vise ; un ouvrant absent (dernier niveau de detail) est fondu dans le volume fixe, porte fermee.

Methode : la peau est relevee par des coupes du modele LOD0 ; chaque grand volume est une grille deformee dont les cases sont pleines ou vides
(portes, soute, cabine, puits), et seules les faces entre une case pleine et une case vide sont gardees : le resultat est ferme par construction.

  python volumes.py            resume de tous les volumes
"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))      # gltf_np.py
from gltf_np import Modele

MODELES = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "projet", "model"))
PO = .0254
R = .8            # retrait sous la peau du fuselage et du capot : la peau visible reste devant pour la souris
RA = .3           # retrait sous la peau des ailes et des empennages
ARETE = 31.5      # arete la plus longue admise : 80 cm
SUR = {}          # memoire des modeles lus
PANNEAUX = {}     # memoire des panneaux de porte
CELLULE = ("TBM960_FUSELAGE", "TBM960_EMPENNAGE", "TBM960_PORTES")      # le fuselage, en trois modeles de meme origine : une seule peau a relever (TBM960_CABINE n'a pas de volume : le plancher est dans la coque)
CONNUS = CELLULE + ("TBM960_CAPOT", "TBM960_HELICE", "TBM960_TRAIN", "TBM960_TRAIN_GAUCHE", "TBM960_TRAIN_DROIT", "TBM960_AILE_GAUCHE", "TBM960_AILE_DROITE", "TBM960_GROUPE_PARC")


# ---------------------------------------------------------------- releve de la peau
def lu(modele):
    if modele not in SUR: SUR[modele] = Modele(os.path.join(MODELES, modele + "_LOD0.gltf"))
    return SUR[modele]


class Peau:
    """Triangles visibles d'un modele, ou de plusieurs de meme origine (LOD0), dans une pose, en pouces ; coupes par un plan et bords de coupe."""

    def __init__(self, modele, garde, pose=None):
        T = [X[I] / PO for m in ([modele] if isinstance(modele, str) else modele) for n, c, ma, X, I in lu(m).morceaux(pose) if garde(n) and "ASOBO_material_invisible" not in ma.get("extensions", {})]
        self.T = np.concatenate(T); self.lo, self.hi = self.T.min(1), self.T.max(1); self.coupes = {}

    def coupe(self, axe, v):
        k = (axe, round(float(v), 3))
        if k not in self.coupes:
            T = self.T[(self.lo[:, axe] < v) & (self.hi[:, axe] > v)]; d = T[:, :, axe] - v; s = d > 0
            seul = np.where(s.sum(1) == 1, s.argmax(1), (~s).argmax(1)); r = np.arange(len(T)); a, b = (seul + 1) % 3, (seul + 2) % 3
            with np.errstate(divide="ignore", invalid="ignore"):
                A = T[r, seul] + (T[r, a] - T[r, seul]) * (d[r, seul] / (d[r, seul] - d[r, a]))[:, None]; B = T[r, seul] + (T[r, b] - T[r, seul]) * (d[r, seul] / (d[r, seul] - d[r, b]))[:, None]
            self.coupes[k] = A, B
        return self.coupes[k]

    def bout(self, axe, v, ligne, w, sens, mini=-1e9, maxi=1e9, de=.5):
        """Point extreme de la peau dans la coupe axe = v, sur la droite ligne = w, vers sens. Mediane de 15 mesures voisines : joints, antennes et tiges sont ecartes."""
        r = 3 - axe - ligne; L = []
        for dv in (-de, -de / 2, 0, de / 2, de):
            A, B = self.coupe(axe, v + dv)
            for dw in (-.2, 0, .2):
                p, q = A[:, ligne] - w - dw, B[:, ligne] - w - dw; k = p * q < 0; x = A[k, r] + (B[k, r] - A[k, r]) * p[k] / (p[k] - q[k]); x = x[(x > mini) & (x < maxi)]
                if len(x): L.append(x.max() if sens > 0 else x.min())
        return float(np.median(L)) if len(L) >= 3 else None

    def appui(self, axe, v, dire, boite):
        """Point de la coupe le plus avance dans la direction dire (deux composantes des axes restants), dans la fenetre boite."""
        u, w = [k for k in range(3) if k != axe]; L = []
        for dv in (-.5, -.25, 0, .25, .5):
            P = np.concatenate(self.coupe(axe, v + dv))[:, [u, w]]; P = P[(P[:, 0] > boite[0]) & (P[:, 0] < boite[1]) & (P[:, 1] > boite[2]) & (P[:, 1] < boite[3])]
            if len(P): L.append(P[(P @ np.asarray(dire)).argmax()])
        return np.median(L, 0)

    def corde(self, axe, v, epais, fen, de=.3):
        """Bords avant et arriere (a maxi, a mini) de la coupe axe = v, limites a |epaisseur| dans epais et a dans fen."""
        t = 1 - axe; L = []
        for dv in (-de, -de / 2, 0, de / 2, de):
            P = np.concatenate(self.coupe(axe, v + dv)); P = P[(P[:, t] > epais[0]) & (P[:, t] < epais[1]) & (P[:, 2] > fen[0]) & (P[:, 2] < fen[1])]
            if len(P): L.append((P[:, 2].max(), P[:, 2].min()))
        return np.median(L, 0)


# ---------------------------------------------------------------- fabrication des solides
def grille(P, S=None, tour=False):
    """Surface fermee des cases pleines S (ni, nj, nk) d'une grille de points P. tour : la direction j se referme."""
    P = np.asarray(P, float); S = np.ones((P.shape[0] - 1, P.shape[1] - (0 if tour else 1), P.shape[2] - 1), bool) if S is None else np.asarray(S, bool)
    ni, nj, nk = S.shape; J = P.shape[1]; assert P.shape[:3] == (ni + 1, nj if tour else nj + 1, nk + 1), (P.shape, S.shape)
    n = lambda i, j, k: (i * J + (j % J if tour else j)) * (nk + 1) + k
    plein = lambda i, j, k: 0 <= i < ni and 0 <= k < nk and (tour or 0 <= j < nj) and S[i, j % nj, k]
    Q = []
    for i, j, k in np.argwhere(S):
        if not plein(i - 1, j, k): Q.append((n(i, j, k), n(i, j, k + 1), n(i, j + 1, k + 1), n(i, j + 1, k)))
        if not plein(i + 1, j, k): Q.append((n(i + 1, j, k), n(i + 1, j + 1, k), n(i + 1, j + 1, k + 1), n(i + 1, j, k + 1)))
        if not plein(i, j - 1, k): Q.append((n(i, j, k), n(i + 1, j, k), n(i + 1, j, k + 1), n(i, j, k + 1)))
        if not plein(i, j + 1, k): Q.append((n(i, j + 1, k), n(i, j + 1, k + 1), n(i + 1, j + 1, k + 1), n(i + 1, j + 1, k)))
        if not plein(i, j, k - 1): Q.append((n(i, j, k), n(i, j + 1, k), n(i + 1, j + 1, k), n(i + 1, j, k)))
        if not plein(i, j, k + 1): Q.append((n(i, j, k + 1), n(i + 1, j, k + 1), n(i + 1, j + 1, k + 1), n(i, j + 1, k + 1)))
    return facettes(P.reshape(-1, 3), Q)


def facettes(V, Q):
    """Sommets confondus reunis, quadrilateres coupes par la diagonale la plus sortante, triangles nuls retires, faces vers l'exterieur."""
    c, inv = np.unique(np.round(V, 3), axis=0, return_inverse=True); inv = inv.ravel(); F = []
    for q in Q:
        q = [int(inv[x]) for x in q]
        if len(q) == 3: F.append(q); continue
        a, b, d, e = (c[x] for x in q); m = np.cross(d - a, e - b)
        F += [[q[0], q[1], q[2]], [q[0], q[2], q[3]]] if ((a + d) / 2 - (b + e) / 2) @ m >= 0 else [[q[1], q[2], q[3]], [q[1], q[3], q[0]]]
    F = [f for f in F if len(set(f)) == 3]; vus = {}
    for f in F: k = f.index(min(f)); f = tuple(f[k:] + f[:k]); vus[f] = vus.get(f, 0) + 1
    F = [f for f, m in vus.items() for _ in range(max(0, m - vus.get((f[0], f[2], f[1]), 0)))]       # deux faces dos a dos s'annulent
    F = np.array(F, int); u, F = np.unique(F, return_inverse=True); V, F = c[u], F.reshape(-1, 3)
    if np.einsum("ij,ij->i", V[F[:, 0]], np.cross(V[F[:, 1]], V[F[:, 2]])).sum() < 0: F = F[:, ::-1]
    return V, F


def boite(x0, x1, y0, y1, a0, a1, n=(1, 1, 1)):
    x, y, a = (np.linspace(p, q, k + 1) for (p, q), k in zip(((x0, x1), (y0, y1), (a0, a1)), n))
    return grille(np.stack(np.meshgrid(x, y, a, indexing="ij"), -1))


def prisme(C, D):
    """Solide entre deux contours de memes sommets, C et D (n x 3), chacun plan ou presque ; bouts decoupes par oreilles."""
    C, D = np.asarray(C, float), np.asarray(D, float); n = len(C); Q = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    N = sum(np.cross(C[i], C[(i + 1) % n]) for i in range(n)); u = np.linalg.svd(C - C.mean(0))[2][:2]; p = C @ u.T
    if np.cross(u[0], u[1]) @ N < 0: p = p * [1, -1]
    L = list(range(n)); T = []; cr = lambda a, b, c: (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    while len(L) > 3:
        for k in range(len(L)):
            a, b, c = L[k - 1], L[k], L[(k + 1) % len(L)]
            if cr(p[a], p[b], p[c]) > 1e-9 and not any(cr(p[a], p[b], p[o]) >= 0 and cr(p[b], p[c], p[o]) >= 0 and cr(p[c], p[a], p[o]) >= 0 for o in L if o not in (a, b, c)): T.append((a, b, c)); L.pop(k); break
        else: raise ValueError("contour croise")
    T.append(tuple(L)); return facettes(np.concatenate([C, D]), Q + [t[::-1] for t in T] + [tuple(n + x for x in t) for t in T])


def roue(cx, cy, ca, r, x0, x1, n=12):
    t = (np.arange(n) + .5) / n * 2 * np.pi; P = np.zeros((2, n, 2, 3))
    for i, x in enumerate((x0, x1)): P[i, :, 0] = (x, cy, ca); P[i, :, 1] = np.c_[np.full(n, x), cy + r * np.sin(t), ca + r * np.cos(t)]
    return grille(P, tour=True)


def affine(V, F, maxi):
    """Coupe en deux toute arete plus longue que maxi (la documentation signale des collisions mal vues entre sommets trop eloignes, sans donner de chiffre). Le milieu est commun aux deux faces voisines : le solide reste ferme."""
    while True:
        E = np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1); e, inv = np.unique(E, axis=0, return_inverse=True); inv = inv.ravel(); long = np.linalg.norm(V[e[:, 0]] - V[e[:, 1]], axis=1) > maxi
        if not long.any(): return V, F
        num = np.full(len(e), -1); num[long] = len(V) + np.arange(long.sum()); V = np.concatenate([V, (V[e[long, 0]] + V[e[long, 1]]) / 2]); M = num[inv].reshape(3, -1).T; G = []
        for (a, b, c), (p, q, r) in zip(F, M):                       # p milieu de ab, q de bc, r de ca, -1 si l'arete reste entiere
            n = int(p >= 0) + int(q >= 0) + int(r >= 0)
            if n == 0: G.append((a, b, c)); continue
            if n == 3: G += [(a, p, r), (p, b, q), (r, q, c), (p, q, r)]; continue
            while p < 0 or (n == 2 and q < 0): a, b, c, p, q, r = b, c, a, q, r, p
            if n == 1: G += [(a, p, c), (p, b, c)]
            else: G += [(p, b, q)] + ([(a, p, q), (a, q, c)] if np.linalg.norm(V[a] - V[q]) < np.linalg.norm(V[p] - V[c]) else [(a, p, c), (p, q, c)])
        F = np.array(G)


def reunit(L):
    V, F, o = [], [], 0
    for v, f in L: V.append(v); F.append(f + o); o += len(v)
    return np.concatenate(V), np.concatenate(F)


def ferme(F):
    """Vrai si chaque arete orientee a son inverse, autant de fois."""
    E = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]); n = F.max() + 1; a, na = np.unique(E[:, 0] * n + E[:, 1], return_counts=True); b, nb = np.unique(E[:, 1] * n + E[:, 0], return_counts=True)
    return len(a) == len(b) and (a == b).all() and (na == nb).all()


def volume(V, F): return float(np.einsum("ij,ij->i", V[F[:, 0]], np.cross(V[F[:, 1]], V[F[:, 2]])).sum() / 6)


class Jeu:
    """Volumes d'un modele, un noeud par porteur."""

    def __init__(self, modele, noeuds): self.racine, self.noeuds, self.L = modele, set(noeuds), {}

    def a(self, n): return n in self.noeuds

    def met(self, porteur, solide, pose=None, sinon=None):
        """sinon : porteur de remplacement si le noeud manque a ce niveau ; None = rien."""
        if not self.a(porteur): porteur = sinon
        if porteur: self.L.setdefault(porteur, (pose or {}, []))[1].append(solide)

    def rend(self):
        S = []
        for p, (pose, L) in self.L.items():
            V, F = reunit([affine(*s, ARETE) for s in L]); S.append(dict(nom="TBM960_COL_" + p.replace("TBM960_", ""), porteur=p, pose=pose, V=V, F=F, solides=len(L)))
        return S


# ---------------------------------------------------------------- anneaux de fuselage et de capot
def lit(t, a): return float(np.interp(-a, [-q[0] for q in t], [q[1] for q in t])) if isinstance(t, (list, tuple)) else float(t)


def anneau(peau, A, genres, large):
    """Points de peau : A (ni, nj) = station de chaque point ; genres[j] = (genre, table, cote).
    genre : h ou b, dessus ou dessous a x donne ; y, flanc a y donne ; s, point d'appui dans une direction (degres sous ou sur l'horizontale). large : demi-largeur maximale admise."""
    ni, nj = A.shape; C = np.zeros((ni, nj, 3)); lim = lambda a: lit(large, a)
    for i in range(ni):
        for j, (g, t, s) in enumerate(genres):
            a = A[i, j]; v = lit(t, a)
            if g in "hb":
                sens = 1 if g == "h" else -1; w = [v * s] if abs(v) > .1 else [3, -3]; y = [peau.bout(2, a, 0, q, sens, *((0, 60) if sens > 0 else (-29, -9))) for q in w]; y = [q for q in y if q is not None]
                p = (v * s, np.mean(y)) if y else None
            elif g == "y":
                x = peau.bout(2, a, 1, v, s, *((0, lim(a)) if s > 0 else (-lim(a), 0))); p = (x, v) if x is not None else None
            else:
                t2 = np.radians(v); p = peau.appui(2, a, (s * np.cos(t2), np.sin(t2)), (*((0, lim(a)) if s > 0 else (-lim(a), 0)), *((4.5, 60) if v > 0 else (-29, -5))))
            C[i, j] = (np.nan, np.nan, a) if p is None else (*p, a)
    for i in range(ni):                 # dessous absent (puits du train avant ouvert) : hauteur du voisin
        for j in range(nj):
            if np.isnan(C[i, j, 0]):
                g, t, s = genres[j]; v = [C[i, q % nj, 1] for q in (j - 1, j + 1) if not np.isnan(C[i, q % nj, 1])]; assert g in "hb" and v, (i, j, A[i, j], genres[j])
                C[i, j, :2] = lit(t, A[i, j]) * s, np.mean(v)
    return C


def rentre(C, r):
    """Contours rentres de r pouces, dans le plan de coupe. r : nombre ou une valeur par point."""
    t = np.roll(C, -1, 1) - np.roll(C, 1, 1); n = np.stack([t[..., 1], -t[..., 0]], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True) + 1e-9
    m = C[..., :2].mean(1, keepdims=True); s = np.sign(((C[..., :2] - m) * n).sum(-1).sum(1)); D = C.copy(); D[..., :2] -= n * s[:, None, None] * np.broadcast_to(np.asarray(r, float), C.shape[:2])[..., None]
    return D


def panneau(peau, B, i0, i1, j0, j1, ki, kj, d0, d1, large):
    """Panneau de porte : cases i0..i1, j0..j1 des anneaux de peau B, chaque case coupee en ki x kj et reposee sur la peau ; faces a d0 et d1 pouces sous elle.
    Plus fin que la coque : le panneau reste ainsi dans l'epaisseur visible de la porte, et la souris touche la porte, dehors comme dedans."""
    U, W = np.linspace(i0, i1, (i1 - i0) * ki + 1), np.linspace(j0, j1, (j1 - j0) * kj + 1); P = np.zeros((len(U), len(W), 3)); s = np.sign(B[i0, (j0 + j1) // 2, 0])
    for m, u in enumerate(U):
        for n, w in enumerate(W):
            i, j = min(int(u), i1 - 1), min(int(w), j1 - 1); f, g = u - i, w - j; q = (1 - f) * (1 - g) * B[i, j] + f * (1 - g) * B[i + 1, j] + (1 - f) * g * B[i, j + 1] + f * g * B[i + 1, j + 1]
            if min(f, 1 - f) > 1e-6 or min(g, 1 - g) > 1e-6:
                t = (1 - f) * (B[i, j + 1] - B[i, j]) + f * (B[i + 1, j + 1] - B[i + 1, j]); l = lit(large, q[2])
                if abs(t[1]) >= abs(t[0]): x = peau.bout(2, q[2], 1, q[1], s, *((0, l) if s > 0 else (-l, 0))); q[0] = x if x is not None and abs(x - q[0]) < 3 else q[0]
                else: y = peau.bout(2, q[2], 0, q[0], 1, 0, 60); q[1] = y if y is not None and abs(y - q[1]) < 3 else q[1]
            P[m, n] = q
    N = np.cross(np.gradient(P, axis=0), np.gradient(P, axis=1)); N /= np.linalg.norm(N, axis=2, keepdims=True); N *= np.sign((N * (P - [0, 8, 0]) * [1, 1, 0]).sum(2, keepdims=True)); return grille(np.stack([P - N * d1, P - N * d0], 2))


def deux(G, D): return G + D[::-1]           # genres de gauche (haut vers bas, axe compris) puis de droite (bas vers haut, sans l'axe)


# ---------------------------------------------------------------- fuselage
def fuselage(J):
    """Trois modeles se partagent les volumes : TBM960_FUSELAGE la coque, ses ouvertures toujours decoupees, et le cone ; TBM960_PORTES les panneaux et les marches ; TBM960_EMPENNAGE la derive, les plans et les gouvernes.
    Le jeu choisit le niveau de chaque module a part : aucun volume ne depend donc de ce que montre le voisin."""
    quoi = J.racine[7:]; dehors = lambda n: n in ("FUSELAGE_MESH", "EMPENNAGE_MESH", "PORTES_MESH", "PORTE_CABINE_MESH", "PORTE_PILOTE_MESH", "PORTE_SOUTE_MESH", "ISSUE_MESH", "KARMAN_PORTE_OXY_MESH") or n.startswith("VITRE_")
    p = Peau(CELLULE, dehors); fixe = J.racine; N = 22; large = [(-75, 32), (-225, 32), (-245, 25), (-273, 22)]

    def coque(C, I, centre, S1, portes):
        """C peau rentree, I doublure, centre axe interieur ; S1 cases interieures pleines (soute) ; portes : porteur, cases (i0, i1, j0, j1), decoupe et profondeurs du panneau."""
        ni = len(C); M = np.stack([np.broadcast_to(centre(C)[:, None], C.shape), I, C], 2); S = np.zeros((ni - 1, N, 2), bool); S[..., 1] = True; S[..., 0] = S1[:, None]
        for porteur, (i0, i1, j0, j1), decoupe in portes:
            S[i0:i1, j0:j1, 1] = False
            if quoi == "PORTES":                                                  # noeud absent (niveau eloigne) : panneau ferme, porte par la racine
                if porteur not in PANNEAUX: PANNEAUX[porteur] = panneau(p, B, i0, i1, j0, j1, *decoupe, large)
                J.met(porteur, PANNEAUX[porteur], sinon=fixe)
        return [grille(M, S, tour=True)] if quoi == "FUSELAGE" else []

    # soute avant, a -75,6 a -97,9 : porte a gauche entre y -13,9 et 8,1 ; doublure en caisse avec le tunnel du train
    st = np.array([-75.6, -83.4, -91.3, -97.9]); A = np.repeat(st[:, None], N, 1)
    G = [("h", 0, 1), ("h", 12.7, 1), ("y", [(-75, 13), (-98, 16.3)], 1), ("y", 8.1, 1), ("y", -3, 1), ("y", -13.9, 1), ("y", -17, 1), ("y", -20, 1), ("s", -52, 1), ("b", 12, 1), ("b", 7.3, 1), ("b", 0, 1)]
    B = anneau(p, A, deux(G, [(g, t, -1) for g, t, s in G[1:11]]), large); C = rentre(B, R)
    g = [(0, 13.2), (12.7, 13.2), (18.3, 12.4), (22.3, 8.1), (22.3, -3), (22.3, -13.3), (17, -13.3), (13, -13.3), (10.6, -13.3), (8.0, -8.7), (4, -8.7), (0, -8.7)]; d = [(-min(x, 19.7), y) for x, y in g[1:11]]
    I = np.zeros_like(C); I[..., :2] = np.array(g + d[::-1]); I[..., 2] = A
    solides = coque(C, I, lambda C: np.stack([0 * st, 0 * st + 12.4, st], 1), np.array([False, False, True]), [("PORTE_SOUTE", (0, 2, 3, 5), (1, 3, .25, .7))])

    # cabine, a -97,9 a -273 ; une ligne de stations par ligne, une colonne par point de l'anneau (0 dessus, 1 a 10 gauche, 11 dessous, 12 a 21 droite)
    def ligne(tout, **k):
        L = np.full(N, float(tout))
        for q, v in k.items():
            i = int(q[1:]); L[i if q[0] == "g" else N - i] = v
        return L
    A = np.array([ligne(-97.9), ligne(-107, g0=-108, g1=-109, d1=-109, g2=-116, d2=-116),
                  ligne(-118, g0=-119, g1=-122, d1=-122, g2=-133, d2=-133, g3=-115, d3=-115, g4=-115.5, d4=-115.5),                         # avant de la porte pilote
                  ligne(-126, g0=-130, g1=-133, d1=-133, g2=-139, d2=-139, g3=-130, d3=-130, g4=-129, d4=-129, g5=-122.5, d5=-122.5),
                  ligne(-140, g0=-143, g1=-144, d1=-144, g2=-144.5, d2=-144.5, g3=-146.3, d3=-146.3, g4=-142.5, d4=-142.5, g5=-127.5, d5=-134, g6=-134),   # arriere de la porte pilote
                  ligne(-160), ligne(-172.3),                                                                                              # avant de l'issue de secours
                  ligne(-196.2, g0=-194.5, g8=-198, g9=-199, g10=-196, g11=-194.5, d1=-193, d2=-192.8, d3=-192.8, d4=-192.8, d5=-192.8, d6=-192.8, d7=-192.8, d8=-193, d9=-193, d10=-194),   # avant de la porte cabine
                  ligne(-210), ligne(-225), ligne(-239.6, g8=-238, g9=-237.3), ligne(-247), ligne(-260), ligne(-273)])
    G = [("h", 0, 1), ("h", [(-250, 12.7), (-273, 10.5)], 1), ("y", [(-98, 16.3), (-109, 21.5), (-116, 25), (-133, 28.8), (-250, 28.3), (-273, 26.5)], 1), ("y", [(-98, 8.5), (-115, 14), (-240, 14), (-273, 12)], 1), ("y", [(-240, 1), (-273, 2)], 1),
         ("y", [(-239, -11), (-247, -9), (-273, -5.5)], 1), ("y", [(-239, -14.5), (-247, -12), (-273, -8.5)], 1), ("y", [(-225, -18.5), (-239, -17.3), (-247, -15), (-273, -11)], 1), ("s", [(-98, -50), (-113, -50), (-116, -45), (-230, -45), (-273, -60)], 1),
         ("b", [(-98, 14.5), (-113, 14.5), (-118, 20), (-125, 24), (-212, 24), (-218, 21), (-230, 15.5), (-240, 14), (-273, 8.5)], 1), ("b", [(-98, 9), (-113, 9), (-125, 13), (-212, 13), (-240, 8), (-273, 5)], 1), ("b", 0, 1)]
    H = [(g, t, -1) for g, t, s in G[1:11]]; H[1] = ("y", [(-98, 16.3), (-109, 21.5), (-116, 25), (-133, 28.8), (-160, 29), (-172, 31.3), (-193, 31.3), (-210, 28.8), (-250, 28.3), (-273, 26.5)], -1)
    H[2] = ("y", [(-98, 8.5), (-115, 14), (-160, 17), (-172, 19), (-193, 19), (-240, 14), (-273, 12)], -1); H[3] = ("y", [(-140, 1), (-160, 4), (-172, 6.4), (-193, 6.4), (-240, 1), (-273, 2)], -1); H[4] = ("y", [(-140, -11), (-160, -8), (-225, -8), (-247, -9), (-273, -5.5)], -1)
    B = anneau(p, A, deux(G, H), large); C = rentre(B, R); I = rentre(B, 2.3); ni = len(A)
    for i in range(ni):
        sol = -15.8 if A[i, 11] > -243 else -8.9; xf = lit([(-98, 20.5), (-222, 20.5), (-240, 19.3), (-247, 19.4), (-273, 14.3)], A[i, 11])
        for c, q in [(1, lambda j: j), (-1, lambda j: N - j)]:
            I[i, q(5), :2] = c * min(abs(I[i, q(5), 0]), xf + 1.5), max(I[i, q(5), 1], sol + 2.5)
            for j in (6, 7, 8, 9): I[i, q(j)] = c * xf, sol, A[i, q(7)]
            I[i, q(10), :2] = c * xf * .55, sol
        I[i, 11, :2] = 0, sol
        if 7 <= i <= 10:                # encadrement de la porte cabine : le plancher descend vers le seuil du karman
            x9, y9 = C[i, 9, :2]; I[i, 6:10, 2] = A[i, 6:10]; I[i, 10, :2] = min(18, x9 - 2), sol; I[i, 9, :2] = x9 + .2, min(y9 + 2.8, -16.6); I[i, 8, :2] = I[i, 9, :2] + (.1, 1.2); I[i, 7, :2] = min(C[i, 7, 0] - 1.2, x9 + .3), -17 if i < 9 else -15.9; I[i, 6, :2] = min(22, C[i, 6, 0] - 2.5), -14.5
    solides += coque(C, I, lambda C: np.stack([0 * C[:, 0, 0], 0 * C[:, 0, 0] + 8, C[:, 0, 2]], 1), np.zeros(ni - 1, bool), [("PORTE_CABINE", (7, 10, 1, 9), (1, 2, .35, .85)), ("PORTE_PILOTE", (2, 4, 2, 5), (2, 4, .35, .85)), ("ISSUE", (6, 7, 18, 20), (2, 4, .35, .85))])

    # cone de queue, plein
    q = Peau(CELLULE, lambda n: n in ("FUSELAGE_MESH", "EMPENNAGE_MESH")); st = np.array([-273, -290, -306, -322, -336, -349, -362, -376, -390, -402.]); demi = [(-273, 22), (-285, 19.8), (-300, 17.8), (-315, 15.3), (-330, 12.8), (-345, 10.2), (-360, 7.2), (-375, 4.6), (-392, 3), (-403, 2.6)]
    haut = [q.bout(2, a, 0, 5.2, 1) if a > -345 else lit([(-345, 27.2), (-362, 26.5), (-378, 25.4), (-392, 24.4), (-402, 23.6)], a) for a in st]; bas = [q.bout(2, a, 0, 0 if a > -395 else .3, -1, -40, 30) for a in st]; K = np.zeros((len(st), 10, 3))
    for i, a in enumerate(st):
        h, b, L = haut[i], bas[i], lit(demi, a); e = h - b; K[i, 0], K[i, 5] = (0, h, a), (0, b, a); dernier = L
        for j, f in ((1, .93), (2, .66), (3, .34), (4, .09)):
            y = b + f * e; x = q.bout(2, a, 1, y, 1, .3, L); x = lit(demi, a) - .7 if x is None else x; K[i, j], K[i, 10 - j] = (x, y, a), (-x, y, a)
    K = rentre(K, np.minimum(R, .25 * np.abs(K[:, 2:3, 0]))); solides.append(grille(np.stack([np.broadcast_to(K[:, :1] * [0, 0, 1] + np.stack([0 * st, (np.array(haut) + bas) / 2, 0 * st], 1)[:, None], K.shape), K], 2), tour=True))

    if quoi == "FUSELAGE":
        for s in (1, -1):
            # quilles ventrales
            P = []
            for a, h in ((-275.5, -15.6), (-279, -14.6), (-303, -7.6), (-326, -.8), (-330.5, .6)):
                y = q.bout(2, a, 0, s * 8.0, -1, -30, 5) if -326 < a < -279 else None; b = {-275.5: -17.5, -279: -21.0, -326: -7.8, -330.5: -.4}.get(a, y if y else h - 7); P.append([[(s * (6.6 + e + (h - w) * .24), w, a) for e in (-.5, .5)] for w in (h, b)])
            solides.append(grille(P))
        for v in solides: J.met(fixe, v)
        return

    if quoi == "EMPENNAGE":
        # derive et direction : stations en hauteur ; plan fixe jusqu'a la charniere, corne de la gouverne au-dessus de y 95
        d = Peau(CELLULE, lambda n: n in ("QUEUE_DIRECTION_MESH", "QUEUE_TAB_DIR_MESH")); solides = []

        def lame(peau, Y, F, fen, coupe_y=None, nez=True, fond=None):
            """Plan vertical : Y stations, F fractions de corde ; bord de fuite pince. fond : bords donnes pour une station noyee."""
            P = np.zeros((len(Y), len(F), 2, 3))
            for i, y in enumerate(Y):
                if fond and i == 0: (av, ar), ep = fond, None
                else: av, ar = peau.corde(1, y, (-6, 6), fen); ep = 1
                av, ar = av - RA, ar + RA
                for j, f in enumerate(F):
                    a = av + (ar - av) * f; pince = (nez and j == 0) or (coupe_y and j == len(F) - 1)
                    if pince: x0 = x1 = 0.
                    elif ep is None: x0, x1 = -3.2, 3.2
                    else:
                        a2 = np.clip(a, ar + .5, av - .5); x1 = peau.bout(1, y, 2, a2, 1, 0, 6); x0 = peau.bout(1, y, 2, a2, -1, -6, 0); x1 = max(.4, (x1 or 1) - RA); x0 = min(-.4, (x0 or -1) + RA)
                    P[i, j, 0], P[i, j, 1] = (x0, y, a), (x1, y, a)
            return grille(P)
        porte_d = "QUEUE_DIRECTION" if J.a("QUEUE_DIRECTION") else fixe
        solides += [lame(q, [31, 36.2, 39, 42.5, 47, 61, 78, 94.2], [0, .1, .5, 1], (-420, -262), fond=(-246, -337.5)), lame(q, [95.6, 103.3], [0, .5, 1], (-372.5, -340))]
        J.met(porte_d, lame(d, [29.4, 45, 62, 79, 94.4], [0, .12, 1], (-420, -330), True)); J.met(porte_d, lame(d, [95.8, 103.4], [0, .15, 1], (-420, -330), True))

        # plans fixes et profondeur ; la racine est noyee dans le cone (mesures a x = 12 prolongees)
        for s, c in ((1, "G"), (-1, "D")):
            g = Peau(CELLULE, lambda n: n in ("QUEUE_PROFONDEUR_%s_MESH" % c, "QUEUE_TAB_PROF_%s_MESH" % c)); mesure = {}

            def plan(peau, X, F, fen, nez, fuite, pris={}):
                """pris : abscisse de mesure quand la station est noyee ou au bord d'une decoupe."""
                P = np.zeros((len(X), len(F), 2, 3))
                for i, x in enumerate(X):
                    xm = pris.get(x, x); dy = -.127 * (xm - x); av, ar = peau.corde(0, s * xm, (14, 36), fen); av, ar = av - RA + (.05 * (xm - x)), ar + RA
                    for j, f in enumerate(F):
                        a = av + (ar - av) * f; a2 = np.clip(a, ar + .5, av - .5); h, b = peau.bout(0, s * xm, 2, a2, 1, 14, 36), peau.bout(0, s * xm, 2, a2, -1, 14, 36); h, b = h - RA, b + RA
                        if (nez and j == 0) or (fuite and j == len(F) - 1) or h - b < .3: h = b = (h + b) / 2
                        P[i, j, 0], P[i, j, 1] = (s * x, b + dy, a), (s * x, h + dy, a)
                return grille(P)
            solides += [plan(q, [3, 32, 61, 89], [0, .13, .5, 1], (-383.5, -348), True, False, {3: 12}), plan(q, [90.2, 97.0], [0, 1], (-361, -350), True, False)]
            pr = "QUEUE_PROFONDEUR_" + c; pr = pr if J.a(pr) else fixe; J.met(pr, plan(g, [2.8, 32, 61, 89.4], [0, 1], (-400, -376), False, True, {2.8: 4.5, 89.4: 88.5})); J.met(pr, plan(g, [90.6, 97.0], [0, .22, 1], (-400, -360), True, True, {97.0: 96.2}))
        for v in solides: J.met(fixe, v)
        return

    # escalier, marches, rampe et marchepied pilote : releves portes ouvertes (rentres dans la cabine portes fermees)
    # marches sans limons : le jour entre deux marches reste sous 25 cm, et l'escalier, qui se clique, n'est pas couvert
    o = dict(PORTE_CABINE=6.67); J.met("ESCALIER", boite(20.3, 25.2, -18.6, -16.8, -201.9, -216.2), o)
    J.met("ESC_MARCHE_MI", boite(27.9, 35.4, -27.2, -25.8, -215.9, -203.3), o); J.met("ESC_MARCHE_BAS", boite(35.2, 44.8, -37.3, -35.7, -216.4, -203.7), o)
    J.met("RAMPE", grille([[[(x, y + v, -a) for v in (-.7, .7)] for a in (195.8 + (x < 30) * .6, 197.1 + (x < 30) * .2)] for x, y in ((22.4, 9.1), (27, 8.1), (42.2, -2.2))]), o)
    o = dict(PORTE_PILOTE=5.33); J.met("MP_HAUT", grille([[[(x + u, y, a) for a in (-118.7, -123.4)] for u in (0, 1.3)] for x, y in ((25.3, -11), (23.6, -21))]), o); J.met("MP_BAS", grille([[[(x + u, y, a) for a in (-118.1, -123.7)] for u in (0, 1.3)] for x, y in ((23.4, -19.5), (28.6, -28.4))]), o)


# ---------------------------------------------------------------- capot moteur
def capot(J):
    p = Peau("TBM960_CAPOT", lambda n: n.startswith("CAPOT_FIXE") or n in ("PORTE_G_MESH", "PORTE_D_MESH")); N = 18
    st = np.array([-4.9, -6.6, -12, -20, -28.5, -36, -53.6, -55.2, -66.4, -73.2, -74.9]); mes = np.array([-5.6, -8, -12, -20, -28.5, -36, -53.6, -55.2, -66.4, -73, -73.4]); A = np.repeat(mes[:, None], N, 1)
    G = [("h", 0, 1), ("h", 3.6, 1), ("s", 50, 1), ("y", [(-5.6, 3.5), (-8, 4.5), (-12, 5), (-20, 5), (-29, 6), (-36, 6.5), (-75, 7)], 1), ("y", [(-5.6, -3.5), (-8, -4.5), (-20, -5), (-29, -5.2), (-36, -5.9), (-74, -6.9)], 1),
         ("y", [(-5.6, -6.6), (-8, -7.6), (-12, -10.6), (-20, -12), (-75, -12)], 1), ("y", [(-5.6, -8.6), (-8, -16), (-12, -16.5), (-20, -17), (-75, -17.3)], 1), ("y", [(-5.6, -9.4), (-8, -19.3), (-12, -20.5), (-20, -21), (-29, -21.3), (-40, -22), (-62, -23.3), (-75, -23.4)], 1),
         ("b", [(-5.6, 2.6), (-8, 6), (-12, 6.5), (-45, 8), (-75, 8)], 1), ("b", 0, 1)]
    C = rentre(anneau(p, A, deux(G, [(g, t, -1) for g, t, s in G[1:9]]), [(-5, 14), (-12, 16), (-13, 17), (-35, 23), (-75, 28)]), R); C[..., 2] = st[:, None]
    # bords avant des portes : -35,4 a gauche, -36,9 a droite
    C[5, 1:5, 2] = -35.7; C[5, 14:18, 2] = -37.0
    fixe = J.racine; noms = [("PORTE_G", slice(1, 4)), ("PORTE_D", slice(14, 17))]
    axe = np.broadcast_to(np.stack([0 * st, np.where(st > -10, 0, -4), st], 1)[:, None], C.shape)
    if not any(J.a(n) for n, _ in noms): J.met(fixe, grille(np.stack([axe, C], 2), tour=True))
    else:
        # sous les portes : coeur du moteur (haut a y 10,8, puis 5,2 pour laisser voir le bouchon d'huile), vide, peau de 2,4 pouces ; creux derriere la prise de parc (a gauche, y -17 a -23)
        B = rentre(C, 2.4); K = np.zeros_like(C); K[..., 2] = C[..., 2]
        for i, a in enumerate(st):
            h = 9.6 if a > -40 else 10.8 if a > -54 else 5.2; f = min(1, abs(C[i, 4, 0]) / 24) if a > -36 else 1
            g = [(0, h), (3, h), (9, h - .8), (11, 2.6), (11, C[i, 4, 1]), (11, -10), (13.5, -15.4), (13.5, -21), (7, -20.4), (0, -20.4)]
            if a > -35: g = [(x * .5, y * .5) for x, y in C[i, :10, :2]]
            K[i, :, :2] = np.array(g + [(-x, y) for x, y in g[1:9]][::-1]) if a <= -35 else C[i, :, :2] * .5 + axe[i, :, :2] * .5
        for i in range(len(st)):            # coin haut des portes : deux points presque confondus sont reunis
            for j in (2, 15):
                if np.linalg.norm(B[i, j] - B[i, j + 1]) < .8: B[i, j:j + 2] = B[i, j:j + 2].mean(0)
        M = np.stack([axe, K, B, C], 2); S = np.ones((len(st) - 1, N, 3), bool); S[5:9, 0:4, 1] = S[5:9, 14:18, 1] = False
        for n, j in noms:
            D = np.zeros_like(S); D[5:9, j, 2] = True
            if J.a(n): S &= ~D; J.met(n, grille(M, D, tour=True))
        S[8, 6, 1:] = False; J.met(fixe, grille(M, S, tour=True))
    # sorties d'echappement, contours vus de dessus
    for s, L in ((1, [(13, -21), (13, -14.8), (17.5, -13.6), (21, -14.6), (24.6, -18.5), (27.5, -24), (24.2, -27.5), (23.4, -32.6), (17, -21.6)]), (-1, [(13, -21), (13, -14.8), (17.5, -13.7), (21.2, -14.8), (24.8, -19.5), (27.5, -26.8), (24.6, -30), (23, -36), (17, -21.6)])):
        J.met(fixe, prisme([(s * x, -2.8, a) for x, a in L], [(s * x, 3.2, a) for x, a in L]))


# ---------------------------------------------------------------- helice
def helice(J, disque=False):
    """Cone et cinq pales (losange de 11 x 8 pouces : couvre tous les calages). disque : tranche mince balayee, a n'employer qu'avec une condition d'affichage (voir ajoute.py)."""
    o = dict(PROPELLER_PITCH=.13); p = Peau("TBM960_HELICE", lambda n: n in ("CONE_HELICE", "PROP_DETAIL_MESH"), o); c = Peau("TBM960_HELICE", lambda n: n == "CONE_HELICE"); n = 10; P = []
    for a in (22.2, 17, 9, 1, -3.9):
        r = 0 if a > 22 else np.median([c.bout(2, a, 1, 0, 1) or 9.6, -(c.bout(2, a, 1, 0, -1) or -9.6), c.bout(2, a, 0, 0, 1) or 9.6]) - RA; t = np.arange(n) / n * 2 * np.pi + np.pi / 2; P.append(np.stack([np.tile([0, 0, a], (n, 1)), np.c_[r * np.cos(t), r * np.sin(t), np.full(n, a)]], 1))
    por = "CONE_HELICE" if J.a("CONE_HELICE") else "PROP_DETAIL"; J.met(por, grille(P, tour=True), o, J.racine)
    for k in range(5):
        t = np.pi / 2 + k * 2 * np.pi / 5; u, v = np.array([np.cos(t), np.sin(t), 0]), np.array([-np.sin(t), np.cos(t), 0]); Q = []
        for r, av, ar, e in ((8.5, 3.2, -3.4, 2.4), (24, 5.0, -5.2, 3.9), (37, 4.4, -6.2, 3.9), (45, .2, -5.8, 2)): m = u * r + [0, 0, (av + ar) / 2]; b = u * r; Q.append([[m, b + [0, 0, av]], [m, m + v * e], [m, b + [0, 0, ar]], [m, m - v * e]])
        J.met(por, grille(Q, tour=True), o, J.racine)
    if disque:
        n = 20; t = np.arange(n) / n * 2 * np.pi; J.met("PROP_ROTATION", grille([np.stack([np.tile([0, 0, a], (n, 1)), np.c_[45 * np.cos(t), 45 * np.sin(t), np.full(n, a)]], 1) for a in (1, -2.5)], tour=True))


# ---------------------------------------------------------------- trains
def train_avant(J):
    o = dict(TRAIN_AVANT=11.24); p = Peau("TBM960_TRAIN", lambda n: n.startswith("TRAIN_PORTE_"), o)
    J.met("TRAIN_JAMBE", grille([[[(x, y, a) for y in (-34.2, -27, -18.5)] for a in (-47.6, -54.6)] for x in (-2.2, 3.4)]), o); J.met("TRAIN_TOURNANT", boite(-1.7, 1.7, -36.2, -33.6, -42.6, -51.6), o)
    J.met("TRAIN_COULISSANT", grille([[[(x0 + (x1 - x0) * k, y, a) for k in (0, 1)] for a in (av, ar)] for y, x0, x1, av, ar in ((-34.6, -1.2, 1.2, -48.2, -51), (-38, -1.7, 2.6, -46, -50.6), (-40.4, 2.6, 4.8, -46.4, -49.6), (-48.6, 2.6, 4.8, -45.1, -47.6))]), o)
    if not J.a("ROUE_COLLISION"): J.met("TRAIN_COULISSANT", roue(0, -47.6, -46.3, 6.9, -2.4, 2.4), o)
    for s, c in ((1, "G"), (-1, "D")):
        P = []
        for a in (-45.2, -66, -87):
            b, h = p.bout(2, np.clip(a, -86, -46), 0, s * 5.75, -1), p.bout(2, np.clip(a, -86, -46), 0, s * 5.75, 1); h = -23.8 - .045 * (-45 - a) if h is None or h < -27 else h; bas = -29.4 - .055 * (-45 - a); P.append([[(s * (5.1 + k), h, a) for k in (0, 1.1)], [(s * (6.3 + k), bas, a) for k in (0, 1.1)]])
        J.met("TRAIN_PORTE_" + c, grille(P), o)


def train_principal(J, c):
    s = 1 if c == "G" else -1; o = {"TRAIN_PRINCIPAL_" + c: 0, "AMORTISSEUR_PRINCIPAL_" + c: 1.3336}; m = lambda S: (S[0] * [s, 1, 1], S[1][:, ::s])
    mes = Peau("TBM960_TRAIN_" + ("GAUCHE" if s > 0 else "DROIT"), lambda n: n == "ROUE_%s_MESH" % c, o); lo, hi = mes.lo.min(0), mes.hi.max(0); cy, ca, r = (lo[1] + hi[1]) / 2, (lo[2] + hi[2]) / 2, (hi[1] - lo[1]) / 2; x0, x1 = sorted((abs(lo[0]), abs(hi[0])))
    J.met("JAMBE_" + c, m(boite(74.3, 79.2, -30.2, -12.6, -164.8, -157, (1, 2, 1))), o); J.met("JAMBE_" + c, m(boite(74.8, 78.6, -17.8, -13.4, -157, -146)), o)
    J.met("COULISSE_" + c, m(roue(0, cy, ca, r - .1, x0 + .1, x1 - .5)), o); J.met("COULISSE_" + c, m(boite(74.3, 81.4, -36.4, -30.4, -165, -157.4)), o)
    K = [(-152.3, -45), (-153.2, -50.6), (-169.8, -50.9), (-171.2, -46.5), (-170, -41), (-168.1, -35.3), (-157.4, -35.3)]; J.met("COULISSE_" + c, m(prisme([(79.3, y, a) for a, y in K], [(82.0 + (-35 - y) * .045, y, a) for a, y in K])), o)
    K = [(-149.6, -19.2), (-147, -22.5), (-148.4, -26), (-153.8, -31), (-152.1, -47.7), (-166, -47.8), (-165.8, -21), (-163.4, -19.2)]; J.met("PORTE_JAMBE_" + c, m(prisme([(81.0 + (-19 - y) * .1, y, a) for a, y in K], [(82.3 + (-19 - y) * .09, y, a) for a, y in K])), o)
    J.met("VERIN_CORPS_" + c, m(grille([[[(x, y + k, a) for k in (-1.3, 1.3)] for a in (-163.9, -165.7)] for x, y in ((49.2, -19.5), (66.6, -20.9))])), o); J.met("VERIN_TIGE_" + c, m(grille([[[(x, y + k, a) for k in (-.6, .6)] for a in (-164.3, -165.4)] for x, y in ((66.6, -21.1), (79, -21.9))])), o)


# ---------------------------------------------------------------- ailes
def aile(J, c):
    s = 1 if c == "G" else -1; nom = J.racine; f = Peau(nom, lambda n: n in ("AILES_%s_MESH" % c, "AILES_%s_VITRES" % c)); v = Peau(nom, lambda n: n == "VOLET_%s_MESH" % c); l = Peau(nom, lambda n: n in ("AILERON_%s_MESH" % c, "TAB_%s_MESH" % c)); fen = (-190, -128 if s > 0 else -120)
    def hb(p, x, a, m0=-40, m1=30): h, b = p.bout(0, s * x, 2, a, 1, m0, m1), p.bout(0, s * x, 2, a, -1, m0, m1); assert h is not None and b is not None, (nom, x, a); return h - RA, b + RA
    def nez(p, x): return p.corde(0, s * x, (-40, 30), (-190, -120))[0]
    X = [29.9, 55, 79.9, 110, 140, 168, 200.2, 201.8, 220, 238.6, 240.6, 243, 246]; P = []; coves = {}
    for x in X:
        av = lit([(-168, 0), (-172, 1), (-184, 1), (-190, 0)], -x); av = nez(f, x) if not (s > 0 and 170 < x < 186) else -131.5
        if x < 201: q = lit([(-34, 0), (-200, 1)], -x); cb, ch = -175.6 + 8.2 * (x - 34) / 166, -185.0 + 11.0 * (x - 30) / 170                                # bord du logement du volet, dessous et dessus
        elif x < 240: cb, ch = -162.4 + 1.3 * (x - 201) / 38, -166.8 + 1.9 * (x - 201) / 38
        else: cb = ch = f.corde(0, s * x, (-6, 30), (-190, -120))[1] + RA
        coves[x] = cb, ch; av -= RA; co = av - cb; g = [av, av - 3.5, -145.8, -167.0, cb] if x < 80 else [av, av - min(3.5, .15 * co), av - .33 * co, av - .75 * co, cb]; L = []
        for j, a in enumerate(g):
            if j == 0: h, b = hb(f, x, a - .6); h = b = (h + b) / 2; L.append([(s * x, b, a), (s * x, b, a), (s * x, b, a)]); continue
            if j == 4:
                if x < 240: h, b = hb(f, x, ch + .6)[0], hb(f, x, cb + .8)[1]; L.append([(s * x, b, cb), (s * x, (h + b) / 2, (cb + ch) / 2), (s * x, h, ch)])
                else: h, b = hb(f, x, cb + .8); h = b = (h + b) / 2; L.append([(s * x, h, cb)] * 3)
                continue
            h, b = hb(f, x, a); mi = min(b + 6, h - 2) if x < 80 and j in (2, 3) else (h + b) / 2; L.append([(s * x, b, a), (s * x, mi, a), (s * x, h, a)])
        P.append(L)
    for y in (10.5, 14.5, 19, 23.2):                                                         # ailette : coupes a hauteur constante, dessous devenu flanc exterieur
        av, ar = f.corde(1, y, (240, 256) if s > 0 else (-256, -240), (-190, -120)); av, ar = av - RA, ar + RA; L = []
        for j, k in enumerate((0, .15, .4, .75, 1)):
            a = av + (ar - av) * k; a2 = np.clip(a, ar + .5, av - .5); w = (240, 256) if s > 0 else (-256, -240); e, i = f.bout(1, y, 2, a2, s, *w), f.bout(1, y, 2, a2, -s, *w); e, i = e - s * .15, i + s * .15
            if j in (0, 4) or abs(e - i) < .2: e = i = (e + i) / 2
            L.append([(e, y, a), ((e + i) / 2, y, a), (i, y, a)])
        P.append(L)
    S = np.ones((len(P) - 1, 4, 2), bool); S[:2, 2, 0] = False                              # logement de la roue principale : creux de 6 pouces
    P = np.array(P); racine = P[0].copy(); racine[..., 0] = s * 28.9; P = np.concatenate([racine[None], P]); S = np.concatenate([np.ones((1, 4, 2), bool), S]); J.met(nom, grille(P, S))
    # volet et aileron (avec son compensateur), sorties nulles ; face avant a 0,4 pouce du logement
    def gouverne(p, X, fen, bouts):
        P = []
        for x in X:
            k = min(coves, key=lambda q: (abs(q - x), q)) if min(abs(q - x) for q in coves) < 2 else None
            cb, ch = coves[k] if k else [np.interp(x, sorted(coves), [coves[q][i] for q in sorted(coves)]) for i in (0, 1)]; ar = p.corde(0, s * x, (-40, 30), fen)[1] + RA
            h, b = hb(p, x, ch - .8)[0], hb(p, x, cb - 1.2)[1]; t = np.mean(hb(p, x, ar + .6)); P.append([[(s * x, b, cb - .4), (s * x, h, ch - .4)], [(s * x, t, ar)] * 2])
        P = np.array(P)
        for i, k, x in ((0, 1, bouts[0]), (-1, -2, bouts[1])): P[i] += (P[i] - P[k]) * (x - X[i]) / (X[i] - X[k])      # bouts prolonges : les carenages de rail genent la mesure
        return grille(P)
    J.met("VOLET_" + c, gouverne(v, [35.6, 55, 79.9, 109, 140, 168, 196], (-200, -160), (30.8, 200.3)), None, nom); J.met("AILERON_" + c, gouverne(l, [203, 220, 237.6], (-190, -150), (201.9, 238.7)), None, nom)
    if s > 0:                                                                               # nacelle du radar meteo, aile gauche seulement
        P = []
        for a in (-113.8, -115.5, -118.5, -124, -133):
            r = [f.appui(2, a, (np.cos(t), np.sin(t)), (171.9, 184.1, -14, 4)) for t in np.arange(8) * np.pi / 4 + np.pi / 8]; r = np.array(r); m = r.mean(0); r = m + (r - m) * .95; r = r * 0 + m if a > -114 else r; P.append([[(*m, a), (*q, a)] for q in r])
        J.met(nom, grille(P, tour=True))


# ---------------------------------------------------------------- groupe de parc
def groupe(J):
    o = dict(GPU_APPROCHE=0); z = "CHARIOT"
    # caisse haute : vide de 8 pouces derriere la porte de flanc (cote gauche)
    st = [-20.6, -28.5, -46, -64, -82, -97, -99.6]; haut = [-8.6, -.6, .9, .9, .9, .2, -2.6]; xs = [135.2, 157, 164.6]
    P = [[[(x, y, a) for y in (-30.6, -22, h)] for x in xs] for a, h in zip(st, haut)]; S = np.ones((6, 2, 2), bool)
    if J.a("PORTE"): S[1:4, 1, 1] = False
    J.met(z, grille(P, S), o); J.met(z, boite(127.4, 172.6, -42.4, -30.6, -18, -101, (2, 1, 4)), o)
    # porte de flanc : dans l'epaisseur visible (faces vues a 163,7-164,1 et 164,65), pour rester cliquable des deux cotes
    J.met("PORTE", grille([[[(x, y, a) for y in yy] for x in (164.15, 164.5)] for a, yy in ((-21.6, (-21.6, -.8)), (-42, (-21.6, -.8)), (-63, (-21.6, -.8)), (-80.5, (-4.2, -.8)))]), o)
    for x in (131.7, 168.3): J.met(z, roue(0, -41.9, -86, 11.8, x - 3.4, x + 3.4), o); J.met(z, roue(0, -44.6, -30.9, 9.4, x - 3.4, x + 3.4), o)
    for x in (133.2, 166.8): J.met(z, boite(x - .6, x + .6, -31, 6, -15, -16.4, (1, 2, 1)), o)
    J.met(z, boite(133.8, 166.2, 5.8, 7.1, -15, -16.4, (2, 1, 1)), o)


def volumes(modele, noeuds=None, disque=False):
    """Liste des volumes d'un modele. noeuds : noms presents dans le fichier vise (par defaut, ceux du LOD0)."""
    assert modele in CONNUS, modele; J = Jeu(modele, noeuds if noeuds is not None else [n["name"] for n in lu(modele).N]); q = modele[7:]
    if modele in CELLULE: fuselage(J)
    elif q == "CAPOT": capot(J)
    elif q == "HELICE": helice(J, disque)
    elif q == "TRAIN": train_avant(J)
    elif q.startswith("TRAIN_"): train_principal(J, q[6])
    elif q.startswith("AILE_"): aile(J, q[5])
    else: groupe(J)
    return J.rend()


if __name__ == "__main__":
    import time
    tt = tv = 0
    for m in sys.argv[1:] or CONNUS:
        t0 = time.time(); L = volumes(m); print("==", m, "%.1f s" % (time.time() - t0))
        for v in L:
            V, F = v["V"], v["F"]; e = np.linalg.norm(V[F] - V[np.roll(F, 1, 1)], axis=2); a = np.linalg.norm(np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]), axis=1) / 2
            print("  %-32s sur %-18s %2d solides %4d sommets %4d triangles  ferme %-5s volume %8.0f po3  arete maxi %5.1f po  aire mini %.3f po2" % (v["nom"], v["porteur"], v["solides"], len(V), len(F), ferme(F), volume(V, F), e.max(), a.min())); tt += len(F); tv += len(V)
    print("total", tv, "sommets", tt, "triangles")
