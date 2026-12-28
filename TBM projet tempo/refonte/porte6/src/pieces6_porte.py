# -*- coding: utf-8 -*-
"""Module `porte6` : tout ce qu'on voit de la porte pilote FERMEE et de son entourage, a gauche et a droite, tire de la peau commune (peau.py).
Meme interface que les pieces_fus_* : pieces() rend [dict(p, nom, os_, libelle, ref, atlas, densite, detail, eclate...)] ; listes DECORS, LIGNES, FEUX. Ici p est un objet Blender (construire_fus.enregistre l'accepte) : ses normales sont exactes, il porte normales = "champ".
  mailles()  : numpy seul ($PY), rend {nom: (Maille, dict)} pour les controles.      pieces() : dans Blender ; ajoute levier, bouton, tirette, bouche d'air et surpiqures, repris de pieces_fus_porte_pilote.
Matieres (finitions.py) : haut z_sable = LIGHT SAND #CDC1AD ; bas z_cuir_paroi = BEIGE GRAY #A59786 ; creux moules z_moule_paroi ; joints joint_noir. Grain GARNITURE partout, CUIR sur le seul coussin d'accoudoir.
Unites : pouces en repere H ; mm pour tout ce qui est pose sur S (t en travers d'une courbe, + vers le dehors ; e au-dessus de S, + vers la cabine).
Sa part s'arrete : en arriere a montant_arriere_g/_d (joint compris), en haut a plafond_g/_d (joint compris), devant a avant_g/_d (cache par la planche), en bas au plancher ; autour de la porte, aux chants (10 mm de retombee) : tranche, baie, gaches et seuil sont au module du mecanisme."""
import os, sys, math
import numpy as np
ICI = os.path.dirname(os.path.abspath(__file__)).replace("\\", "/")
if ICI not in sys.path: sys.path.insert(0, ICI)
import peau as K
from peau import Maille, Courbe, IN

PP, FU = "PORTE_PILOTE", "FUSELAGE"
HAUT, BAS, MOULE, NOIR = "z_sable", "z_cuir_paroi", "z_moule_paroi", "joint_noir"
DECORS, LIGNES, FEUX = [], [], []
REMPLACE = ("PP_GARNITURE_HAUT", "PP_GARNITURE_BAS", "PP_ACCOUDOIR", "PP_BORDS_EMBRASURE", "PP_JOINT_GLACE", "PP_PLACARD", "PP_VOYANTS", "PP_VOYANTS_VERRE", "PP_REPERES", "PP_BOUCHE_AIR", "PP_TIRETTE", "PP_PLAQUE_PIED", "PP_COUTURES", "PP_COUTURE_ACC", "PP_LISERE", "PP_LEVIER_INT", "PP_BOUTON", "PP_BAGUE_BOUTON")          # pieces de pieces_fus_porte_pilote.py a ne plus prendre ; ses decors pp_limites_h, pp_limites_b, pp_pull_turn et pp_hold_to_unlock aussi (refaits ici, memes noms)
REMPLACE_COQUE = ("COQ_PAROI_G", "COQ_PAROI_D")          # objets de cockpit_d/zones/coque/sortie/coque_bas.blend a ne plus prendre ; COQ_PLAFOND : voir JOURNAL_porte.md
REMPLACE_VITRAGE = ("VITRE_PILOTE_CADRE_INT", "VITRE_PILOTE_AERATEUR", "VITRE_DROITE_CADRE_INT", "VITRE_DROITE_AERATEUR")          # pieces de pieces_fus_vitrage.py a ne plus prendre (l'ebrasement, son joint et la fente d'air les remplacent) ; VITRE_PB_CADRE_INT : a couper, voir retire_vitrage(). JOINT et VIS restent : ils sont dehors
GRAIN = dict(GARNITURE=dict(force=.45, cote_mm=44.0))                                 # a mettre a l'identique dans jeux_fus.DETAILS (force) et details.json (cote_mm) ; grains.py lit la meme table. Meme image : motif dominant 1,45 mm -> 1,0 mm, force divisee par deux
COINS = 3.7                                                                           # rayon (mm) des coins ou la ceinture croise le tour de porte : le plus petit que permet un bord roule de 2,5 + 1 mm
NICHE = "noir_mat"                                                                     # renfoncement du marchepied : noir, porte fermee on n'y voit que les bouts des montants (vrai TBM, refs/15 et refs/04)
RET = 10.0                                                                            # retombee des panneaux (mm) : recouvre les departs de la tranche et de la feuillure du mecanisme (6 mm derriere S)

# ------------------------------------------------------------------ releves repris de pieces_fus_porte_pilote (photos calees du vrai avion)
YT = [(-142.6, 3.0), (-141.6, 3.08), (-140.66, 3.25), (-135.9, 4.12), (-133.9, 4.45), (-130.7, 5.0), (-129.5, 5.05), (-128.3, 4.88), (-127.1, 4.52), (-125.9, 4.06), (-124.9, 3.70), (-124.2, 3.60), (-123.2, 3.70), (-122.1, 3.74), (-121.0, 3.68), (-120.0, 3.64), (-119.2, 3.72), (-118.0, 3.80), (-115.0, 3.8)]          # arete haute de l'accoudoir (a, y)
YB = [(-142.6, .95), (-141.6, 1.0), (-139.9, 1.26), (-134.6, 2.25), (-132.75, 2.70), (-131.4, 2.84), (-130.2, 2.74), (-129.2, 2.34), (-128.3, 1.86), (-127.3, 1.44), (-126.5, 1.24), (-125.7, 1.14), (-124.8, 1.10), (-122.1, 1.08), (-119.5, 1.08), (-116.0, 1.1)]          # arete basse ; devant, 0,7 po au-dessus du marchepied replie (y 0,4)
YBD = [(-142.6, .95), (-141.6, 1.0), (-139.9, 1.26), (-134.6, 2.25), (-132.75, 2.60), (-131.4, 2.66), (-129.0, 2.56), (-126.0, 2.36), (-124.0, 2.0), (-122.0, 1.62), (-119.5, 1.5), (-116.0, 1.5)]          # a droite : au-dessus de l'extincteur (y 1,8) et du coffret des disjoncteurs (y 1,30)
EA = [(-142.6, -16), (-141.9, -13), (-140.9, -4), (-139.4, 9), (-136.8, 22), (-133, 29), (-128, 31), (-122, 31), (-120, 28), (-118.7, 17), (-117.5, 3), (-116.6, -10), (-115.5, -20)]          # saillie de l'arete de l'accoudoir devant S (mm) : meurt dans la garniture aux deux bouts
XF = [(-150.0, 24.05), (-141.0, 24.05), (-136.0, 23.92), (-132.4, 23.74), (-125.0, 23.66), (-116.0, 23.45), (-110.0, 23.4)]                     # fond du creux : levier, bouton et arcs rouges y sont deja poses
POCHE = [(-139.95, 1.9), (-139.75, .6), (-139.2, -.33), (-138.2, -1.71), (-137.0, -2.5), (-135.7, -2.73), (-134.9, -2.73), (-133.9, -2.3), (-132.5, -.92), (-131.5, -.49), (-127.3, -.49), (-126.75, -.0), (-126.75, 1.28), (-129.3, 2.80), (-131.4, 3.22), (-133.0, 3.05)]
BUSE = {1: (np.array([22.12, 5.6, -119.3]), np.array([-.42938, .27959, -.85876]), 1.028), -1: (np.array([-22.566, 5.235, -118.248]), np.array([.5364, .5882, -.6053]), .90)}          # centre, axe, rayon du trou : bague de GAU_034 a gauche, DRO_011 a droite (places inchangees)
LEVIER, BOUTON = np.array([22.85, 5.93, -132.72]), np.array([23.50, 6.11, -124.83])


def _pch(x, T):
    """interpolation lisse (Hermite, tangentes d'Akima bornees) d'une table"""
    X, Y = np.array(T, float).T; h = np.diff(X); d = np.diff(Y) / h; m = np.r_[d[0], np.where(d[:-1] * d[1:] > 0, 2 * d[:-1] * d[1:] / np.where(d[:-1] + d[1:] == 0, 1, d[:-1] + d[1:]), 0), d[-1]]; x = np.clip(np.asarray(x, float), X[0], X[-1]); i = np.clip(np.searchsorted(X, x, side="right") - 1, 0, len(h) - 1); t = (x - X[i]) / h[i]
    return (1 + 2 * t) * (1 - t) ** 2 * Y[i] + t * (1 - t) ** 2 * h[i] * m[i] + t * t * (3 - 2 * t) * Y[i + 1] + t * t * (t - 1) * h[i] * m[i + 1]


def _s(x, a, b): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * t * (10 - 15 * t + 6 * t * t)          # montee douce, courbure continue
def _smax(a, b, k): h = np.maximum(k - np.abs(a - b), 0) / k; return np.maximum(a, b) + h * h * h * k / 6
def _smin(a, b, k): return -_smax(-a, -b, k)
def _n(v): v = np.asarray(v, float); return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-15)


# ------------------------------------------------------------------ outils de maillage
def _tan(P, axe):
    """tangentes par la parabole de trois points voisins, au vrai pas : juste meme quand les rangs sont inegaux ; un bout trop courbe garde sa corde"""
    P = np.moveaxis(P, axe, 0); d = np.diff(P, axis=0); l = np.linalg.norm(d, axis=2, keepdims=True); c = d / np.maximum(l, 1e-12); z = l < 1e-9; T = np.empty_like(P); T[0], T[-1] = c[0], c[-1]
    if len(P) > 2:
        a, b = l[:-1], l[1:]; m = (c[:-1] * b + c[1:] * a) / np.maximum(a + b, 1e-12); m = np.where(z[:-1], c[1:], np.where(z[1:], c[:-1], m)); T[1:-1] = m
        for i, j in ((0, 0), (-1, -1)): e = 2 * c[i] - _n(m[j]); T[i] = np.where((e * c[i]).sum(1, keepdims=True) > .8, e, c[i])
    return np.moveaxis(T, 0, axe)


