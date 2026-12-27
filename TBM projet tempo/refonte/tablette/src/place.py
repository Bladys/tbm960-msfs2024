# -*- coding: utf-8 -*-
"""Recherche de la place de la tablette sur la glace laterale du pilote. Repere des modeles : x gauche, y haut, z avant, metres."""
import os, sys, pickle
import numpy as np
from scipy.spatial import cKDTree
import geo as G, cartes as C
O = G.OEIL; rng = np.random.default_rng(1)

# ---------------------------------------------------------------- mesures du support (fichier de l'utilisateur, repere Blender : X droite de l'ecran, Y vers l'arriere de la tablette, Z haut)
B = pickle.load(open(os.path.join(G.TRAV, "brut.pkl"), "rb")); rep = {k: np.array(r["monde"]) for k, r in B["reperes"].items()}
J1b, J2b, Wb = rep["JOINT_01 | Window ball"][:3, 3], rep["JOINT_02 | Tablet angle"][:3, 3], rep["M_WINDOW | contact plane"][:3, 3]
BRAS = float(np.linalg.norm(J2b - J1b)); ROT1 = float(np.linalg.norm(J1b - Wb)); ROT2 = float(np.linalg.norm(J2b))

# ---------------------------------------------------------------- vitre : face interieure
Tv = G.tris("TBM960_FUSELAGE", seulement=("VITRE_PILOTE",)); nv = np.cross(Tv[:, 1] - Tv[:, 0], Tv[:, 2] - Tv[:, 0]); nv /= np.linalg.norm(nv, axis=1)[:, None]
Ti = Tv[nv[:, 0] < -.5]; ni = nv[nv[:, 0] < -.5]


def touche(o, d, T=Ti):
    """rayons (n,3) contre triangles (m,3,3) : distance la plus courte (inf sinon) et triangle"""
    o, d = np.atleast_2d(o), np.atleast_2d(d); a = T[:, 0]; e1, e2 = T[:, 1] - a, T[:, 2] - a; h = np.cross(d[:, None], e2[None]); det = np.einsum("mk,nmk->nm", e1, h); f = 1 / np.where(np.abs(det) < 1e-14, np.inf, det); s = o[:, None] - a[None]; u = f * np.einsum("nmk,nmk->nm", s, h); q = np.cross(s, e1[None]); v = f * np.einsum("nk,nmk->nm", d, q); t = f * np.einsum("mk,nmk->nm", e2, q); ok = (u >= -1e-6) & (v >= -1e-6) & (u + v <= 1 + 1e-6) & (np.abs(det) > 1e-14); t = np.where(ok, t, np.inf); i = np.abs(t).argmin(1); return t[np.arange(len(o)), i], i


def vitre(z, y):
    """point de la face interieure et normale (vers l'interieur) lissee sur un disque de 38 mm"""
    z, y = np.atleast_1d(z).astype(float), np.atleast_1d(y).astype(float); t, i = touche(np.c_[np.full(len(z), .3), y, z], np.tile([1., 0, 0], (len(z), 1))); return np.c_[.3 + t, y, z], i


def pose_base(z, y, rho):
    """plan des deux ventouses pose au mieux sur la vitre : centre, normale vers l'interieur, direction des ventouses, ecart (mm) sous les bords des jupes"""
    p, i = vitre(z, y)
    if not np.isfinite(p).all(): return None
    n = ni[i[0]].copy()
    for _ in range(4):
        h = np.array([0, 1., 0]); e = h - n * (h @ n); e /= np.linalg.norm(e); f = np.cross(n, e); d = np.cos(rho) * e + np.sin(rho) * f; t = np.cross(n, d); a = np.linspace(0, 2 * np.pi, 24, endpoint=False); Q = []
        for s in (-1, 1):
            for r in (.038, .019): Q.append(p[0] + s * .046 * d + r * (np.cos(a)[:, None] * d + np.sin(a)[:, None] * t))
            Q.append((p[0] + s * .046 * d)[None])
        Q = np.vstack(Q) - n * -.1; w, k = touche(Q, np.tile(-n, (len(Q), 1)))
        if not np.isfinite(w).all(): return None
        X = Q - n * w[:, None]; c = X.mean(0); _, _, vt = np.linalg.svd(X - c); m = vt[2] * np.sign(vt[2] @ n); n = m
    e = (X - c) @ n * 1000; return c, n, d - n * (d @ n), e.min(), e.max(), X