def nappe(P, tag, vers, boucle=False, U=None, N0=None, N1=None):
    """nappe de quadrilateres. P (m rangs, n stations, 3) en pouces ; vers : direction(s) (3,) ou (m, n, 3) du cote vu ; boucle : la derniere station rejoint la premiere ; N0, N1 : normales imposees au premier et au dernier rang ; U : UV (m, n[+1], 2) en mm."""
    P = np.asarray(P, float); m, n = P.shape[:2]
    if boucle: P = np.concatenate([P, P[:, :1]], 1); D = np.concatenate([P[:, -2:-1], P, P[:, 1:2]], 1); du = _tan(D, 1)[:, 1:-1]
    else: du = _tan(P, 1)
    dv = _tan(P, 0)
    N = _n(np.cross(du, dv)); k = P.shape[1]; w = np.broadcast_to(np.asarray(vers, float), (m, n, 3)) if np.ndim(vers) != 3 else np.asarray(vers, float)
    if boucle: w = np.concatenate([w, w[:, :1]], 1)
    s = 1.0 if (N * w).sum() > 0 else -1.0; N = N * s
    for r, v in ((0, N0), (-1, N1)):
        if v is not None: N[r] = np.concatenate([v, v[:1]], 0) if boucle and len(v) == n else v
    if U is None:
        lu = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P[m // 2], axis=0), axis=1))] * IN; lv = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=2).mean(1))] * IN; U = np.stack([np.broadcast_to(lu, (m, k)), np.broadcast_to(lv[:, None], (m, k))], -1) * [1, s]
    i, j = np.meshgrid(np.arange(m - 1), np.arange(k - 1), indexing="ij"); a = (i * k + j).ravel(); F = np.stack([a, a + 1, a + k + 1, a + k], 1); F = F if s > 0 else F[:, ::-1]
    return Maille(P.reshape(-1, 3), N.reshape(-1, 3), F, np.asarray(U, float).reshape(-1, 2), tag)


def stations_(c, pas_mm):
    """stations d'un contour ; petit trou (moins de 260 mm de tour) : 7,5 degres au lieu de 3,8, fleche sous 0,03 mm ; glaces : c.stations, partagees avec l'ebrasement ; le reste : au plus juste"""
    if c.ferme and c.longueur_mm < 260: return c.stations(pas_mm, 7.5 if c.longueur_mm > 90 else 12.0)
    return c.stations(pas_mm) if not c.ferme or (c.nom or "").startswith("vitre") else sobre(c, pas_mm)


_SO = {}


def sobre(c, pas_mm, angle=3.8, corde_mm=.07, h=.4):
    """stations d'une boucle, le moins possible : chacune va aussi loin que le permettent pas_mm, corde_mm de fleche et `angle` degres avec la precedente ; un pas ne depasse pas 2,2 fois le precedent"""
    k = (c.q.tobytes(), pas_mm, angle)
    if k in _SO: return _SO[k]
    n = int(c.longueur_mm / h); x = np.arange(n + 1) * (c.longueur_mm / n); P = c.p(x[:-1]) * IN; g = np.ones(5) / 5; P = np.stack([np.convolve(np.r_[P[-2:, a], P[:, a], P[:2, a]], g, "valid") for a in range(3)], 1); w = int(pas_mm / h); Q = np.concatenate([P, P[:w + 2]]); i, L, u, m = 0, [0], None, w
    while i < n:
        j = np.arange(1, min(m, n - i, w) + 1); D = Q[i + j] - Q[i]; l = np.linalg.norm(D, axis=1); d = D / l[:, None]; R = Q[i + 1:i + j[-1] + 1] - Q[i]; t = R @ d.T; f = np.sqrt(np.maximum((R * R).sum(1)[:, None] - t * t, 0)); f = np.where(np.arange(len(j))[:, None] <= np.arange(len(j)), f, 0).max(0); ok = f <= corde_mm
        if u is not None: ok &= np.degrees(np.arccos(np.clip(d @ u, -1, 1))) <= angle
        a = 1 if not ok[0] else (len(j) if ok.all() else int(np.argmin(ok))); i += a; L.append(i); u = d[a - 1]; m = max(3, int(a * 2.2))
    if len(L) > 3 and L[-1] - L[-2] < .4 * (L[-2] - L[-3]): L.pop(-2)
    _SO[k] = x[np.array(L[:-1])]; return _SO[k]


def panneau_(ext, trous=(), bord_mm=2.5, garde_mm=1.0, retombee_mm=RET, pas_mm=30.0, pas_trous=None, maille_mm=(45., 60.), relief=None, tol_mm=.35, tol_deg=8.0, tours=5, cache=None, grille=None, bord_var=None, fin=None):
    """K.panneau, plus un raffinement : une arete se coupe tant que la surface vraie (relief compris) s'en ecarte de tol_mm ou que sa normale s'ecarte de tol_deg de l'interpolee. Plat : grandes mailles ; relief : petites. Trous a bord vif, sans chant. cache(q) : zone couverte par une autre piece, pas raffinee puis retiree. grille : (aller, retour, iso) : carte deformee ou la grille suit le relief, et iso(q) : zone ou les mailles restent trapues."""
    ext = K.C(ext); q0 = ext.q.mean(0); D = []
    for i, (c, s, b, h) in enumerate([(ext, 1, bord_mm, retombee_mm)] + [(K.C(t), -1, 0, 0) for t in trous]): R, ch = K._rangs(b, h, garde_mm, 3); R, ch = (R, ch) if i or bord_var is None else _rangs_var(c, stations_(c, pas_mm), R, ch, b, garde_mm, bord_var); D.append(K._boucle(c, s, pas_mm if i == 0 or not pas_trous else pas_trous[i - 1], R, ch, relief, q0, 0.0, stations_(c, pas_mm if i == 0 or not pas_trous else pas_trous[i - 1])))
    al, re, iso = grille or (lambda q: q, lambda q: q, lambda q: np.ones(len(q), bool)); X, F = K.remplit([al(d[0]) for d in D], maille_mm); X = np.r_[np.concatenate([d[0] for d in D]), re(X[sum(len(d[0]) for d in D):])]; nb = [len(d[0]) for d in D]; ni = sum(nb); F = np.r_[F[:, :3], F[F[:, 3] >= 0][:, [0, 2, 3]]]; o = np.r_[0, np.cumsum(nb)]; P, N = K._pose(X, 0.0, relief)
    fixes = {tuple(sorted((o[k] + i, o[k] + (i + 1) % nb[k]))) for k in range(len(nb)) for i in range(nb[k])}
    for _ in range(tours if relief else 2):
        E = np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1); U, iv = np.unique(E, axis=0, return_inverse=True); iv = iv.reshape(3, -1).T; lib = np.array([tuple(e) not in fixes for e in U.tolist()]); M = (X[U[:, 0]] + X[U[:, 1]]) / 2; Pm, Nm = K._pose(M, 0.0, relief); L = np.linalg.norm(P[U[:, 0]] - P[U[:, 1]], axis=1) * IN
        e = np.linalg.norm(Pm - (P[U[:, 0]] + P[U[:, 1]]) / 2, axis=1) * IN; a = np.degrees(np.arccos(np.clip((Nm * _n(N[U[:, 0]] + N[U[:, 1]])).sum(1), -1, 1))); fi = fin(M) if fin else 1.0; k = lib & (((e > tol_mm * fi) & (L > 5 * fi)) | ((a > tol_deg) & (L > 7 * fi))); k &= ~cache(M) if cache else True
        if not k.any(): break
        lg = iv[np.arange(len(F)), (L * (1 + 1e-7 * np.arange(len(L))))[iv].argmax(1)]
        while True:                                                                   # la plus longue arete d'un triangle touche se coupe aussi : pas d'eclats
            b = lib[lg] & k[iv].any(1) & ~k[lg] & iso(X[F].mean(1))
            if not b.any(): break
            k[lg[b]] = True
        nu = np.where(k, len(X) + np.cumsum(k) - 1, -1); X, P, N = np.r_[X, M[k]], np.r_[P, Pm[k]], np.r_[N, Nm[k]]; G = []; mi = nu[iv]; nk = (mi >= 0).sum(1); G.append(F[nk == 0])
        f, m = F[nk == 3], mi[nk == 3]; G += [np.stack(x, 1) for x in ((f[:, 0], m[:, 0], m[:, 2]), (f[:, 1], m[:, 1], m[:, 0]), (f[:, 2], m[:, 2], m[:, 1]), (m[:, 0], m[:, 1], m[:, 2]))]
        for t in range(3):
            g = (nk == 1) & (mi[:, t] >= 0); f = np.roll(F[g], -t, 1); m = mi[g, t]; G += [np.stack([f[:, 0], m, f[:, 2]], 1), np.stack([m, f[:, 1], f[:, 2]], 1)]
            g = (nk == 2) & (mi[:, t] < 0); f = np.roll(F[g], -t, 1); m1, m2 = mi[g, (t + 1) % 3], mi[g, (t + 2) % 3]; c = np.linalg.norm(P[f[:, 0]] - P[m1], axis=1) < np.linalg.norm(P[f[:, 1]] - P[m2], axis=1); G.append(np.stack([m1, f[:, 2], m2], 1)); G += [np.where(c[:, None], np.stack([f[:, 0], f[:, 1], m1], 1), np.stack([f[:, 0], f[:, 1], m2], 1)), np.where(c[:, None], np.stack([f[:, 0], m1, m2], 1), np.stack([f[:, 1], m1, m2], 1))]
        F = np.concatenate(G).astype(int)
    if relief: F = _bascule(F, P, N, fixes)
    if cache: F = F[~cache(X)[F].all(1)]
    V, NN, UU, Fa, dec = [P[ni:]], [N[ni:]], [K.uv(X[ni:], q0)], [], [len(P) - ni]
    for d in D: V.append(d[1]); NN.append(d[2]); UU.append(d[3]); Fa.append(d[4] + dec[-1]); dec.append(dec[-1] + len(d[1]))
    co = np.concatenate([dec[i] + np.arange(nb[i]) for i in range(len(D))] + [np.arange(len(P) - ni)]); G = np.c_[co[F], np.full(len(F), -1)]; return K.detend(Maille(np.concatenate(V), np.concatenate(NN), np.r_[G, np.concatenate(Fa)], np.concatenate(UU)))


def _rangs_var(c, l, R, ch, b, g, f):
    """rangs du bord roule dont le rayon change le long du contour : f(points H) -> rayon en mm"""
    r = np.asarray(f(c.p(l)), float); w = np.array([math.asin(min(1, s)) for _, _, s, _ in R]); co = lambda v: v[:, None]
    return [(co(r + g if k == 0 else r - r * math.sin(x)), 0.0 if k == 0 else -(r - r * math.cos(x)), R[k][2], co(0 * r if k == 0 else g + r * x)) for k, x in enumerate(w)], [(co(0 * r), -r, 1., co(g + r * math.pi / 2)), (ch[1][0], ch[1][1], 1., co(g + r * math.pi / 2 - r - ch[1][1]))]


def bord_avant(P):
    """bord roule de la garniture haute de porte : 5 mm le long du chant avant, 2,5 mm aux coins de la ceinture et des l'etiquette HANDLE HERE, qui occupe toute la largeur du montant"""
    y, a = P[:, 1], P[:, 2]; return 2.5 + 2.5 * np.where(a > -124, _s(y, 8.6, 10.4) * (1 - _s(y, 18.0, 20.5)), 0.0)


def _bascule(F, P, N, fixes, tours=6):
    """bascule l'arete commune de deux triangles quand cela rapproche leurs faces des normales de la surface : enleve les eclats au bord des bossages"""
    F = F.copy()
    def ac(f): g = _n(np.cross(P[f[1]] - P[f[0]], P[f[2]] - P[f[0]])); return float((N[f] @ g).min())
    G = _n(np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]])); A = (N[F] * G[:, None]).sum(2).min(1); E = {}
    for i, t in enumerate(F.tolist()):
        for k in range(3): E[(t[k], t[(k + 1) % 3])] = i
    for _ in range(tours):
        n = 0
        for i in np.flatnonzero(A < .90):
            t = F[i].tolist(); m = None
            for k in range(3):
                a, b, c = t[k], t[(k + 1) % 3], t[(k + 2) % 3]; j = E.get((b, a))
                if j is None or (min(a, b), max(a, b)) in fixes: continue
                u = F[j].tolist(); d = next(x for x in u if x not in (a, b)); f, g = np.array([c, a, d]), np.array([d, b, c]); q = min(ac(f), ac(g))
                if q > min(A[i], A[j]) + .02 and (m is None or q > m[0]) and (c, d) not in E and (d, c) not in E: m = (q, j, f, g, a, b)
            if m is None: continue
            q, j, f, g, a, b = m
            for w in (i, j):
                x = F[w].tolist()
                for k in range(3): E.pop((x[k], x[(k + 1) % 3]), None)
            F[i], F[j] = f, g; A[i], A[j] = ac(f), ac(g); n += 1
            for w in (i, j):
                x = F[w].tolist()
                for k in range(3): E[(x[k], x[(k + 1) % 3])] = w
        if not n: break
    return F


def arrondi(L, cote=1, r_max=60.0):
    """polygone (y, a) a sommets arrondis au plus large que ses cotes permettent, dans la carte"""
    Q = np.array(L, float); n = len(Q); lo = np.linalg.norm(np.roll(Q, -1, 0) - Q, axis=1); o = []
    for i in range(n):
        p, a, b = Q[i], _n(Q[i - 1] - Q[i]), _n(Q[(i + 1) % n] - Q[i]); w = math.acos(np.clip(a @ b, -1, 1)); t = min(.49 * min(lo[i - 1], lo[i]), r_max / IN / math.tan(w / 2) if w < 3.14 else 9); u, v = p + a * t, p + b * t; f = np.linspace(0, 1, 17)[:, None]; r = t * math.tan(w / 2); c = p + _n(a + b) * r / math.sin(w / 2) if w < 3.13 else None
        if c is None: o += [u, v]; continue
        an = math.pi - w; o += list(c + ((u - c) * np.sin((1 - f) * an) + (v - c) * np.sin(f * an)) / math.sin(an))
    return K.boucle([K.flanc(np.array([x[0]]), np.array([x[1]]), cote)[0] for x in o], .10)


def _arc(t0, e0, r, a0, a1, n=4): return [(t0 + r * math.cos(math.radians(a)), e0 + r * math.sin(math.radians(a))) for a in np.linspace(a0, a1, n + 1)]


def tour(c, profil, tag, base=None, l=None, pas_mm=10.0, sens="dedans", tangent=False):
    """profil [(t, e)...] en mm pose le long de la courbe c, e compte au-dessus de S + base(q). sens : cote vu, "dedans", "dehors" ou "cabine". tangent : le premier rang prend la normale du panneau (raccord sans arete)."""
    l = stations_(c, pas_mm) if l is None else l; q, n = c.a(l), c.normale(l); Q = [q + n * (t / IN) for t, _ in profil]; P = np.stack([K.point(x, e + (base(x) if base else 0.0)) for x, (_, e) in zip(Q, profil)]); Nq = K.normale(q)
    W = K._unit(K._ev(K._CS, q, 1, 0) * n[:, :1] + K._ev(K._CS, q, 0, 1) * n[:, 1:]); v = dict(dedans=-W + .3 * Nq, dehors=W + .3 * Nq, cabine=Nq)[sens]
    return nappe(P, tag, np.broadcast_to(v, P.shape), c.ferme, N0=K._pose(Q[0], 0.0, base)[1] if tangent else None)


def fond(P, tag, base, e_mm, N):
    """fond plat ferme sur les points memes du dernier rang du flanc"""
    q = K.vers_carte(P)[0]; X, F = K.remplit([q], (30., 30.)); V, M = K._pose(X[len(q):], e_mm, base); V, M = np.r_[P, V], np.r_[N, M]; return Maille(V, M, F, K.uv(X, q.mean(0)), tag)


def cercle_S(q0, r_mm, n=0):
    """cercle de rayon r_mm sur S autour du point de carte q0"""
    w = np.linspace(0, 2 * np.pi, 361)[:-1]; return Courbe(K._etale(np.asarray(q0, float), np.stack([r_mm * np.cos(w), r_mm * np.sin(w)], 1)), True)


def boutonniere(c, l0, l1, larg_mm):
    """contour a bouts ronds, large de larg_mm, le long de la courbe c entre les abscisses l0 et l1 (centres des bouts)"""
    l = np.linspace(l0, l1, 160); q, n = c.a(l), c.normale(l); r = larg_mm / 2 / IN; E, F, G = K.metrique(q); t = _n(q[-1:] - q[-2:-1])[0], _n(q[1:2] - q[:1])[0]
    def bout(i, s):
        u = n[i]; h = c.tangente(l[i])[0]; h = h / math.sqrt(float(E[i] * h[0] ** 2 + 2 * F[i] * h[0] * h[1] + G[i] * h[1] ** 2)); w = np.linspace(0, np.pi, 40)[1:-1, None]; return q[i] + s * r * (u * np.cos(w) + h * np.sin(w))
    return Courbe(np.concatenate([q + n * r, bout(-1, 1.0), (q - n * r)[::-1], bout(0, -1.0)]), True)


def poche(c, prof, r, tag, tag_fond=None, base=None, depouille=2.0, r_fond=4.0, pas_mm=9.0, n=(3, 3)):
    """evidement dans un panneau perce de c (bord_trous_mm = 0) : bord roule r, flanc depouille, conge, fond ; prof en mm sous la face"""
    w = np.linspace(0, math.pi / 2, n[1] + 1); haut = [(-r * math.sin(x), -r * (1 - math.cos(x))) for x in np.linspace(0, math.pi / 2, n[0] + 1)]; r_fond = min(r_fond, (prof - r) * .8); d = depouille; z1 = -prof + r_fond; bas = [(-r - d - r_fond * (1 - math.cos(x)), z1 - r_fond * math.sin(x)) for x in w]
    m = tour(c, haut + bas, tag, base, pas_mm=pas_mm, tangent=True); k = len(stations_(c, pas_mm)); a = len(haut + bas) * (k + 1); g = slice(a - k - 1, a - 1); n = K._pose(c.a(stations_(c, pas_mm)), 0.0, base)[1]; m.N[a - k - 1:a] = np.r_[n, n[:1]]; return m + fond(m.V[g], tag_fond or tag, base, -prof, n)


# ------------------------------------------------------------------ courbes propres a cette part
_M = {}


def vitre_poignee():
    """ouverture de la glace dans la garniture de porte : la courbe commune vitre_porte, dont l'arete recule un peu au droit de la prise de main (photo 07 du 26/12, 22 h) : pieces6_prise.contour(). La glace, elle, ne bouge pas ; son bord visible en bas est redresse : pieces6_prise.verre6()."""
    if "vp" in _M: return _M["vp"]
    import pieces6_prise as PR
    r = PR.contour(); _M["vp"] = r; K._MEMO["vitre_porte6"] = r; K._MEMO["verre_vitre_porte6"] = PR.verre6(); return r


def creneau():
    """bord du renfoncement du marchepied dans la garniture de porte : du bord avant (y 1,35) a l'arriere (a -125,2), puis jusqu'au bas ; ouvert devant et dessous (note du mecanisme)"""
    P = [(1.35, -113.5), (1.35, -115.5), (1.35, -118.0), (1.35, -120.5), (1.35, -122.8), (1.22, -124.05), (.75, -124.85), (0.0, -125.17), (-1.2, -125.25), (-3.5, -125.25), (-6.0, -125.25), (-8.5, -125.25), (-11.0, -125.25), (-12.5, -125.25)]; return K.ligne([K.flanc(y, a, 1)[0] for y, a in P], .18)


def echancrure():
    """echancrure de l'entourage sous la porte, pour les montants du marchepied et le nez de seuil"""
    P = [(-6.5, -125.75), (-8.0, -125.75), (-9.6, -125.75), (-10.9, -125.7), (-11.65, -125.2), (-11.95, -124.2), (-11.95, -122.0), (-11.95, -119.6), (-11.7, -118.2), (-11.0, -117.5), (-9.6, -117.3), (-8.0, -117.3), (-6.5, -117.3)]; return K.ligne([K.flanc(y, a, 1)[0] for y, a in P], .15)


def joue_echancrure():
    """joue de l'echancrure, jusqu'a 75 mm derriere S : ferme les deux jours de part et d'autre du seuil"""
    e = echancrure(); l = e.stations(9); d = K.C("porte_pilote").proche(e.a(l))[1]; l = l[d > 2.4]; return tour(e, [(0, -2.6), (0, -9), (0, -75)], BAS, None, l=l, sens="dehors" if e.proche(_vers_q(-10.5, -121))[1][0] > 0 else "dedans")


def entaille(cote):
    """encoche au bord avant de la paroi basse, autour de la platine et de la poignee PAL_005 (PAL_010 a droite) : elles sont 20 a 34 mm derriere S"""
    P = [(1.72, -110.2), (1.72, -111.4), (1.72, -112.6), (1.70, -113.1), (1.42, -113.52), (.95, -113.68), (-.4, -113.68), (-1.75, -113.68), (-2.2, -113.52), (-2.48, -113.1), (-2.5, -112.6), (-2.5, -111.4), (-2.5, -110.2)]; return K.ligne([K.flanc(y, a, cote)[0] for y, a in P], .12)


def paroi_entaille(cote):
    """joue de l'encoche, de la face a 36 mm derriere"""
    e = entaille(cote); l = e.stations(10); l = l[e.p(l)[:, 2] < -111.75]; c = _vers_q(-.4, -112.5, cote); return tour(e, [(0, -2.6), (0, -36)], BAS, None, l=l, sens="dehors" if e.proche(c)[1][0] > 0 else "dedans")


def _miroir(q, cote): q = K._q(q); return q if cote > 0 else q * [-1, 1]


# ------------------------------------------------------------------ relief de la garniture basse
def e_x(q, xf, cote):
    """hauteur e (mm) telle que le point soit a |x| = xf"""
    P, N = K.point(q), K.normale(q); return IN * (cote * xf - P[:, 0]) / np.where(np.abs(N[:, 0]) < .2, -.2 * cote, N[:, 0])


def e_plan(q, C, n): P, N = K.point(q), K.normale(q); return IN * ((C - P) @ n) / np.maximum(N @ n, .12)


def relief_bas(cote):
    """creux du levier sous la ceinture, bossage de la bouche d'air ; nul au bord de la porte, le long de la ceinture et sous l'accoudoir"""
    Cb, nb, _ = BUSE[cote]; nb = _n(nb); T = YB if cote > 0 else YBD; e0 = 6.0 if cote > 0 else 4.0

    def f(q):
        q = K._q(q); P = K.point(q); y, a = P[:, 1], P[:, 2]; d = -K.C("porte_pilote").proche(_miroir(q, cote))[1]; dc = (K._y_ceinture(a) - y) * IN; b = e_x(q, _pch(a, XF), cote) * _s(dc, 4, np.interp(a, [-128, -121], [54, 38])) * _s(d, 12, 66) * _s(y, _pch(a, T) + .55, _pch(a, YT) - .30)
        h = _smin(e_plan(q, Cb, nb), np.full(len(q), e0 + 35.0), 18.0); w = _s(a, Cb[2] + 3.1, Cb[2] + .75) * _s(np.abs(y - Cb[1]), 2.45, 1.10) * _s(dc, 5, 30); g = w > 0; r = b.copy(); r[g] = b[g] + w[g] * (_smax(b[g], h[g], 14.0) - b[g]); return r
    return f


def grille_bas(cote):
    """grille couchee le long de la ceinture, rangs 2,6 fois plus serres sur les 60 mm qui la suivent (retour du creux)"""
    c = K.C("ceinture_g").q; c = c[np.argsort(c[:, 1])]; sc = lambda a: np.interp(a, c[:, 1], c[:, 0]); U, Y = np.array([-50, 0, 2.4, 3.2, 90.]), np.array([-50, 0, 6.2, 7.4, 94.2])
    def al(q): v = q[:, 0] * cote - sc(q[:, 1]); return np.stack([(np.interp(v, U, Y) + 37) * cote, q[:, 1]], 1)
    def re(q): v = np.interp(q[:, 0] * cote - 37, Y, U); return np.stack([(v + sc(q[:, 1])) * cote, q[:, 1]], 1)
    def iso(q): v = q[:, 0] * cote - sc(q[:, 1]); return (q[:, 1] > BUSE[cote][0][2] - 2.2) | (v > 3.0) | (K.C("porte_pilote").proche(_miroir(q, cote))[1] > -75)
    return al, re, iso


def sous_accoudoir(cote):
    """zone de la garniture basse enfermee dans l'accoudoir : 6 mm au moins en dedans de ses bords"""
    T = YB if cote > 0 else YBD
    def f(q): P = K.point(q); y, a = P[:, 1], P[:, 2]; return (a > -139.6) & (a < -119.4) & (y > _pch(a, T) + .15) & (y < _pch(a, YT) - .50)
    return f


def trou_buse(cote):
    """trou de la bouche d'air dans le bossage : cercle d'axe n projete dans la carte"""
    C, n, r = BUSE[cote]; n = _n(n); u = _n(np.cross([0, 1.0, 0], n)); v = np.cross(n, u); w = np.linspace(0, 2 * np.pi, 145)[:-1]; P = C + r * (np.cos(w)[:, None] * u + np.sin(w)[:, None] * v)
    q = K.vers_carte(P)[0]; return Courbe(q, True), (C, n, u, v, r)


def fond_buse(g, base):
    """fut noir derriere la bouche d'air : du bord du trou au fond plat"""
    c, (C, n, u, v, r) = g; l = c.stations(8); P0 = K._pose(c.a(l), 0.0, base)[0]; X = P0 - C; w = np.arctan2(X @ v, X @ u); R = np.stack([np.cos(w), np.sin(w)], 1); f = lambda k, h: C + (R[:, :1] * u + R[:, 1:] * v) * (r * k) + n * h          # droit : la boule de GAU_034 (rayon 1,013 po, 0,683 po derriere la bague) y tient sans le toucher
    G = np.stack([P0, f(1.0, -.74)]); m = nappe(G, "noir_mat", np.broadcast_to(C - f(1, 0), G.shape), True); G = np.stack([f(1.0, -.74), f(.02, -.74)]); return m + nappe(G, "noir_mat", n, True)


# ------------------------------------------------------------------ garniture de porte
def _vers_q(y, a, cote=1): return K.flanc(y, a, cote)[0]


def places_voyants():
    """4 reperes : (point de carte, rayon du trou mm). Places de REFERENCES §5 ramenees a 17 mm au moins du bord de la porte"""
    c = K.C("porte_pilote"); L = []
    for y, a in ((24.29, -144.21), (24.42, -129.44), (16.47, -119.11)):
        q = _vers_q(y, a); l, d = c.proche(q)
        if d[0] > -12.5: q = (c.a(l) - c.normale(l) * (12.5 / IN))[0]          # releves sur F-HAHF (28/12)
        L.append((q, 5.75))
    v = vitre_poignee(); q = L[0][0]; l, d = v.proche(q); L[0] = ((v.a(l) + v.normale(l) * (max(d[0], 11.5) / IN))[0], 5.75)          # celui de l'arriere reste sur la face plate, hors de l'arrondi de la glace
    return L + [(_vers_q(5.12, -136.1), 12.5)]


def fente_air(cote=1):
    """fente courbe de desembuage au coin avant de la glace, dans la garniture claire : 76 x 10 mm, a 17 mm de l'ouverture ; a droite la meme (elle remplace VITRE_DROITE_AERATEUR)"""
    c = K.C("vitre_porte" if cote > 0 else "vitre_droite"); l = float(c.proche(_vers_q(12.3, -117.0, cote))[0][0]); L = c.longueur_mm; d = Courbe(c.a(np.linspace(l - 60, l + 60, 240)), False).decale(17.0); m = d.longueur_mm / 2; return boutonniere(d, m - 33.0, m + 33.0, 10.0)


def poche_fente(fa): return poche(fa, 7.0, .8, "noir_mat", "noir_mat", depouille=.4, r_fond=.8, pas_mm=6, n=(3, 1))          # noire des le bord : elle se lit comme une fente (photos 04 et 06 du 26/12)


def _prise(): import pieces6_prise as PR; return PR


def P8():
    """garniture basse, accoudoir, bouche d'air et platine de la porte pilote refaits le 28/12 (le flanc droit garde les fonctions d'ici)"""
    import pieces6_porte8; return pieces6_porte8


def voyants(L, base, pas=5):
    """puits noir court autour de chaque repere ; rend la maille et les reperes 3D (4, 4) : Z vers la cabine, X vers le nez"""
    r = 0; M_ = []
    for q, R_ in L:
        c = cercle_S(q, R_); P, N = K._pose(q, 0.0, base); r = r + tour(c, [(0, 0), (-.32, -.13), (-.46, -.45)], HAUT if base is None else BAS, base, pas_mm=pas, tangent=True) + tour(c, [(-.46, -.45), (-.46, -5.6)], "noir_mat", base, pas_mm=pas) + fond(K._pose(c.a(stations_(c, pas)) - c.normale(stations_(c, pas)) * (.46 / IN), -5.6, base)[0], "noir_mat", base, -5.6, K._pose(c.a(stations_(c, pas)), 0.0, base)[1]); z = N[0]; x = np.array([0, 0, 1.0]); x = _n(x - (x @ z) * z); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2] = x, np.cross(z, x), z
        T_ = K._pose(c.a(np.linspace(0, c.l[-1], 97)[:-1]), 0.0, base)[0]; ce = T_.mean(0); D_ = (T_ - ce) @ M[:3, :2]; w_, v_ = np.linalg.eigh(D_.T @ D_ / len(D_) * 2); M[:3, :2] = M[:3, :2] @ (v_ * np.sqrt(w_) @ v_.T) * (IN / R_); M[:3, 3] = P[0] + z * ((ce - P[0]) @ z) + M[:3, :2] @ np.linalg.lstsq(M[:3, :2], ce - P[0], rcond=None)[0]; M_.append((M, R_))          # le trou, trace sur la carte de la peau, est un peu ovale : la bague et le disque prennent sa vraie forme
    return r, M_


def garniture_haut():
    import pieces6_prise as PR                                                        # ebrasement de la glace avec la prise de main, ouverte vers la VITRE (DEMANDE_PRISE_DE_MAIN.md)
    c = vitre_poignee(); ext, _ = K.decoupe("porte_haut", 1.5, COINS); V = [v for v in places_voyants()[:3]]; vo = [cercle_S(q, r) for q, r in V]
    m = panneau_(ext, [c] + vo, pas_mm=30, pas_trous=[24, 1.5, 1.5, 1.5], bord_var=bord_avant).etiquette(HAUT)
    m = m + PR.ebrasement()                                                        # avec la fente de desembuage dans l'arrondi du coin (pieces6_fente.py)
    return m + voyants(V, None, 1.5)[0]          # pas fin : a 5 mm un trou de 11,5 mm n'avait que 7 cotes et debordait du filet