# ---------------------------------------------------------------- cartes vues de l'oeil
Z = np.load(os.path.join(G.TRAV, "carte_pilote.npz")); K0, D0, K1, D1, E = Z["K0"], Z["D0"], Z["K1"], Z["D1"], Z["E"]
noms = np.array([e[1] for e in E]); mats = np.array([e[2] for e in E]); mods = np.array([e[0] for e in E])


def nuage():
    """points de toutes les surfaces qui entourent le pilote (glaces comprises, volant exclu)"""
    P = []
    y, x = np.mgrid[0:C.N:3, 0:C.N:3]; u, v = (x + .5) / C.N * 2 - 1, 1 - (y + .5) / C.N * 2
    for i, (a, r) in enumerate(C.FACES.values()):
        a, r = np.array(a, float), np.array(r, float); h = np.cross(r, a); d = a + r * u[..., None] + h * v[..., None]; d /= np.linalg.norm(d, axis=2)[..., None]; q = D1[i][y, x]; ok = (q < 1.6); P.append(O + d[ok] * q[ok][:, None])
    return np.concatenate(P)


PTS = nuage(); ARBRE = cKDTree(PTS)
def dedans(P, marge=0.):
    d = P - O; r = np.linalg.norm(d, axis=-1); return r + marge < C.lit(D1, d)


# ---------------------------------------------------------------- volant dans toute sa course
def balayage():
    m = G.Modele(os.path.join(G.MOD, "TBM960_POSTE_LOD0.gltf")); L = []
    for a in np.linspace(0, 100 / 30, 9):
        for b in np.linspace(0, 100 / 30, 21):
            for nom, cle, mat, X, I in m.morceaux({"POSTE_VOLANT_TANGAGE": a, "POSTE_VOLANT_ROULIS": b}):
                if "POSTE_COLONNE_VOLANT_G" in m.ancetres(cle[0]): L.append(X)
    return np.unique(np.round(np.concatenate(L), 3), axis=0)


f = os.path.join(G.TRAV, "balayage.npy")
if not os.path.exists(f): np.save(f, balayage())
YOKE = np.load(f); AY = cKDTree(YOKE)

# ---------------------------------------------------------------- corps du pilote : segments et rayons (metres), assis, oeil en O
S = lambda a, b, r: (np.array(a, float), np.array(b, float), r)
CORPS = {"tete": S(O + [0, .02, -.09], O + [0, -.04, -.10], .105), "cou et buste": S(O + [0, -.20, -.12], O + [0, -.55, -.14], .15), "epaule gauche": S(O + [.10, -.27, -.13], O + [.19, -.29, -.13], .065), "bras gauche": S(O + [.20, -.30, -.12], O + [.215, -.52, .04], .055), "avant-bras gauche": S(O + [.215, -.52, .04], (.452, .285, -3.10), .045), "main gauche": S((.452, .285, -3.10), (.452, .315, -3.045), .045)}


def dist_corps(P):
    r = {}
    for k, (a, b, ra) in CORPS.items(): d = b - a; t = np.clip(((P - a) @ d) / (d @ d), 0, 1); r[k] = float(np.linalg.norm(P - a - t[:, None] * d, axis=1).min() - ra)
    return r


# ---------------------------------------------------------------- tablette
def cadre(cap, tangage):
    """cap et tangage du regard perpendiculaire a l'ecran, en degres (cap + vers la droite) -> droite, fond, haut"""
    h, p = np.radians(cap), np.radians(tangage); g = np.array([-np.sin(h) * np.cos(p), np.sin(p), np.cos(h) * np.cos(p)]); r = np.array([-np.cos(h), 0, -np.sin(h)]); return r, g, np.cross(r, g)


def boite(x, y, z, n=(14, 3, 10)):
    """points sur une boite (repere Blender de la tablette, metres)"""
    a = [np.linspace(*k, m) for k, m in zip((x, y, z), n)]; X, Y, Zz = np.meshgrid(*a, indexing="ij"); b = (X == x[0]) | (X == x[1]) | (Y == y[0]) | (Y == y[1]) | (Zz == z[0]) | (Zz == z[1]); return np.c_[X[b], Y[b], Zz[b]]