def niche(cr):
    """paroi et fond du renfoncement du marchepied : 34 mm derriere S, ouvert au bord avant et au bas de la porte"""
    R = K.C("porte_pilote").decale(-K.JEU_PORTE / 2); g = _cote_porte(cr); w = cr.decale(g * .75); l = w.stations(40, 9.0, .2); d = R.proche(w.a(l))[1]; i = np.flatnonzero(d < 0); la, lb = l[i[0]], l[i[-1]]
    if i[0] > 0: la = np.interp(0, [d[i[0]], d[i[0] - 1]], [l[i[0]], l[i[0] - 1]])
    if i[-1] < len(l) - 1: lb = np.interp(0, [d[i[-1]], d[i[-1] + 1]], [l[i[-1]], l[i[-1] + 1]])
    l = np.r_[la + .3, l[(l > la + 2) & (l < lb - 2)], lb - .3]; s = -g; p = [(0, -2.6), (0, -9), (s * .6, -17), (s * 1.2, -26)] + [(s * (1.2 + 8 * (1 - math.cos(x))), -26 - 8 * math.sin(x)) for x in np.linspace(0, math.pi / 2, 4)[1:]]; m = tour(w, p, NICHE, None, l=l, sens="dehors" if s > 0 else "dedans")
    f = K.contour([(cr.decale(s * 5.5), None), (R.decale(.75), _vers_q(-9, -118.2))], _vers_q(-5, -121), 1.5, 6.0); return m + K.panneau(f, bord_mm=0, retombee_mm=0, garde_mm=0, pas_mm=60, maille_mm=(80, 80), e_mm=-34.0).etiquette(NICHE)


def _cote_porte(cr):
    """+1 si la garniture (derriere et au-dessus du creneau) est du cote « dehors » de la courbe"""
    return 1.0 if cr.proche(_vers_q(-4, -129))[1][0] > 0 else -1.0


def garniture_bas():
    B = relief_bas(1); cr = creneau(); R = K.C("porte_pilote").decale(-(K.JEU_PORTE - 1.5) / 2)
    ext = K.contour([(R, _vers_q(-3, -139.9)), "ceinture_g", (R, _vers_q(5, -115.75)), cr], _vers_q(6, -130), 1.5, [COINS, COINS, 5.0, 5.0])
    po = arrondi([(y, a) for a, y in POCHE]); g = trou_buse(1); V = places_voyants()[3:]; vo = [cercle_S(q, r) for q, r in V]
    m = panneau_(ext, [po, g[0]] + vo, pas_mm=30, pas_trous=[18, 8, 5], maille_mm=(11., 34.), relief=B, cache=sous_accoudoir(1), grille=grille_bas(1), tol_mm=.6, tol_deg=13.0).etiquette(BAS)
    return m + poche(po, 58.0, 4.0, BAS, MOULE, B, depouille=4, r_fond=7, pas_mm=18, n=(3, 2)) + niche(cr) + fond_buse(g, B) + voyants(V, B)[0]


# ------------------------------------------------------------------ accoudoir
def _y_dessus(x, a): t = np.interp(a, [-128.5, -124.5], [.02, .20]); return _pch(a, YT) + t * np.clip(np.abs(x) - 20.9, -.4, 3.2)


TIRETTE = np.array([[.106, .975, -.196, 22.05], [.039, .193, .98, 3.968], [.994, -.112, -.018, -122.3], [0, 0, 0, 1.0]])          # repere de la tirette (inchange) : X le long de l'accoudoir, Z vers le haut


def accoudoir(cote=1, tirette=True):
    """coussin : dessus presque plat, arete ronde de 9 mm, joue bombee, retour dessous ; ses deux bouts meurent dans la garniture"""
    T = YB if cote > 0 else YBD; A = np.unique(np.r_[np.linspace(-141.5, -116.3, 49), -123.78, -120.82]); A = A[np.r_[True, np.diff(A) > .12]]; xw = _pch(A, XF) + .10; yb = _pch(A, T); yt = _pch(A, YT); q = K.flanc(yt - .4, A, 1); xs = K.point(q)[:, 0]; xe = xs - _pch(A, EA) / IN; r1, r2 = .36, .24
    ma, mb = 22.05 - .43 + .106 * (A + 122.3), 22.05 + .43 + .106 * (A + 122.3); R = []
    fin = xe + r1; ha = np.maximum(ma, fin + .05); hb = np.clip(mb, ha + .1, None); xw = np.maximum(xw, hb + .25)
    for x in (xw, (xw + hb) / 2, hb, (ha + hb) / 2, ha, (ha + fin) / 2): R.append(np.stack([x, _y_dessus(x, A), A], 1))
    p = np.interp(A, [-128.5, -124.5], [.02, .20]); y0 = _y_dessus(xe + r1, A)
    for w in np.radians([90, 75, 60, 45, 30, 15, 0]): R.append(np.stack([xe + r1 - r1 * np.cos(w), y0 - r1 + r1 * np.sin(w) - p * r1 * np.cos(w) * .0, A], 1))
    xb = xe + .26; h = y0 - r1 - yb - r2
    for f in (.25, .5, .75): R.append(np.stack([xe + (xb - xe) * f * f - .075 * np.sin(math.pi * f) ** 1.5, y0 - r1 - h * f, A], 1))
    for w in np.radians([0, 30, 60, 90]): R.append(np.stack([xb + r2 - r2 * np.cos(w), yb + r2 - r2 * np.sin(w), A], 1))
    xd = np.maximum(xs + .36, xb + r2 + .1); R.append(np.stack([(xb + r2 + xd) / 2, yb + .02, A], 1)); R.append(np.stack([xd, yb + .06, A], 1)); P = np.stack(R)
    m = nappe(P, BAS, np.array([-.8, .6, 0.])); i0 = np.argmin(abs(A + 123.78)); i1 = np.argmin(abs(A + 120.82)); k = len(A)
    if tirette: j = np.array([r * (k) + i for r in (2, 3) for i in range(i0, i1)]); s = np.isin(m.F.min(1), j); assert s.sum() == len(j); m = m._extrait(~s)
    m = m if cote > 0 else m.miroir(); return K.detend(m), P


def couture_acc(P, r=9, cote=1):
    """ligne de la surpiqure : sur l'arete, au rang r de l'accoudoir ; (points, normales)"""
    X = P[r]; du = np.gradient(X, axis=0); dv = P[r + 1] - P[r - 1]; N = _n(np.cross(du, dv)); N = N * np.sign((N @ [-.7, .7, 0]))[:, None]; g = (X[:, 2] > -140.6) & (X[:, 2] < -118.0); X, N = X[g], N[g]; return (X, N) if cote > 0 else (X[::-1] * [-1, 1, 1], N[::-1] * [-1, 1, 1])


# ------------------------------------------------------------------ pare-soleil replie
def retouche_pare_soleil(o):
    """dans Blender, sur SUP_032_01 et SUP_032_02 (coque_plafond.blend) : le bout exterieur de la plaque teintee entrait de 9 mm dans la garniture du montant. La plaque reste a sa place ; elle est raccourcie de 29 mm au bout exterieur (elle en fait 370), le reste ne bouge pas. Rend le plus grand deplacement (mm)"""
    me = o.data; M = np.array(o.matrix_world); A, b = M[:3, :3], M[:3, 3]; co = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get("co", co); Y = co.reshape(-1, 3) @ A.T + b; X = np.stack([Y[:, 0], Y[:, 2], -Y[:, 1]], 1) / .0254; c = np.sign(X[:, 0].mean()); x = np.abs(X[:, 0]); x0, x1 = 10.6, 15.49
    k = (14.33 - x0) / (x1 - x0); d = np.where(x > x0, (x - x0) * (k - 1), 0.0); Z = X + d[:, None] * np.array([c, -.01, -.145]); Y = np.stack([Z[:, 0], -Z[:, 2], Z[:, 1]], 1) * .0254; me.vertices.foreach_set("co", ((Y - b) @ np.linalg.inv(A).T).astype(np.float32).ravel()); me.update(); return float(np.abs(d).max() * IN)


def retouche_pied_soleil(o):
    """dans Blender, sur SUP_032_01_FIXE et SUP_032_02_FIXE (coque_plafond.blend) : la platine ronde, ses deux vis et l'embase etaient de travers dans le plafond neuf (un croissant gris en sortait) ; elles se posent a plat dessus, a 1,2 mm. Bras, axe et plaque teintee ne bougent pas. Rend le plus grand deplacement (mm)"""
    me = o.data; M = np.array(o.matrix_world); A, b = M[:3, :3], M[:3, 3]; co = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get("co", co); Y = co.reshape(-1, 3) @ A.T + b; X = np.stack([Y[:, 0], Y[:, 2], -Y[:, 1]], 1) / .0254
    p = list(range(len(X)))
    def r(i):
        while p[i] != i: p[i] = p[p[i]]; i = p[i]
        return i
    for e in me.edges: p[r(e.vertices[0])] = r(e.vertices[1])
    g = np.array([r(i) for i in range(len(X))]); C = {k: np.flatnonzero(g == k) for k in set(g.tolist())}; pl = max(C.values(), key=lambda i: X[i][:, 1].min() if len(i) > 80 else -99); c = X[pl].mean(0); u, s, v = np.linalg.svd(X[pl] - c); n = v[2] * (1 if (K.normale(K.vers_carte(c[None])[0])[0] @ v[2]) > 0 else -1); h = (X - c) @ n * IN; ht = float(h[pl].max()); q0 = K.vers_carte(X - (h[:, None] / IN) * n)[0]; base = [i for i in C.values() if h[i].min() < ht + 1.5]; w = np.zeros(len(X))
    for i in base: w[i] = 1 - _s(h[i], ht + 3, ht + 16)
    Z = X + w[:, None] * (K.point(q0, h - ht + 1.2) - X); D = np.linalg.norm(Z - X, axis=1) * IN; Y = np.stack([Z[:, 0], -Z[:, 2], Z[:, 1]], 1) * .0254; me.vertices.foreach_set("co", ((Y - b) @ np.linalg.inv(A).T).astype(np.float32).ravel()); me.update(); return float(D.max())


# ------------------------------------------------------------------ joints
def joint_glace(nom, d0, prof_glace, larg=6.6, h=3.6):
    """cordon noir d'epaisseur constante au bord de la glace : part sous le bout de l'ebrasement (a d0 mm sous la peau), bombe de h, et se pose sur la glace (face interieure a prof_glace mm). Le meme sur tout le tour : TAB_SUPPORT disparait quand la tablette est rangee (TBM960_TABLETTE.xml), donc rien de creuse au droit de ses languettes ; sur la glace de porte h = 2,3 : elles passent par-dessus."""
    v = K.verre(nom); l = v.stations(24, 5.0); q, n = v.a(l), v.normale(l); z = min(d0, prof_glace + 3.0); p = [(1.4, z + .1)] + [(-larg * f, prof_glace + (z - prof_glace) * (1 - f) + h * math.sin(math.pi * min(1, .08 + .92 * f)) ** .75) for f in (0, .2, .5, .82)] + [(-larg, prof_glace - .3)]
    P = np.stack([K.exterieur(q + n * (a / IN), d) for a, d in p]); return nappe(P, NOIR, K.normale(q)[None].repeat(len(p), 0), True)


def cache_glace(prof_glace, larg=6.0):
    """bande noire tournee vers le DEHORS, contre la glace, la ou le joint interieur monte plus haut que son bord (verre6) : sans elle on verrait de l'exterieur le dos de la garniture"""
    vitre_poignee(); v, w = K.verre("vitre_porte"), K.verre("vitre_porte6"); l = v.stations(12, 5.0); q = v.a(l); d = w.proche(q)[1]; k = np.flatnonzero(d > .4); r = np.r_[k[:1] - 1, k, k[-1:] + 1] % len(l) if (np.diff(k) == 1).all() else np.arange(len(l)); q = q[r]; n = v.normale(l[r]); m = np.clip(d[r], 0, None); f = np.clip(m / 3, 0, 1)
    P = np.stack([K.exterieur(q + n * (1.0 / IN), prof_glace + .5), K.exterieur(q - n * ((m + larg * f) / IN)[:, None], prof_glace + .5)]); return nappe(P, NOIR, -K.normale(q)[None].repeat(2, 0), len(r) == len(l))


PJ = 1.6                                                                              # profondeur des joints fins : sous 2 mm, le trait reste noir et fin, sans creuser le croisement avec le jeu de porte
JOINT = [(-1.07, -4.6), (-1.15, -4.0), (-.95, -3.35), (-.3, -3.02), (.8, -2.95), (2.2, -3.1), (4.5, -3.6)]          # bord a 0,85 mm du chant de la porte : elle avance de 0,67 mm au plus a cette profondeur en s'ouvrant


def joint_porte():
    """levre noire du jeu de porte, portee par l'entourage (fixe) : dessus a 3 mm sous la face, dessous a 5 mm ; elle s'arrete a 0,85 mm du chant de la porte, qui ne la touche pas en s'ouvrant ; interrompue au droit de l'echancrure du marchepied"""
    c = K.C("porte_pilote"); e = echancrure(); l = c.stations(9); s = 1.0 if e.proche(_vers_q(-11, -121))[1][0] > 0 else -1.0; d = e.proche(c.a(l))[1] * s; y = c.p(l)[:, 1]; dans = (d > -1.0) & (y < -6); i = np.flatnonzero(dans); l0, l1 = l[i[0]], l[i[-1]]; k = Courbe(c.a(np.linspace(l1, l0 + c.longueur_mm, 6000)), False)
    if np.sign(k.normale(100.)[0] @ c.normale(float(c.proche(k.a(100.))[0][0]))[0]) < 0: raise ValueError("joint : sens")
    s_ = k.stations(30); return tour(k, JOINT, NOIR, None, l=s_, sens="cabine") + _dessous(k, s_)


def _dessous(k, s):
    q, n = k.a(s), k.normale(s); P = np.stack([K.point(q + n * (t / IN), e) for t, e in (JOINT[0], (.5, -4.9), (3.0, -5.0))]); return nappe(P, NOIR, -K.normale(q)[None].repeat(3, 0))


def joint_ceinture_porte():
    """joint de la ceinture sur la porte, d'un chant de porte a l'autre (0,2 mm en retrait du chant)"""
    c = K.C("ceinture_g"); l = np.arange(0, c.longueur_mm, .25); i = l[K.C("porte_pilote").proche(c.a(l))[1] < -2.2]; return K.gorge(c.portion(i[0], i[-1]), 1.5, PJ, 1.6, .1, 25).etiquette(BAS)


def joint_bord(nom, garde, bord, d_mm):
    """joint fin du cote ou garde(a) est vrai, arrete a d_mm au dela de la courbe `bord` : il ne depasse ni sur la glace ni dans le jeu de la porte"""
    c = K.C(nom); l = np.arange(0, c.longueur_mm, .25); q = c.a(l); i = l[garde(q[:, 1]) & (K.C(bord).proche(q)[1] > d_mm)]; return K.gorge(c.portion(i[0], i[-1]), 1.5, PJ, 1.6, .1, 25).etiquette(NOIR)


def joint_fixe(nom, q0, q1):
    """joint fin (1,5 mm) entre deux panneaux fixes, de q0 a q1"""
    c = K.C(nom); a, b = sorted(float(c.proche(q)[0][0]) for q in (q0, q1)); return K.gorge(c.portion(a, b), 1.5, PJ, 1.6, .1, 25).etiquette(NOIR)


# ------------------------------------------------------------------ entourage
def haut(cote):
    """du pare-brise au joint arriere, de la ceinture a la limite de plafond ; a droite, percee de la glace laterale"""
    x = "_g" if cote > 0 else "_d"; ext, tr = K.decoupe("poste_haut" + x, 1.5, [5.0] * 6 + [COINS, COINS, 5.0] if cote > 0 else 5.0); import pieces6_fente as PF; tr = tr if cote > 0 else [PF.contour_droite()]; m = panneau_(ext, tr, 2.5 if cote > 0 else 1.5, pas_mm=30, pas_trous=[24] * len(tr)).etiquette(HAUT)
    return m if cote > 0 else m + _prise().ebrasement(-1)


def bas_g():
    """entourage bas de la porte, jusqu'au plancher ; echancre sous le marchepied"""
    e = echancrure(); P = K.C("porte_pilote").decale((K.JEU_PORTE - 1.5) / 2); ext = K.contour([("montant_arriere_g", (55, -151.6)), ("ceinture_g", (42, -149)), (P, _vers_q(-3, -139.8)), (e, _vers_q(-11.95, -121)), (P, _vers_q(0, -116.3)), ("ceinture_g", (37.5, -112.5)), ("avant_g", (40, -111.8)), entaille(1), ("avant_g", (60, -111.8)), "bas_paroi_g"], (64, -125), 1.5, [5.0, COINS, 5.0, 5.0, COINS] + [5.0] * 5)
    return panneau_(ext, pas_mm=30).etiquette(BAS) + paroi_entaille(1) + joue_echancrure()


EXTINCTEUR = [(2.05, -131.1), (2.05, -124.9), (-12.4, -124.9), (-12.4, -131.1)]                                                  # niche (y, a) autour de DIV_004
COFFRET = [(1.32, -123.36), (1.32, -115.34), (-2.10, -115.34), (-10.52, -116.34), (-10.52, -123.36)]          # contour du coffret des disjoncteurs donne par la zone plafond ; 0,5 mm de jeu


def bas_d():
    """paroi droite sous la ceinture : meme creux et meme bossage qu'a gauche, sans porte ; niche de l'extincteur, ouverture du coffret des disjoncteurs"""
    B = relief_bas(-1); ext = K.contour([("montant_arriere_d", (-55, -151.6)), ("ceinture_d", (-42, -130)), ("avant_d", (-40, -111.8)), entaille(-1), ("avant_d", (-60, -111.8)), "bas_paroi_d"], (-52, -132), 1.5, 5.0); g = trou_buse(-1); ex, co = arrondi(EXTINCTEUR, -1, 22), arrondi(COFFRET, -1, 2.5).decale(.5)
    m = panneau_(ext, [g[0], ex, co], 1.5, pas_mm=30, pas_trous=[8, 18, 18], maille_mm=(11., 34.), relief=B, cache=sous_accoudoir(-1), grille=grille_bas(-1), tol_mm=.6, tol_deg=13.0).etiquette(BAS)
    return m + paroi_entaille(-1) + fond_buse(g, B) + poche(ex, 76.0, 3.0, BAS, MOULE, B, depouille=2, r_fond=8, pas_mm=18, n=(3, 2)) + tour(co, [(0, 0), (0, -46)], BAS, B, pas_mm=18)


CONTACT_CASQUETTE = [(-119.5, 19.5), (-118.2, 18.92), (-117.3, 18.71), (-116.6, 18.50), (-115.7, 18.22), (-115.2, 18.02), (-114.7, 17.82), (-114.1, 17.60), (-113.60, 17.33), (-113.20, 18.1), (-113.15, 30)]          # (a, y) ou le cuir de COQ_CASQUETTE (27/12, 1 h 50) touche le retour de garniture prolonge ; mesure par retours_copie6/parois/jeu3.py, symetrique a .1 po

MARGE_CASQUETTE = .026                                                               # po, en y, avant ce contact : 1,1 mm de jeu au moins, mesure


def rogne(m, f):
    """partie de la maille m ou f >= 0 (une valeur par sommet) ; les faces a cheval sont coupees net, normales et UV interpolees : pas de bord en escalier"""
    V, N, U, F, T, memo = list(m.V), list(m.N), list(m.UV), [], [], {}; f = np.where(np.abs(f) < 1e-6, 0, f)
    def coupe(i, j):
        k = (min(i, j), max(i, j))
        if k not in memo: i, j = k; t = f[i] / (f[i] - f[j]); memo[k] = len(V); V.append(m.V[i] + t * (m.V[j] - m.V[i])); N.append(_n(m.N[i] + t * (m.N[j] - m.N[i]))); U.append(m.UV[i] + t * (m.UV[j] - m.UV[i]))
        return memo[k]
    for q, tag in zip(m.F, m.T):
        q = [int(i) for i in q if i >= 0]; r = []
        for i, j in zip(q, q[1:] + q[:1]):
            if f[i] >= 0: r.append(i)
            if f[i] * f[j] < 0: r.append(coupe(i, j))
        if len(r) < 3 or max(f[i] for i in q) <= 0: continue
        for p in ([r + [-1]] if len(r) == 3 else [r] if len(r) == 4 else [r[:4], [r[0]] + r[3:] + [-1] * (5 - len(r) + 1)]): F.append(p); T.append(tag)
    return K.Maille(np.array(V), np.array(N), np.array(F, int).reshape(-1, 4), np.array(U), T)._extrait(np.ones(len(F), bool)) if F else m._extrait(np.zeros(len(m.F), bool))


def levre_retour(nom, h=3.4):
    """petit rebord au depart du retour, tourne vers le panneau voisin : sans lui, un rayon rasant passait par le jeu de 0,75 mm, derriere le retour (vu de dos, donc transparent), et le ciel dessinait un filet clair au bord du montant central. Noir comme les autres flancs de joints, sinon le soleil y ferait le meme filet"""
    c = K.C(nom); l = c.stations(20); q, n = c.a(l), c.normale(l); return nappe(np.stack([c.p(l), K.point(q, -h)]), NOIR, _n(K.point(q + n * .05) - c.p(l))[None].repeat(2, 0), True)


def pare_brise(cote):
    """retour de la garniture vers la glace du pare-brise et son joint noir ; sous la casquette il s'arrete a 1,1 mm d'elle (27/12 : il finissait avant, a -115,4, et la tole noire se voyait en se penchant au-dessus de la planche)"""
    x = "pare_brise_g" if cote > 0 else "pare_brise_d"; m = K.ebrasement(x, 14.5, bord_mm=8.0, rangs=7, pas_mm=20).etiquette(HAUT) + joint_glace(x, 14.5, 12.0) + K.gorge(x, 1.0, 2.6, 2.0, .1, 30).etiquette(HAUT) + levre_retour(x); q = K.vers_carte(m.V)[0] * [cote, 1]; k = K.C("casquette_g"); a = np.interp(q[:, 0], k.q[:, 0][:np.argmax(k.q[:, 0] > 30)], k.q[:, 1][:np.argmax(k.q[:, 0] > 30)]); v = (q[:, 1] < a + 1.2) | (q[:, 0] > 30) | (q[:, 0] < 13.5) & (q[:, 1] < -102.5); g = v[np.where(m.F >= 0, m.F, m.F[:, :1])].any(1)
    z = (np.abs(m.V[:, 0]) > 20.0) & (m.V[:, 2] > -116.6) & (m.V[:, 2] < -111.5); z = z[np.where(m.F >= 0, m.F, m.F[:, :1])].all(1); b = m._extrait(z); a = b.V[:, 2]          # le bout, jusqu'a la casquette
    return m._extrait(g & ~z) + rogne(b, b.V[:, 1] - np.interp(a, *np.array(CONTACT_CASQUETTE).T) - np.interp(a, [-116.6, -116.0, -115.2], [-.6, -.02, MARGE_CASQUETTE]))          # la marge vient en 20 mm : pas de cran la ou le retour cesse de passer dessous


def plafond_poste():
    """plafond du poste, de limite a limite, en un panneau perce du coffret et des accessoires : hors de pieces() sauf PP6=plafond (a donner si personne d'autre ne le livre)"""
    return K.panneau(*K.decoupe("plafond_poste"), bord_mm=1.5, retombee_mm=RET, garde_mm=.8, bord_trous_mm=0, retombee_trous_mm=0, pas_mm=14, maille_mm=(30, 45)).etiquette(HAUT)


# ------------------------------------------------------------------ voisins a retoucher (appele au montage)
def retire_vitrage(L):
    """pieces du module vitrage sans celles que cette part remplace ; VITRE_PB_CADRE_INT ne garde que ce que PP6_PARE_BRISE ne couvre pas (sous la casquette et contre le montant central)"""
    R = []
    for d in L:
        if d["nom"] in REMPLACE_VITRAGE: continue
        if d["nom"] == "VITRE_PB_CADRE_INT":
            p = d["p"]; V = np.asarray(p.v, float); c = np.array([V[list(f)].mean(0) for f in p.f]); g = np.flatnonzero(~couvert_pb(c)); n = len(p.f)
            for k, x in list(vars(p).items()):
                if isinstance(x, list) and len(x) == n and k != "v": setattr(p, k, [x[i] for i in g])
        R.append(d)
    return R


MARCHEPIED = dict(acier_usine="acier_sombre", inox_poli="acier_usine", acier_nu="acier_sombre")          # finitions de l'echelle : metal satine plus sombre


# ------------------------------------------------------------------ capot rembourre devant le marchepied replie (photo 10 du 26/12, 22 h)
CAPOT = dict(face=[(.62, 20.52), (-2.0, 19.60), (-5.0, 18.56), (-7.2, 17.80), (-8.6, 17.44), (-10.0, 17.32), (-12.5, 17.28), (-15.32, 17.26)],          # face vers le siege : (y, x). A 5 mm au moins de tout ce que l'animation PORTE_PILOTE balaie (marchepied, cordons)
             ar=-124.54, av=-117.72, haut=.80, toit=22.0, bords=(-126.05, -116.30), sol=-15.32, couture=-8.60, rond=.42)          # couture : hauteur du joint piqué, d'un bord a l'autre (photo 10) ; rond : arrondi du dessus


def _coins(P, R, n):
    """ligne brisee P (k, 2) aux coins arrondis : rayon R[i], n[i] pas ; rend (points, normales a gauche du sens de marche)"""
    P = np.asarray(P, float); o, d = [P[0]], [_n(P[1] - P[0])]
    for i in range(1, len(P) - 1):
        a, b = _n(P[i] - P[i - 1]), _n(P[i + 1] - P[i]); t = math.acos(float(np.clip(a @ b, -1, 1))); g = R[i] * math.tan(t / 2); s = np.sign(a[0] * b[1] - a[1] * b[0]); c = P[i] - a * g + np.array([-a[1], a[0]]) * s * R[i]
        for w in np.linspace(0, t, n[i] + 1): e = np.array([a[0] * math.cos(w) - s * a[1] * math.sin(w), s * a[0] * math.sin(w) + a[1] * math.cos(w)]); o.append(c + np.array([e[1], -e[0]]) * s * R[i]); d.append(e)
    o.append(P[-1]); d.append(_n(P[-1] - P[-2])); d = np.array(d); return np.array(o), np.stack([-d[:, 1], d[:, 0]], 1)