TAB = boite((-.130, .131), (-.0052, .006), (-.090, .091)); GRIF = np.vstack([boite((s * .056 - .0155, s * .056 + .0155), (-.0102, .019), (-.0957, .0957), (3, 3, 12)) for s in (-1, 1)]); DOS = boite((-.0625, .0625), (.006, .034), (-.036, .046), (8, 3, 6)); COL = np.vstack([boite((-.02, .02), (.030, .072), (-.02, .02), (4, 4, 4))])
MONT = np.vstack([TAB, GRIF, DOS])
CIBLES = {"PFD 1": noms == "TBM960_ECRAN_G", "MFD": noms == "TBM960_ECRAN_C", "volant": np.char.find(noms.astype(str), "VOLANT_G") >= 0}
# grille de regards
AZ, EL = np.meshgrid(np.arange(-110, 25, .4), np.arange(-60, 40, .4)); DIR = np.stack([-np.sin(np.radians(AZ)) * np.cos(np.radians(EL)), np.sin(np.radians(EL)), np.cos(np.radians(AZ)) * np.cos(np.radians(EL))], -1); POIDS = np.cos(np.radians(EL)) * .16      # degres carres
LK, LD = C.lit(K0, DIR), C.lit(D0, DIR); DEHORS = (LK < 0) | (LD > 2.2)
PROF1 = C.lit(D1, DIR)


def cache(P3, faces=None):
    """regards arretes par des boites : liste de (centre, axes (3,3) en lignes, demi-tailles)"""
    h = np.zeros(AZ.shape, bool); dmin = np.full(AZ.shape, np.inf)
    for c, A, s in P3:
        o = A @ (O - c); d = DIR @ A.T; i = 1 / np.where(np.abs(d) < 1e-9, 1e-9, d); t1, t2 = (-s - o) * i, (s - o) * i; lo, hi = np.minimum(t1, t2).max(-1), np.maximum(t1, t2).min(-1); q = (hi > lo) & (hi > 0); h |= q; dmin = np.where(q, np.minimum(dmin, lo), dmin)
    return h, dmin


def cone(d, g=.35):
    """dans l'image de la vue PILOTE_VFR (cap -5,4, tangage -6,7, zoom 0,35, 16:9)"""
    r, a, h = cadre(-5.4, -6.7); t = np.tan(np.arctan(g * 3.3125) / 2); x, y, z = d @ r, d @ h, d @ a; return (z > 0) & (np.abs(x / z) < t * 16 / 9) & (np.abs(y / z) < t)


if __name__ == "__main__":
    np.set_printoptions(precision=3, suppress=True); print("bras %.1f mm, rotule vitre a %.1f mm du verre, rotule berceau a %.1f mm de l'ecran" % (BRAS * 1000, ROT1 * 1000, ROT2 * 1000)); print("volant balaye :", YOKE.min(0), YOKE.max(0), len(YOKE))
    print("nuage", len(PTS)); print("triangles interieurs de la vitre", len(Ti))
    vis = noms[np.unique(LK[LK >= 0])]; print("PFD 1 : cap %.1f a %.1f, site %.1f a %.1f" % (AZ[LK == np.flatnonzero(CIBLES["PFD 1"])[0]].min(), AZ[LK == np.flatnonzero(CIBLES["PFD 1"])[0]].max(), EL[LK == np.flatnonzero(CIBLES["PFD 1"])[0]].min(), EL[LK == np.flatnonzero(CIBLES["PFD 1"])[0]].max()))
    for a in range(-100, 11, 10):      # bas du dehors visible par cap
        j = np.argmin(abs(AZ[0] - a)); q = DEHORS[:, j]; print("cap %4d : dehors de %s" % (a, ("%.1f a %.1f deg" % (EL[q, j].min(), EL[q, j].max())) if q.any() else "rien"))
    for z in np.arange(-3.6, -3.05, .1):
        for y in (.36, .42, .48, .54):
            for rho in (0, 90):
                r = pose_base(z, y, np.radians(rho))
                if r: print("base z %.2f y %.2f rho %d : x %.3f normale %s ecart sous les jupes %.2f a %.2f mm" % (z, y, rho, r[0][0], r[1], r[3], r[4]))