def _coupe_capot(y, dedans=False):
    """coupe horizontale (x, a), de l'arriere vers l'avant : rebord pose sur la garniture, joue, face, joue, rebord. dedans : l'envers, 2,3 mm derriere"""
    C = CAPOT; x0 = float(_pch(np.array([y]), sorted(C["face"]))[0]); S = lambda a: float(K.point(K.flanc(np.array([max(y, C["sol"])]), np.array([a]), 1)[0])[0, 0]) - .13; xa, xb = S(C["bords"][0]), S(C["bords"][1]); xa1, xb1 = S(C["ar"]), S(C["av"]); r = min(.95, (xa1 - x0) * .3)
    P, N = _coins([(xa, C["bords"][0]), (xa1, C["ar"]), (x0, C["ar"]), (x0, C["av"]), (xb1, C["av"]), (xb, C["bords"][1])], [0, .32, r, min(.62, (xb1 - x0) * .3), .32, 0], [0, 4, 6, 7, 4, 0])
    i = int(np.argmin(np.hypot(P[:, 0] - x0, P[:, 1] - (C["ar"] + r)) )); j = len(P) - 1 - 5 - 8; a0, a1 = P[i, 1], P[j, 1]; t = np.linspace(a0, a1, 9)[1:-1]; g = lambda t: .13 * np.clip(1 - ((t - (a0 + a1) / 2) / ((a1 - a0) / 2)) ** 2, 0, 1)
    if dedans: P = np.r_[P[:i + 1], P[j:]]; N = np.r_[N[:i + 1], N[j:]]; v = np.sign((N[len(N) // 2]) @ [1.0, 0]) or 1; return P + N * v * (.09 if dedans is True else dedans)
    return np.r_[P[:i + 1], np.stack([x0 - g(t), t], 1), P[j:]]


def capot_marchepied():
    """capot de cuir rembourre, fixe au seuil : il habille le marchepied replie vu du siege, porte fermee ou ouverte. Ouvert vers le dehors : l'echelle bascule par la sans le toucher. Bas pose au plancher, rebords couches a 3 mm de la garniture, dessus sous l'accoudoir."""
    C = CAPOT; R_ = C["rond"]; h = C["haut"]; c = C["couture"]; pc = np.array([-.32, -.17, -.08, 0, .08, .17, .32]); ys = np.r_[C["sol"], -12.6, -10.4, -9.4, c + pc, -7.2, -6.0, -4.0, -2.0, h - R_]; cr = lambda y: float(np.interp(abs(y - c), [0, .08, .17], [.06, .04, 0])); G = [np.c_[p[:, 0] + cr(y) * np.clip((20.6 - p[:, 0]) / .6, 0, 1), np.full(len(p), y), p[:, 1]] for y in ys for p in [_coupe_capot(y)]]; b = bc = _coupe_capot(h - R_); t = np.gradient(b, axis=0); n = np.stack([t[:, 1], -t[:, 0]], 1); n = _n(n); n *= np.sign((n @ [-1.0, 0]).sum()); pl = np.clip((21.75 - b[:, 0]) / .5, 0, 1)
    for w in np.linspace(0, np.pi / 2, 6)[1:]: q = b + (bc - b) * math.cos(w) - n * (R_ * (1 - math.cos(w)) * pl)[:, None]; G.append(np.c_[q[:, 0], np.full(len(q), h - R_ + R_ * math.sin(w)), q[:, 1]])
    d = G[-1].copy(); d[:, 0] = C["toit"]; d[:, 2] = np.clip(d[:, 2], C["ar"], C["av"]); G.append(d); G = np.array(G); v = np.broadcast_to(np.array([-1.0, .25, 0]), G.shape).copy(); m = nappe(G, BAS, v)
    yi = np.r_[ys, h - R_ * .45, h - .12]; I = [np.c_[np.minimum(p[:, 0], C["toit"]) if z else p[:, 0], np.full(len(p), y), p[:, 1]] for y in yi for z in [max(0, (y - h + R_) / R_)] for p in [_coupe_capot(min(y, h - R_), .09 + R_ * 1.15 * (1 - math.sqrt(1 - z * z)))]]          # memes hauteurs que le cuir : sinon la doublure passait devant lui sur la paroi courbe
    e = I[-1].copy(); e[:, 0] = C["toit"]; e[:, 2] = np.clip(e[:, 2], C["ar"], C["av"]); I.append(e); I = np.array(I); m = m + nappe(I, "noir_mat", np.broadcast_to(np.array([1.0, -.25, 0]), I.shape))
    for k, s in ((0, -1.0), (-1, 1.0)):                                               # tranche des deux rebords
        e = G[:len(ys) + 5, k]; m = m + nappe(np.stack([e, e + [.08, 0, 0]]), BAS, np.array([0, 0, s]))
    e = G[-1][3:-3]; m = m + nappe(np.stack([e, e + [0, -.10, 0]]), BAS, np.array([1.0, 0, 0])); X = m.V[m.F]; g = np.linalg.norm(np.cross(X[:, 2] - X[:, 0], X[:, 3] - X[:, 1]), axis=1) > 1e-5; return m._extrait(g)


def habille_marchepied(L):
    """pieces MP_* du module escalier avec un metal satine plus sombre. L'echelle reste visible porte fermee, comme sur le vrai avion (refs/15 : montants de metal nus sous l'accoudoir, devant une niche noire ; refs/04 : les memes, sous la bouche d'air)"""
    for d in L:
        if d["nom"].startswith("MP_"): d["p"].m = [MARCHEPIED.get(x, x) for x in d["p"].m]
    return L


def ecrit_grain(jeux_fus, *details):
    """porte le grain GARNITURE a GRAIN (force .45, carreau 44 mm) dans les fichiers donnes : jeux_fus.py, puis un ou plusieurs details.json. Rend [(fichier, avant, apres)]. A lancer par le coordinateur : $PY pieces6_porte.py grain <jeux_fus.py> <details.json> [...]"""
    import re, json
    g = GRAIN["GARNITURE"]; R = []; t = open(jeux_fus, encoding="utf-8", newline="").read(); m = re.findall(r'(GARNITURE=\("TBM960_DETAIL_GARNITURE_NORM.png", )([\d.]+)', t); assert len(m) == 1, "table GARNITURE introuvable"; open(jeux_fus, "w", encoding="utf-8", newline="").write(t.replace("".join(m[0]), m[0][0] + "%g" % g["force"])); R.append((jeux_fus, float(m[0][1]), g["force"]))
    for f in details: d = json.load(open(f, encoding="utf-8")); a = d["GARNITURE"]["cote_mm"]; d["GARNITURE"]["cote_mm"] = g["cote_mm"]; json.dump(d, open(f, "w", encoding="utf-8"), indent=1); R.append((f, a, g["cote_mm"]))
    return R


def couvert_pb(X):
    """points (pouces H) du tour de pare-brise couverts par PP6_PARE_BRISE_G/_D"""
    q = K.vers_carte(X)[0]; s = np.abs(q[:, 0]); k = K.C("casquette_g"); j = np.argmax(k.q[:, 0] > 30); return (q[:, 1] < np.interp(s, k.q[:j, 0], k.q[:j, 1]) + .7) & (s > 13.8) | (s > 30.3)


PRISE_D = (.62, -135.2)                                                                # (y, a) du milieu de la prise du copilote sur la paroi neuve, sous l'accoudoir


def retouche_prise_droite(o):
    """dans Blender : DIV_002 (prises de casque du copilote, COCKPIT_COQUE) avait ete posee contre l'ANCIENNE paroi, face en bas ; la paroi neuve passe devant et il n'en depassait que deux bouts noirs sous l'accoudoir. Elle est reposee a plat sur la face de la paroi neuve, tournee vers la cabine. Rend l'ecart (mm) entre le dos de la platine et la paroi. Sans effet si elle est deja posee."""
    from mathutils import Matrix, Vector
    if o.get("posee6"): return 0.0
    me, W = o.data, np.array(o.matrix_world); V = np.array([W[:3, :3] @ np.array(v.co) + W[:3, 3] for v in me.vertices]); H = np.stack([V[:, 0], V[:, 2], -V[:, 1]], 1) / .0254; f = max(me.polygons, key=lambda p: p.area); n0 = W[:3, :3] @ np.array(f.normal); n0 = _n(np.array([n0[0], n0[2], -n0[1]])); n0 = _n(n0 * [1, 1, 0])
    q = K.flanc(np.array([PRISE_D[0]]), np.array([PRISE_D[1]]), -1)[0]; B = relief_bas(-1); C, N = K._pose(q, 0.0, B); C, N = C[0], _n(N[0] * [1, 1, 0]); c, s = n0[:2] @ N[:2], n0[0] * N[1] - n0[1] * N[0]; R = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.0]]); m = (H.min(0) + H.max(0)) / 2; X = (H - m) @ R.T; h = X @ N; X = X + C - N * (h.min() + .2 / IN)          # dos 0,2 mm dans la paroi, comme a l'origine
    r2b = np.array([[1, 0, 0], [0, 0, -1.0], [0, 1.0, 0]]) * .0254; M = np.eye(4); A = r2b / .0254 @ R @ np.linalg.inv(r2b / .0254); M[:3, :3] = A; M[:3, 3] = r2b @ X[0] - A @ V[0]; Mi = np.linalg.inv(W) @ M @ W; me.transform(Matrix(Mi.tolist())); me.update(); o["posee6"] = 1
    V = np.array([W[:3, :3] @ np.array(v.co) + W[:3, 3] for v in me.vertices]); H2 = np.stack([V[:, 0], V[:, 2], -V[:, 1]], 1) / .0254; assert np.abs(H2 - X).max() < 1e-3, "prise : pose"; return float(((H2 - C) @ N).min() * IN)


def forme_casquette(P):
    """place (pouces H) des points de COQ_CASQUETTE pres de la porte : elle plonge sous la garniture du montant 9 mm avant le tour de porte, au lieu de passer devant la porte et son joint ; sa languette du bas (y < 14) plonge aussi"""
    P = np.asarray(P, float); R = P.copy(); g = np.flatnonzero((P[:, 0] > 15) & (P[:, 1] > 9) & (P[:, 1] < 21) & (P[:, 2] < -111) & (P[:, 2] > -123))
    if not len(g): return R
    q, e = K.vers_carte(P[g]); d = K.C("porte_pilote").proche(q)[1]; h = -2.5 + 82.0 * _s(d, 9.0, 56.0); f = np.where(np.abs(e) < 70, _smin(e, h, 6.0), e); f = np.where(d > 55, e, f); f = np.where(np.abs(e) < 70, _smin(f, -2.5 + 82.0 * _s(P[g][:, 1], 13.2, 17.6), 6.0), f); R[g] = P[g] + K.normale(q) * ((f - e) / IN)[:, None]; return R


def retouche_casquette(o):
    """dans Blender : refait la maille de COQ_CASQUETTE (objet de coque_plafond.blend) suivant forme_casquette ; cartes, finitions, matieres et normales gardees. Ce qui passe a moins de 4 mm du tour de porte, toujours cache, est retire. Rend (triangles avant, apres, retires)"""
    import bpy
    me = o.data; me.calc_loop_triangles(); nt = len(me.loop_triangles); lo, pg = np.zeros(nt * 3, int), np.zeros(nt, int); me.loop_triangles.foreach_get("loops", lo); me.loop_triangles.foreach_get("polygon_index", pg); vi = np.zeros(len(me.loops), int); me.loops.foreach_get("vertex_index", vi); co = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3); no = np.zeros(len(me.loops) * 3); me.corner_normals.foreach_get("vector", no); no = no.reshape(-1, 3)
    M = np.array(o.matrix_world); A, b = M[:3, :3], M[:3, 3]; H = lambda X: (lambda Y: np.stack([Y[:, 0], Y[:, 2], -Y[:, 1]], 1) / .0254)(X @ A.T + b); I = lambda Y: (np.stack([Y[:, 0], -Y[:, 2], Y[:, 1]], 1) * .0254 - b) @ np.linalg.inv(A).T; hn = lambda X: _n(np.stack([X[:, 0], X[:, 2], -X[:, 1]], 1) @ np.eye(3)) if np.allclose(A, np.eye(3)) else _n((lambda Y: np.stack([Y[:, 0], Y[:, 2], -Y[:, 1]], 1))(X @ np.linalg.inv(A)))
    V, F, N = H(co), vi[lo].reshape(-1, 3), hn(no)[lo].reshape(-1, 3, 3); us = [np.zeros(len(me.loops) * 2) for _ in me.uv_layers]; [l.data.foreach_get("uv", u) for l, u in zip(me.uv_layers, us)]; UV = np.stack([u.reshape(-1, 2)[lo].reshape(-1, 3, 2) for u in us], 2); T = pg
    z = lambda X: np.linalg.norm(forme_casquette(X) - X, axis=1) > .02
    for _ in range(4):                                                                # aretes de plus de 10 mm coupees dans la zone deplacee, des deux cotes de l'arete
        E = np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1); U, iv = np.unique(E, axis=0, return_inverse=True); iv = iv.reshape(3, -1).T; m = (V[U[:, 0]] + V[U[:, 1]]) / 2; k = (np.linalg.norm(V[U[:, 0]] - V[U[:, 1]], axis=1) * IN > 10.0) & (z(m) | z(V[U[:, 0]]) | z(V[U[:, 1]]))
        if not k.any(): break
        w = np.where(k, len(V) + np.cumsum(k) - 1, -1); V = np.r_[V, m[k]]; mi = w[iv]; C = np.concatenate([F, mi], 1); D = np.concatenate([np.concatenate([N, UV.reshape(len(F), 3, -1)], 2), 0 * np.concatenate([N, UV.reshape(len(F), 3, -1)], 2)], 1); D[:, 3], D[:, 4], D[:, 5] = (D[:, 0] + D[:, 1]) / 2, (D[:, 1] + D[:, 2]) / 2, (D[:, 2] + D[:, 0]) / 2; G, GD, GT = [], [], []
        c = (mi >= 0) @ [1, 2, 4]
        for x, L in {0: [(0, 1, 2)], 1: [(0, 3, 2), (3, 1, 2)], 2: [(0, 1, 4), (0, 4, 2)], 4: [(0, 1, 5), (5, 1, 2)], 3: [(3, 1, 4), (0, 3, 4), (0, 4, 2)], 6: [(4, 2, 5), (0, 1, 4), (0, 4, 5)], 5: [(0, 3, 5), (3, 1, 2), (3, 2, 5)], 7: [(0, 3, 5), (3, 1, 4), (5, 4, 2), (3, 4, 5)]}.items():
            s = np.flatnonzero(c == x)
            for a in L: G.append(C[s][:, a]); GD.append(D[s][:, a]); GT.append(T[s])
        F, D, T = np.concatenate(G), np.concatenate(GD), np.concatenate(GT); N, UV = D[:, :, :3], D[:, :, 3:].reshape(len(F), 3, len(us), 2)
    W = forme_casquette(V); b_ = np.linalg.norm(W - V, axis=1) > 1e-6; i = np.flatnonzero((W[:, 0] > 15) & (W[:, 1] > 9) & (W[:, 1] < 21) & (W[:, 2] < -111) & (W[:, 2] > -123)); q, e = K.vers_carte(W[i]); d = np.full(len(V), 99.0); d[i] = np.where(np.abs(e) < 60, K.C("porte_pilote").proche(q)[1], 99.0)
    X = np.cross(W[F[:, 1]] - W[F[:, 0]], W[F[:, 2]] - W[F[:, 0]]); A2 = np.linalg.norm(X, axis=1); g = ~(d[F] < 4.0).any(1) & (A2 > 1e-7); n1 = len(F); F, N, UV, T, X, A2 = F[g], N[g], UV[g], T[g], X[g], A2[g]; X /= A2[:, None]; pr = {}
    for t, f in enumerate(F.tolist()):
        for v in f:
            if b_[v]: pr.setdefault(v, []).append(t)
    for t, f in enumerate(F.tolist()):                                                # normales refaites la ou la forme change : moyenne des faces voisines a moins de 40 degres
        for k, v in enumerate(f):
            if b_[v]: L = np.array(pr[v]); L = L[X[L] @ X[t] > .766]; N[t, k] = _n((X[L] * A2[L, None]).sum(0))
    ne = bpy.data.meshes.new(me.name); ut, fi = np.unique(F, return_inverse=True); ne.from_pydata(I(W[ut]).tolist(), [], fi.reshape(-1, 3).tolist())
    for k, l in enumerate(me.uv_layers): ne.uv_layers.new(name=l.name).data.foreach_set("uv", UV[:, :, k].astype(np.float32).ravel())
    for m in me.materials: ne.materials.append(m)
    for nom in ("material_index", "use_smooth"): x = np.zeros(len(me.polygons), int if nom == "material_index" else bool); me.polygons.foreach_get(nom, x); ne.polygons.foreach_set(nom, x[T])
    for a in me.attributes:
        if a.domain == "FACE" and a.data_type == "INT" and a.name not in ("material_index",) and not a.name.startswith("."): x = np.zeros(len(me.polygons), np.int32); a.data.foreach_get("value", x); ne.attributes.new(a.name, "INT", "FACE").data.foreach_set("value", x[T])
    for k in me.keys(): ne[k] = me[k]
    ne.update(); B = np.stack([N[..., 0], -N[..., 2], N[..., 1]], -1).reshape(-1, 3) @ A; ne.normals_split_custom_set(_n(B).tolist()); o.data = ne; return nt, len(F), n1 - len(F)


# ------------------------------------------------------------------ plaque des limitations
K_PL = .897                                                                          # la bande large fait 233 mm au pli : plaque de 211 mm
U_CONS = 47.0                                                                         # milieu des deux plaquettes de consignes, meme mesure (la bande y va de 27 a 65)
U_PLI = 20.0                                                                          # cote du pli F1 sur la plaque : les deux images du placard s'y touchent (l'echelle se resserre entre F2 et F1 pour tomber juste dessus)


def plaque():
    """bande sombre de l'appui (audit du 28/12, point 2 ; photos p14 et N964BL, releve dans retours_copie8/porte/releve.py) : feuille de 0,6 mm qui part du joint de la glace et court sur toute la longueur de l'appui.
    Moitie arriere : sur l'appui seulement, bout arriere en biseau. A l ~ 1500, un biseau court l'elargit, par-dessus le pli F1, jusqu'au bas du pan raide ; bout avant en pointe sous le coin de la glace. u (mm) : distance a l'arete, vers la glace ; u < 0 sur la face."""
    vitre_poignee(); c = K.C("vitre_porte"); import pieces6_prise as PR; e = PR.nappe_porte(44, 6, 9.0)[0]
    l = np.concatenate([np.linspace(1288, 1308, 8), np.linspace(1316, 1486, 13), [1491, 1493, 1494.5, 1496, 1498, 1500, 1502, 1504, 1506, 1507.5, 1509, 1512], np.linspace(1520, 1704, 16), [1709, 1713, 1716, 1718, 1720, 1721.5, 1723, 1724, 1725, 1726]]); base = c.a(l)
    n = len(e.V) // 45 - 1; G, NG = e.V.reshape(45, n + 1, 3)[:, :n], e.N.reshape(45, n + 1, 3)[:, :n]; Pc = K.point(base); i = np.array([np.argmin(((G[0] - p) ** 2).sum(1)) for p in Pc]); D = []
    for k, p in enumerate(Pc):                                                        # colonne de l'ebrasement au droit de chaque station, interpolee entre deux colonnes voisines
        j = i[k]; j2 = j + 1 if ((G[0, (j + 1) % n] - p) ** 2).sum() < ((G[0, j - 1] - p) ** 2).sum() else j - 1; j2 %= n; a, b = G[0, j], G[0, j2]; f = np.clip((p - a) @ (b - a) / max((b - a) @ (b - a), 1e-9), 0, 1); g, h = G[:, j] * (1 - f) + G[:, j2] * f, _n(NG[:, j] * (1 - f) + NG[:, j2] * f)
        D.append((g, h, np.r_[0, np.cumsum(np.linalg.norm(np.diff(g, axis=0), axis=1))] * IN))
    s1 = np.array([d[2][22] for d in D]); W = np.array([d[2][-1] for d in D]) - s1 + U_PLI; hi = W - .6          # s1 : cote vraie du sommet de F1 (rang 5,5 de la coupe)
    lo = np.interp(l, [1300, 1400, 1493, 1494.5, 1496, 1506, 1507.5, 1509, 1597, 1690, 1726], [23.0, 23.0, 23, 22.6, 21, 6.2, 4.4, 3.8, 3.6, 4.0, 5.5])          # moitie arriere : 55 % de la hauteur de l'avant [N1253C image 03 ; N964BL, controle/iso_bande.jpg]
    ar = np.interp(l, [1288, 1305, 1308], [1, .06, 0]); lo = lo + (hi - 2.5 - lo) * ar                                                  # bout arriere : biseau, le haut depasse
    av = np.interp(l, [1714, 1718, 1722, 1724, 1726], [0, .04, .22, .42, .72]); hi = hi + (lo + 2.0 - hi) * av                                        # bout avant : le haut quitte le joint et rejoint la pointe
    tt = np.r_[3.6, 4.6, 6.5, 9, 12, 14.5, 16, 17.3, 18.6, U_PLI, 21.4, 22.7, 24, 25.5, 29, 33, 37, 41, 45, 49, 53, 57, 60, 62, 64, 66, 68, 70, 72, 74, 76, 79, 82]; R, Nn = [], []
    for t in tt:
        u = np.clip(t, lo, hi); u = np.where(u < U_PLI, u * s1 / U_PLI, s1 + u - U_PLI); P, N = np.zeros((len(l), 3)), np.zeros((len(l), 3))
        for j in range(len(l)):
            if u[j] <= 0: q = base[j:j + 1] + c.normale(l[j:j + 1]) * (-u[j] / IN); P[j], N[j] = K.point(q)[0], K.normale(q)[0]
            else: g, h, s = D[j]; P[j] = [np.interp(u[j], s, g[:, w]) for w in range(3)]; N[j] = _n([np.interp(u[j], s, h[:, w]) for w in range(3)])
        R.append(P); Nn.append(N)
    R, Nn = np.array(R), np.array(Nn); T = R + Nn * (.6 / IN); m = nappe(T, "garniture_noire", Nn); X = m.V[m.F]; m = m._extrait(np.linalg.norm(np.cross(X[:, 2] - X[:, 0], X[:, 3] - X[:, 1]), axis=1) > 1e-8)
    t = lambda A: np.concatenate([A[0], A[1:-1, -1], A[-1, ::-1], A[-2:0:-1, 0]]); a, b, h = t(R), t(T), t(Nn); g = np.linalg.norm(b - np.roll(b, 1, 0), axis=1) > 1e-4; a, b, h = a[g], b[g], h[g]; w = np.cross(_n(np.roll(b, -1, 0) - np.roll(b, 1, 0)), h); w *= np.sign((w * (b - T.mean((0, 1)))).sum()); m = m + nappe(np.stack([a, b]), "garniture_noire", np.stack([w, w]), True)
    k = (l > 1307) & (l < 1493); _M["plaque_ar"] = (T[:, k], Nn[:, k], tt)          # moitie etroite : deux plaquettes de consignes
    k = (l > 1508) & (l < 1725); Tw, Nw = T[:, k], Nn[:, k]; _M["plaque"] = (Tw, Nw, tt); D_ = []                                       # les images vivent dans la moitie large
    for nom, h, um in (("pp_limites_h", 1.09 * K_PL, U_PLI + (.545 * K_PL - .005) * IN), ("pp_limites_b", .55 * K_PL, U_PLI - (.275 * K_PL + .005) * IN)):
        s = Tw.shape[1] // 2; f = lambda A, u, s: np.array([np.interp(u, tt, A[:, s, w]) for w in range(3)]); o = f(Tw, um, s); nn = _n(f(Nw, um, s)); X = _n(f(Tw, um, -2) - f(Tw, um, 1)); X = X if X[2] > 0 else -X; X = _n(X - (X @ nn) * nn); u = (Tw.reshape(-1, 3) - o) @ X; o = o + X * (u.min() + u.max()) / 2
        D_.append(dict(nom=nom, sur="PP_PLACARD", o=tuple(o + .4 * nn), n=tuple(nn), x=tuple(X), l=9.26 * K_PL, h=h, forme="rect", libelle="Placard des limites d'emploi : vitesses, masses, centrage, facteurs de charge", ref="[O] manuel, section 2.9, plaquette n° 1"))
    Tw, Nw, _ = _M["plaque_ar"]; s = Tw.shape[1] // 2; f = lambda A, u, s: np.array([np.interp(u, tt, A[:, s, w]) for w in range(3)]); o = f(Tw, U_CONS, s); nn = _n(f(Nw, U_CONS, s)); X = _n(f(Tw, U_CONS, -2) - f(Tw, U_CONS, 1)); X = X if X[2] > 0 else -X; X = _n(X - (X @ nn) * nn); u = (Tw.reshape(-1, 3) - o) @ X; o = o + X * (u.min() + u.max()) / 2
    D_.append(dict(nom="pp_consignes", sur="PP_PLACARD", o=tuple(o + .4 * nn), n=tuple(nn), x=tuple(X), l=7.32, h=1.02, forme="rect", libelle="Consignes au pilote, deux plaquettes a bouts ronds", ref="[O] N1253C, video, images 03 et 21 ; N964BL"))
    return m, D_


def deroule(r, d):
    """dans Blender, apres atlas.pose_decor : l'image de la plaque suit la feuille pliee (meme maillage, 0,25 mm au-dessus) au lieu d'etre projetee a plat ; sinon le bas de l'image s'enfoncait dans le pli et ses lignes etaient hachees. Les deux images se touchent au pli : le filet file d'un seul trait."""
    import bpy
    ar = d["nom"] == "pp_consignes"; T, N, tt = _M["plaque_ar" if ar else "plaque"]; o, n, X = (np.array(d[k], float) for k in ("o", "n", "x")); L, h = d["l"], d["h"]; bas = d["nom"] == "pp_limites_b"; t0 = U_CONS - h / 2 * IN if ar else U_PLI + (-.005 - h if bas else -.005) * IN; t1 = t0 + h * IN; eps = .006 * IN; rg = np.unique(np.r_[t0 + eps / 2, tt[(tt > t0 + 1) & (tt < t1 - 1)], t1 - eps / 2])
    s = (T @ X); mi = np.arange(T.shape[1]); C = np.stack([np.stack([np.stack([np.interp(t, tt, A[:, j, w]) for w in range(3)], 1) for j in mi], 1) for A in (T, N) for t in [rg]]); P, Nq = C; long_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P[len(rg) // 2], axis=0), axis=1))]; c = long_[-1] / 2; g = np.r_[c - L / 2 + .003, long_[(long_ > c - L / 2 + .04) & (long_ < c + L / 2 - .04)], c + L / 2 - .003]; sens = 1.0 if (P[0, -1] - P[0, 0]) @ X > 0 else -1.0
    f = lambda A: np.stack([np.stack([np.interp(g, long_, A[i, :, w]) for w in range(3)], 1) for i in range(len(rg))]); P, Nq = f(P), _n(f(Nq)); W = P + Nq * (.25 / IN); m, k = len(rg), len(g); x = np.tile(sens * (g - c), m); y = np.repeat((rg - (t0 + t1) / 2) / IN, k); W = W.reshape(-1, 3); F = [(i * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j) for i in range(m - 1) for j in range(k - 1)]
    if sens < 0: F = [q[::-1] for q in F]
    a = r.data; me = bpy.data.meshes.new(a.name); me.from_pydata((np.stack([W[:, 0], -W[:, 2], W[:, 1]], 1) * .0254).tolist() if abs(np.abs(np.array(a.vertices[0].co)).max()) < 5 else np.stack([W[:, 0], -W[:, 2], W[:, 1]], 1).tolist(), [], F)
    for q in a.materials: me.materials.append(q)
    for nom, U in (("UVMap", np.c_[x + 5000, y]), ("DECOR", np.c_[x / L + .5, y / h + .5])):
        u = me.uv_layers.new(name=nom)
        for l in me.loops: u.data[l.index].uv = U[l.vertex_index]
    me.polygons.foreach_set("use_smooth", np.ones(len(F), bool)); me.update(); r.data = me; bpy.data.meshes.remove(a); print("   %s deroulee : %d faces" % (d["nom"], len(F))); return r


# ------------------------------------------------------------------ assemblage
def _d(nom, os_, libelle, ref="", atlas="P", densite=1.0, **k): return dict(nom=nom, os_=os_, libelle=libelle, ref=ref or "peau6 : refonte/porte6/REFERENCES.md", atlas=atlas, densite=densite, eclate=k.pop("eclate", (-8, 0, 0)), ouvert=1, **k)


def levier_bouton(PO):
    """levier repris tel quel ; le bouton passe au fond d'une cuvette moulee dans le panneau, la bague noire disparait (audit du 28/12, point I)"""
    r = []
    for d in PO.levier_int():
        if d["nom"] == "PP_BAGUE_BOUTON": continue
        if d["nom"] == "PP_BOUTON": d["p"] = P8().bouton()
        if d["nom"] == "PP_LEVIER_INT": d["p"].m = ["inox_poli" if x == "inox" else x for x in d["p"].m]          # face miroir (F-HAHF)
        r.append(d)
    return r


def mailles(quoi=None):
    """{nom: (Maille, dict)} ; quoi : noms voulus"""
    G = dict(detail="GARNITURE"); fx = dict(atlas="C", dedans=1); L = {}
    def aj(f, d):
        if quoi is None or d["nom"] in quoi: L[d["nom"]] = (f(), d)
    aj(garniture_haut, _d("PP_GARNITURE_HAUT", PP, "Garniture haute de la porte pilote, d'une pièce autour de la vitre, avec sa poignée de maintien et sa fente de désembuage", **G))
    aj(P8().garniture_bas, _d("PP_GARNITURE_BAS", PP, "Garniture basse de la porte pilote : creux du levier, bossage de la bouche d'air, poche, renfoncement du marchepied", **G))
    aj(lambda: P8().accoudoir()[0], _d("PP_ACCOUDOIR", PP, "Accoudoir de la porte pilote, gainé de cuir", detail="CUIR", eclate=(-12, 0, 0)))
    aj(lambda: (vitre_poignee(), joint_glace("vitre_porte6", 12.0, 9.2, larg=3.6, h=1.9) + cache_glace(9.2))[1], _d("PP_JOINT_GLACE", PP, "Joint noir de la glace de porte, d'épaisseur constante", densite=.7))
    aj(lambda: plaque()[0], _d("PP_PLACARD", PP, "Plaque des limites d'emploi, sur l'appui sous la glace du pilote"))
    aj(joint_ceinture_porte, _d("PP_LISERE", PP, "Joint fin entre garniture claire et garniture foncée de la porte", densite=.5))
    # 28/12/2026, audit point 1 : capot retire, il n existe pas sur le vrai 960 (echelle repliee a nu)
    # aj(capot_marchepied, _d("PP6_CAPOT_MARCHEPIED", FU, "Capot de cuir rembourré devant le marchepied replié, fixé au seuil de la porte pilote", ref="Photo de l'utilisateur du 26/12, 22 h", detail="CUIR", eclate=(-10, 0, 0)))
    aj(joint_porte, _d("PP6_JOINT_PORTE", FU, "Lèvre noire continue dans le jeu de la porte pilote", densite=.7))
    for c, x, n in ((1, "G", "gauche"), (-1, "D", "droit")):
        s = "_g" if c > 0 else "_d"
        aj(lambda c=c: haut(c), _d("PP6_MONTANT_" + x, FU, "Garniture claire du poste, côté %s : montant de pare-brise, plafond latéral et montant arrière" % n, eclate=(-6 * c, 0, 0), **G, **fx))
        aj(bas_g if c > 0 else bas_d, _d("PP6_PAROI_BASSE_" + x, FU, "Paroi basse du poste, côté " + n, eclate=(-6 * c, 0, 0), **G, **fx))
        aj(lambda c=c: pare_brise(c), _d("PP6_PARE_BRISE_" + x, FU, "Retour de garniture et joint noir du pare-brise, côté " + n, eclate=(-6 * c, 2, 0), **G, **fx))
        def joints(c=c, s=s):
            r = joint_fixe("montant_arriere" + s, _vers_q(-15.5, -151.6, c), (c * 25.6, -151.6)) + joint_fixe("montant_arriere" + s, (c * 20.4, -151.6), K.C("montant_arriere" + s).q[0 if c > 0 else -1]) + joint_bord("plafond" + s, lambda a: (a > K.vers_carte(K.point(K.dessus(c * 11.6, -151.6)))[0][0, 1]) & (a < -124), "pare_brise" + s, .4); f = lambda a: _vers_q(float(K._y_ceinture(np.array([a]))[0]), a, c)
            return r + (joint_bord("ceinture_g", lambda a: (a > -151.6) & (a < -140), "porte_pilote", 2.2) + joint_bord("ceinture_g", lambda a: (a > -120) & (a < -111.8), "porte_pilote", 2.2) if c > 0 else joint_fixe("ceinture_d", f(-151.6), f(-111.8)))
        aj(joints, _d("PP6_JOINTS_" + x, FU, "Joints fins entre panneaux fixes du poste, côté " + n, densite=.4, **fx))
    aj(lambda: joint_glace("vitre_droite", 12.0, 9.2, larg=3.6, h=1.9), _d("PP6_JOINT_GLACE_D", FU, "Joint noir de la glace latérale droite", densite=.7, **fx))
    aj(lambda: accoudoir(-1, False)[0], _d("PP6_ACCOUDOIR_D", FU, "Accoudoir du flanc droit, gainé de cuir", detail="CUIR", eclate=(12, 0, 0), **fx))
    if "plafond" in os.environ.get("PP6", ""): aj(plafond_poste, _d("PP6_PLAFOND_POSTE", FU, "Plafond du poste", eclate=(0, 8, 0), **G, **fx))
    return L


def objet_(m, nom):
    """Maille -> objet Blender : UV en pouces, une matiere par etiquette (nom de finition), normales exactes"""
    o = K.vers_blender(m, nom, None, IN); o["normales"] = "champ"; return o


def plaque_pied_(PO):
    """fond de la niche du marchepied (photo ref_t980_bas) : la piece d'avant, reposee sur le nouveau fond"""
    d = PO.plaque_pied(); q = _vers_q(-1.6, -122.05); P, N = K.point(q, -34 + 1.8)[0], K.normale(q)[0]; x = _n(np.array([0, 0, 1.0]) - N[2] * N); A, B = np.eye(4), np.eye(4); A[:3, 0], A[:3, 1], A[:3, 2], A[:3, 3] = (0, 0, 1.0), (0, 1.0, 0), (-1.0, 0, 0), (PO.X_ALCOVE, -1.60, -122.05); B[:3, 0], B[:3, 1], B[:3, 2], B[:3, 3] = x, np.cross(N, x), N, P; d["p"] = d["p"].T(B @ np.linalg.inv(A)); return d


def pieces():
    import pieces_fus_porte_pilote as PO, rubans as RB, formes as X
    from geo import Piece, garde_sens
    DECORS[:], LIGNES[:], FEUX[:] = [], [], []; L = [dict(d, p=objet_(m, n)) for n, (m, d) in mailles().items()]; DECORS.extend(plaque()[1])
    import pieces6_prise; DECORS.append(pieces6_prise.etiquette_prise())              # HANDLE HERE ; image : pieces6_prise.dessine(dossier)
    # repris tels quels de l'ancien module : levier, bouton et sa cuvette, bouche d'air, tirette (memes noeuds, memes axes, memes places)
    L += levier_bouton(PO) + [P8().bouche_air(), P8().tirette()]          # plaque_pied_ : retiree (audit du 28/12, point A : le renfoncement est nu)
    # reperes de verrouillage : disques verts hachures, devant des disques rouges rayes ; ils reculent avec PP_REPERES comme avant
    ve, ro, gl, ba = Piece(), Piece(), Piece(), Piece(); W = voyants(places_voyants()[:3], None)[1] + voyants(places_voyants()[3:], P8().relief)[1]

    def pose(p, M, Q, z, fin): p.ajoute(np.array([(M @ [*v, z, 1])[:3] for v in Q]), [tuple(range(len(Q)))], [[(v[0], v[1]) for v in Q]], fin)
    def rond(p, M, pr, fin, n=20):
        """tour de profil [(rayon, z)...] en mm autour de l'axe du repere ; rayon 0 au bout : ferme en pointe"""
        w = np.arange(n) * 2 * np.pi / n; V = [np.stack([a / IN * np.cos(w), a / IN * np.sin(w), np.full(n, z / IN)], 1) for a, z in pr if a > 0]; k = len(V); V = np.concatenate(V + ([[[0, 0, pr[-1][1] / IN]]] if pr[-1][0] == 0 else [])); F = [(i * n + a, i * n + (a + 1) % n, (i + 1) * n + (a + 1) % n, (i + 1) * n + a) for i in range(k - 1) for a in range(n)]
        if pr[-1][0] == 0: F += [((k - 1) * n + a, (k - 1) * n + (a + 1) % n, k * n) for a in range(n)]
        p.ajoute((np.c_[V, np.ones(len(V))] @ M.T)[:, :3], F, [[(V[i][0], V[i][1]) for i in f] for f in F], fin)
    for M, R_ in W:                                                                   # vrai avion (refs/15) : lentille bombee dans un fin lisere de metal, hachures vertes au fond
        r = (R_ - .5) / IN; c = [(r * math.cos(v), r * math.sin(v)) for v in np.arange(24) * math.pi / 12]; s = math.sqrt(.5); w = r / 3.5; g = R_ - .55
        rond(ba, M, [(R_ + .32, -.14), (R_ + .20, .10), (R_ - .25, .12), (g, .0), (g, -1.6)], "cadre_porte_gris", 36); rond(gl, M, [(g, .0), (g * .68, .080 * g), (g * .34, .132 * g), (0, .15 * g)], "vitre", 36)
        for k in range(-4, 4):
            q = PO.coupe_(PO.coupe_(c, (s, s), (k + 1) * w), (-s, -s), -k * w)
            if len(q) > 2: pose(ve, M, q, -.040, "vert_vif" if k % 2 else "cadre_porte_gris"); pose(ro, M, q, -.054, "rouge_vif" if k % 2 else "cadre_porte_gris")
    L.append(dict(p=garde_sens(ba), nom="PP_VOYANTS_BAGUES", os_=PP, atlas="P", densite=1.6, ouvert=1, eclate=(-13, 0, 0), ref="REFERENCES §5, refs/15", libelle="Fins liserés de métal des quatre repères de verrouillage"))
    L.append(dict(p=garde_sens(ve), nom="PP_REPERES", os_="PP_REPERES", atlas="P", densite=1.6, ouvert=1, eclate=(-12, 0, 0), ref="REFERENCES §5", libelle="Repères verts hachurés des verrous : ils s'effacent derrière un disque rouge dès que le levier tourne"))
    L.append(dict(p=garde_sens(ro), nom="PP_VOYANTS", os_=PP, atlas="P", densite=1.6, ouvert=1, eclate=(-13, 0, 0), ref="REFERENCES §5", libelle="Disques rouges rayés, au fond des quatre repères de verrouillage"))
    L.append(dict(p=garde_sens(gl), nom="PP_VOYANTS_VERRE", os_=PP, atlas="V", densite=1.0, niv=2, ouvert=1, eclate=(-14, 0, 0), ref="REFERENCES §5", libelle="Lentilles bombées des quatre repères"))
    P, N = P8().couture(*P8().accoudoir()[1:]); L.append(RB.dict_ruban("PP_COUTURES", PP, RB.ruban(P, N, "couture_claire", leve=.006), "couture_claire", "Surpiqûre continue de l'arête de l'accoudoir", "REFERENCES §1", eclate=(-15, 0, 0)))
    P, N = couture_acc(accoudoir(-1, False)[1], cote=-1); L.append(RB.dict_ruban("PP6_COUTURES_D", FU, RB.ruban(P, N, "couture_claire", leve=.006), "couture_claire", "Surpiqûre continue de l'accoudoir droit", "REFERENCES §1", eclate=(15, 0, 0), dedans=1))
    PO.DECORS[:] = []; PO.etiquettes(); DECORS.extend(PO.DECORS)                      # arcs PULL & TURN et HOLD TO UNLOCK, sur PP_GARNITURE_BAS
    for d in L: d.setdefault("ouvert", 1) if d["nom"] in ("PP_BAGUE_BOUTON", "PP_BOUCHE_AIR", "PP_TIRETTE", "PP_PLAQUE_PIED") else None
    return L


if __name__ == "__main__" and sys.argv[1:2] == ["grain"]: print(*ecrit_grain(*sys.argv[2:]), sep="\n")
