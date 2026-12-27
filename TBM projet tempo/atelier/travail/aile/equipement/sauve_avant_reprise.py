# -*- coding: utf-8 -*-
"""Ailes du TBM 960, module « equipement » : nacelle du radar météo (aile gauche), pitots, palette de décrochage (aile droite), sonde de température (gauche), remplissage de carburant,
plaque de mise à la terre, mise à l'air libre, purges, ferrure d'amarrage, marquages. Tout est décrit à la place de l'aile GAUCHE (x > 0) ; groupe AILE (fixe).

Radar : repère local MR = X vers le bout d'aile, Y = normale de l'aile (motif des vis tourné de 7,5 deg), Z = axe du radome vers le nez ; z = 0 au plan des vis, z = -.5 au joint.
L'axe est CABRE de 2,3 deg (nez vers le haut, parallèle à la corde) : mesuré par calage sur F-HEGM (-2,3), sur F-HAHF EBACE vu de côté (-2,2) et par la vue de dessus officielle ; la fiche disait « piqué »."""
import math
import numpy as np
import cotes_aile as G, tolerie as T, formes as F, fonte as c
from cotes_aile import PEAU, uv, mm, pchip
from geo import Piece, somme, revolution, extrusion, tige, tube, cercle, six_pans, rot, tra, lisse, garde_sens

PI, RAD = math.pi, math.pi / 180


# ================================================================== outils
def norme(v): v = np.asarray(v, float); return v / max(np.linalg.norm(v), 1e-12)


def pose(x, a, face, d=0.0):
    """repère posé sur la peau : Z = normale sortante, X = vers l'avant (Y = vers le bout d'aile sur l'extrados, vers l'emplanture sur l'intrados)"""
    return T.reperes(PEAU, uv(x, a, face).reshape(-1, 2), d, (0, 1.0) if face == "h" else (0, -1.0))[0]


class Decale:
    """carte locale posée sur la peau : (X, Y) du repère pose(x, a, face) -> point de la peau, à plat ; sert aux petites embases qui épousent la courbure"""
    def __init__(s, x, a, face): s.o = uv(x, a, face).reshape(2); s.k = np.array([-1.0, 1.0]) if face == "h" else np.array([1.0, -1.0])
    def __call__(s, P): P = np.asarray(P, float).reshape(-1, 2); return s.o + np.stack([P[:, 1] * s.k[0], P[:, 0] * s.k[1]], 1)
    def reperes(s, P, d=0.0): return T.reperes(PEAU, s(P), d, (0, s.k[1]))


def semelle(nom, D, contour, trous=(), d0=-.05, d1=.06, fin="fuselage_ext", biseau=.02, maille=(.9, .9), **k):
    """plaque mince qui épouse la peau : contour et trous en (X, Y) locaux"""
    return T.tole(nom, PEAU, D(contour), [D(t) for t in trous], d0=d0, d1=d1, maille=maille, bord=(.8, .8), biseau=biseau, fin=fin, fin_dos=fin, fin_chant=fin, **k)


def petite_vis(d, n=8, fin="visserie", h=.5):
    """vis à tête ronde, empreinte en creux ; d : diamètre de la tête"""
    r = d / 2; return revolution([(-.02, r), (.10 * d * h * 2, r), (.30 * d * h * 2, .80 * r), (.40 * d * h * 2, .42 * r), (.18 * d * h * 2, .34 * r), (.18 * d * h * 2, 0)], n, fin, seuil=50)


def vis_ronde_croix(d=.44, n=12, fin="visserie"):
    """vis à tête ronde et empreinte cruciforme : calotte et dessus creusé"""
    r = d / 2; h = .30 * d; return revolution([(-.03, .97 * r), (.16 * h, r), (.62 * h, .90 * r), (h - .003, .66 * r)], n, fin, seuil=60) + T.vis_fraisee(2 * .66 * r, fin, "croix", h=h, prof=.07, n=n)


def _i(a, b, r): return np.maximum(a, b) if r <= 0 else np.minimum(-r, np.maximum(a, b)) + np.hypot(np.maximum(r + a, 0), np.maximum(r + b, 0))
def _u(a, b, r): return np.maximum(r, np.minimum(a, b)) - np.hypot(np.maximum(r - a, 0), np.maximum(r - b, 0))      # r : tableau permis


# ================================================================== RADAR
RD = G.RADAR; X0, RR = RD["x"], RD["r"]; AX_Y = -4.45; CABRE = 2.3 * RAD; ROULIS = 7.5 * RAD; Z_JOINT = -.5
UR = np.array([0.0, math.sin(CABRE), math.cos(CABRE)]); NR = np.array([0.0, math.cos(CABRE), -math.sin(CABRE)]); OR = np.array([X0, AX_Y, RD["vis"]])
_e = np.array([-math.sin(ROULIS), math.cos(ROULIS), 0.0]); EY = norme(_e - (_e @ UR) * UR); EX = np.cross(EY, UR); MR = np.eye(4); MR[:3, 0], MR[:3, 1], MR[:3, 2], MR[:3, 3] = EX, EY, UR, OR
A_FENTE = -143.6                                                               # fente entre le corps et la queue [M] EBACE 554 ; vis .6 in derrière
def y_ba(x): return -3.42 + .1135 * (np.asarray(x, float) - 178.0)               # ligne la plus en avant du bord d'attaque
def y_couture(x): return y_ba(x) + .42                                          # bas des oreilles et couture du collier [M] F-HEGM : .4 à .5 in au-dessus du bord d'attaque


class ChampAile:
    """distance signée à la peau (négative dedans) autour du radar : sections exactes tous les 4 in, rangées dans des tables"""
    def __init__(s, x0=168.0, x1=188.0, n=6, pas=.07):
        s.X = np.linspace(x0, x1, n); s.pas = pas; s.a = np.arange(-30.0, 4.0 + pas, pas); s.y = np.arange(-11.0, 8.0 + pas, pas); A, Y = np.meshgrid(s.a, s.y, indexing="ij"); Q = np.stack([A.ravel(), Y.ravel()], 1); v = np.r_[-np.geomspace(35, .06, 80), 0.0, np.geomspace(.06, 35, 80)]; t = []
        for x in s.X: P = PEAU.point(np.stack([np.full(len(v), -x), v], 1)); t.append(c._polygone(np.stack([P[:, 2] - float(G.a_ba(x)), P[:, 1] - float(y_ba(x))], 1))(Q).reshape(A.shape))
        s.T = np.stack(t).astype(np.float32)

    def __call__(s, P):
        x = P[:, 0]; g = [(x - s.X[0]) / (s.X[1] - s.X[0]), (P[:, 2] - G.a_ba(x) - s.a[0]) / s.pas, (P[:, 1] - y_ba(x) - s.y[0]) / s.pas]; i, u = [], []
        for q, n in zip(g, s.T.shape): j = np.clip(q.astype(int), 0, n - 2); i.append(j); u.append(np.clip(q - j, 0, 1))
        r = 0
        for a in (0, 1):
            for b in (0, 1):
                for d in (0, 1): r = r + s.T[i[0] + a, i[1] + b, i[2] + d] * (u[0] if a else 1 - u[0]) * (u[1] if b else 1 - u[1]) * (u[2] if d else 1 - u[2])
        return r * .9935


_AILE = []
def aile(P):
    if not _AILE: _AILE.append(ChampAile())
    return _AILE[0](P)


def table(L):
    """points (a, valeur) -> fonction rapide de a"""
    L = sorted(L); A, V = np.array(L, float).T; f = pchip(A, V); g = np.arange(A[0], A[-1] + .02, .02); v = f(g); return lambda a: np.interp(a, g, v)


# corps du dessous : ellipse de demi-axes B (travers) et D - E (vers le bas), centrée E sous l'axe [M] F-HEGM, EBACE 554 (dessous), N850BN (empreinte)
_D = table([(-157, 1.70), (-154.8, 1.74), (-153.6, 1.86), (-152.4, 2.12), (-150.4, 2.62), (-148, 3.38), (-145.1, 4.12), (-142.2, 4.72), (-139.5, 5.18), (-136.5, 5.56), (-133, 5.82), (-129.4, 5.90), (-124, 5.90)])
_E = table([(-157, 1.62), (-154.8, 1.62), (-152.4, 1.58), (-150.4, 1.48), (-148, 1.28), (-145.1, .98), (-142.2, .62), (-139.5, .30), (-136.5, .08), (-133, 0), (-129.4, 0), (-124, 0)])
_B = table([(-157, .05), (-154.85, .05), (-154.7, .60), (-154.4, 1.12), (-153.8, 1.72), (-152.6, 2.42), (-150.6, 3.18), (-148, 3.92), (-145.1, 4.62), (-142.2, 5.14), (-139.5, 5.50), (-136.5, 5.76), (-133, 5.89), (-129.4, 5.90), (-124, 5.90)])


def nacelle(P):
    """champ du corps du dessous (sans l'aile)"""
    w = P - OR; z = w @ UR; h = w @ NR; s = P[:, 0] - X0; a = OR[2] + z; B, D, E = _B(a), _D(a), _E(a); y = h + E; r = np.where(y < 0, D - E, 5.90 + E); k0 = np.hypot(s / B, y / r); k1 = np.hypot(s / B ** 2, y / r ** 2)
    return np.maximum(np.where(k1 < 1e-6, -1.0, k0 * (k0 - 1) / np.maximum(k1, 1e-6)), -154.85 - a)


# carénage du dessus : ligne de crête (y), rayon et centre des sections, congé avec l'aile, épaisseur au-dessus de la peau, empreinte vue de dessus
_CRETE = table([(-146, .70), (-143.2, 1.00), (-142.4, 1.09), (-140.2, 1.235), (-138.5, 1.33), (-136.5, 1.40), (-133, 1.46), (-129.4, AX_Y - .5 * math.sin(CABRE) + 5.95), (-126, AX_Y - .5 * math.sin(CABRE) + 6.0)])
_RAY = table([(-146, 3.6), (-142.4, 3.9), (-140, 4.4), (-137.5, 5.2), (-134.5, 5.9), (-132, 5.95), (-124, 5.95)])
_CENTRE = table([(-146, .42), (-140, .40), (-137, .26), (-133, .03), (-131, 0), (-124, 0)])
_CONGE = table([(-146, .55), (-140, .75), (-137, 1.2), (-134.5, 1.7), (-124, 1.7)])
_EP = table([(-146, .030), (-136.6, .030), (-135.2, .065), (-124, .065)])
_DEMI = [(6.3, -126.0), (6.3, -131.7), (6.22, -132.9), (6.0, -134.1), (5.72, -134.95), (5.45, -135.35), (4.95, -135.62), (4.30, -135.82), (3.72, -136.5), (3.14, -137.6), (2.55, -139.0), (2.00, -140.5), (1.55, -141.8), (1.22, -142.55), (.72, -142.98)]
EMPREINTE = np.array(_DEMI + [(0.0, -143.10)] + [(-s, a) for s, a in _DEMI[::-1]])


def _seam(P): return (y_couture(P[:, 0]) - P[:, 1]) * .9936                      # > 0 sous la couture
def _joint(P): return (P - OR) @ UR - Z_JOINT                                    # > 0 devant le joint


def coque_haute(P):
    a = P[:, 2]; s = P[:, 0] - X0; w = aile(P); R = _RAY(a); cy = np.hypot(s - _CENTRE(a), P[:, 1] - (_CRETE(a) - R)) - R; d = _u(cy, w - _EP(a), _CONGE(a)); e = c._polygone(EMPREINTE)(np.stack([s, a], 1)); d = _i(d, _i(e, _seam(P), .12), .018); d = _i(d, _joint(P), .02)
    return np.maximum(d, -.10 - w)


def corps_bas(P): return np.maximum(_i(_i(np.maximum(nacelle(P), -.06 - _seam(P)), _joint(P), .02), A_FENTE + .022 - P[:, 2], .015), -.08 - aile(P))
def queue_bas(P): return np.maximum(_i(nacelle(P), P[:, 2] - (A_FENTE - .022), .015), -.08 - aile(P))


def contour_mastic(n=361):
    """ligne (u, v) où le corps rencontre la peau : de la couture côté emplanture, autour de la queue, à la couture côté bout d'aile"""
    ce = np.array([-X0, 8.0]); v0 = -.95; A = np.linspace(math.atan2(v0 - 8.0, 5.9), PI + math.atan2(8.0 - v0, 5.9), n); d = np.stack([np.cos(A), np.sin(A)], 1); t = np.linspace(.5, 24, 471); L = []
    for q in d: X = PEAU.point(ce + t[:, None] * q); f = nacelle(X); i = np.nonzero((f[:-1] < 0) & (f[1:] >= 0))[0][-1]; k = f[i] / (f[i] - f[i + 1]); L.append(ce + (t[i] + k * (t[i + 1] - t[i])) * q)
    L = np.array(L); s = T.longueur(L, False); g = [0.0]
    while g[-1] < s[-1]: q = T.au_long(L, [g[-1]], False)[0]; g.append(g[-1] + (.32 if q[1] < 1.3 else 1.5 if q[1] < 15 else .85 if q[1] < 21 else .30))
    g = np.array(g) * s[-1] / g[-1]; return T.au_long(L, g, False)


def sur_corps(y, a, cote):
    """point du flanc du corps à la hauteur y, à la station a (cote = +1 bout d'aile, -1 emplanture), et sa normale"""
    x = X0 + cote * np.linspace(.2, 7, 400); P = np.stack([x, np.full(400, y), np.full(400, a)], 1); f = nacelle(P); i = np.nonzero((f[:-1] < 0) & (f[1:] >= 0))[0][-1]; k = f[i] / (f[i] - f[i + 1]); p = P[i] + k * (P[i + 1] - P[i]); return p, c.gradient(nacelle, p[None])[0]


# --- radome : génératrice (abscisse curviligne depuis le plan des vis)
_b = np.linspace(0, PI / 2, 12); _bf = np.linspace(0, PI / 2, 2001); _ell = lambda b: np.stack([RD["cylindre"] + 11.1 * np.sin(b), RR * np.cos(b)], -1); _gf = np.vstack([[[Z_JOINT, RR]], _ell(_bf)]); _gs = np.r_[0, np.cumsum(np.linalg.norm(np.diff(_gf, axis=0), axis=1))] + Z_JOINT
def generatrice(v): return np.stack([np.interp(v, _gs, _gf[:, 0]), np.interp(v, _gs, _gf[:, 1])], -1)


def carte_radome(phi):
    """carte d'une bande : u = travers (vers phi croissant), v = le long de la génératrice depuis le plan des vis ; phi compté de Y local vers X local"""
    def point(u, v): q = generatrice(v); f = phi - u / np.maximum(q[:, 1], .5); P = np.stack([q[:, 1] * np.sin(f), q[:, 1] * np.cos(f), q[:, 0]], 1); return P @ MR[:3, :3].T + MR[:3, 3]
    def normale(u, v): e = .02; q0, q1 = generatrice(v - e), generatrice(v + e); t = (q1 - q0) / np.linalg.norm(q1 - q0, axis=1, keepdims=True); q = generatrice(v); f = phi - u / np.maximum(q[:, 1], .5); N = np.stack([t[:, 0] * np.sin(f), t[:, 0] * np.cos(f), -t[:, 1]], 1); return N @ MR[:3, :3].T
    return T.CarteFonction(point, normale)


V_BANDE = (-.02, 13.35)                                                        # les bandes finissent 8 cm avant le nez (axe)
_LAT = np.array([-.185, -.172, -.148, .148, .172, .185]); _HAUT = np.array([-.02, .017, .004, .004, .017, -.02])


def bandes():
    """quatre parafoudres : ruban noir à bords relevés, points métalliques au fond"""
    p, pts = Piece(), Piece(); rang = [q for q in np.interp(_b, _bf, _gs[1:]) if q < V_BANDE[1] - .5]; rang = np.array(sorted(rang + [(a + b) / 2 for a, b in zip(rang[:-1], rang[1:])] + [2.5])); V = np.r_[V_BANDE[0], rang, V_BANDE[1] - np.array([.20, .10, .03, 0])]; W = np.r_[np.ones(len(V) - 3), .86, .55, .20]; n, m = len(V), len(_LAT)
    for k in (1, 3, 5, 7):
        C = carte_radome(k * PI / 4); P = np.stack([(_LAT[None] * W[:, None]).ravel(), np.repeat(V, m)], 1); X = C.point(P, np.tile(_HAUT, n)); FA, U = [], []
        for i in range(n - 1):
            for j in range(m - 1): q = (i * m + j, i * m + j + 1, (i + 1) * m + j + 1, (i + 1) * m + j); FA.append(q); U.append([(40 * k + _LAT[r % m], V[r // m]) for r in q])
        p.ajoute(X, FA, U, "antenne_noire"); v = np.arange(.36, V_BANDE[1] - .12, .1385); r = .053; A = 2 * PI * np.arange(5) / 5; B = np.concatenate([np.stack([np.r_[r * np.sin(A), 0], q + np.r_[r * np.cos(A), 0]], 1) for q in v]); H = np.tile(np.r_[np.full(5, .003), .026], len(v)); X = C.point(B, H); FA, U = [], []
        for i in range(len(v)):
            for j in range(5): q = (6 * i + (j + 1) % 5, 6 * i + j, 6 * i + 5); FA.append(q); U.append([(40 * k + B[r_][0], B[r_][1]) for r_ in q])
        pts.ajoute(X, FA, U, "inox_poli")
    return garde_sens(p), garde_sens(lisse(pts, 60))


def radar():
    prof = [(Z_JOINT + .03, 0), (Z_JOINT + .03, 5.86), (Z_JOINT + .05, 5.925), (Z_JOINT + .115, 5.925), (Z_JOINT + .12, RR), (2.5, RR)] + [tuple(q) for q in _ell(_b)[:-1]] + [(RD["cylindre"] + 11.1, 0.0)]; fins = ["antenne_noire", "alu_brosse", "alu_brosse"] + ["antenne_noire"] * (len(prof) - 4)
    R = revolution(prof, 48, "antenne_noire", fins=fins, ang0=0.0).T(MR); rub, pts = bandes(); g = generatrice(np.zeros(1))[0]; L = []
    for k in range(8): f = k * PI / 4; n = EX * math.sin(f) + EY * math.cos(f); L.append(F.repere(OR + n * (RR - .004), n, UR) @ rot("Z", 23.0 * k + 11))
    vis = garde_sens(T.seme(vis_ronde_croix(.44), L)); vis.angle = 50.0
    haut = c.coule(coque_haute, (170.9, -5.0, -143.5), (185.1, 2.2, -129.0), "EQ_RADAR_COLLIER", triangles=2300, fin="fuselage_ext", pas=.05)
    bas = c.coule(corps_bas, (171.6, -10.8, -143.9), (184.5, -1.6, -128.9), "EQ_RADAR_CORPS", triangles=1250, fin="fuselage_ext", pas=.07)
    que = c.coule(queue_bas, (172.6, -9.8, -155.2), (183.6, -5.2, -143.3), "EQ_RADAR_QUEUE", triangles=520, fin="fuselage_ext", pas=.06)
    C = contour_mastic(); mas = T.moulure(PEAU, C, [(-.10, -.03), (.055, -.03), (.045, .018), (-.10, .085)], "mastic_noir", ferme=False)
    E = EMPREINTE[5:-5]; X = np.stack([X0 + E[:, 0], E[:, 1]], 1); lis = T.moulure(PEAU, uv(X[:, 0], X[:, 1], "h"), [(-.02, -.02), (.040, -.02), (.040, .006), (-.02, .034)], "mastic_noir", ferme=False)
    # vis fraisées : deux derrière la fente, deux au bout de la queue, deux sur la peau à côté des oreilles
    Mv = []
    for s in (1, -1):
        q = C[np.argmin(np.where((C[:, 0] + X0) * -s > 0, np.abs(PEAU.point(C)[:, 2] + 144.25), 99))]; y = PEAU.point(q[None])[0, 1] - .72; p, n = sur_corps(y, -144.25, s); Mv.append(F.repere(p, n, (0, 0, 1)) @ rot("Z", 30 + 20 * s))
    gros = T.seme(T.vis_fraisee(.46, "visserie", "croix", h=.012, prof=.08, n=16), Mv); Mb = []
    for s in (1, -1):
        x = X0 + .95 * s; y = np.linspace(-6.0, -9.0, 300); P = np.stack([np.full(300, x), y, np.full(300, -153.7)], 1); f = nacelle(P); i = np.nonzero((f[:-1] < 0) & (f[1:] >= 0))[0][-1]; p = P[i]; Mb.append(F.repere(p, c.gradient(nacelle, p[None])[0], (0, 0, 1)))
    gros = gros + T.seme(T.vis_fraisee(.25, "visserie", "croix", h=.008, n=10), Mb) + T.seme(T.vis_fraisee(.30, "visserie", "croix", h=.006, n=12), [pose(X0 + s * 6.42, -134.75, "h") for s in (1, -1)])
    k = dict(cote="g")
    return [dict(p=R, nom="EQ_RADOME", libelle="Radome du radar météo Garmin, noir brillant, sur l'aile gauche", ref="[M] F-HEGM, EBACE 2023 ; [O] GWX 8000", eclate=(0, 0, 22), atlas="Y", densite=1.2, niv=5, **k),
            dict(p=rub, nom="EQ_RADOME_RUBANS", libelle="Quatre rainures des parafoudres du radome, à bords fins", ref="[M] F-HEGM", eclate=(0, 0, 24), atlas="Y", densite=1.1, ouvert=1, **k),
            dict(p=pts, nom="EQ_RADOME_POINTS", libelle="Parafoudres segmentés : pastilles de métal qui guident la foudre le long du radome", ref="[M] F-HEGM : pas .14 in", eclate=(0, 0, 25), atlas="X", densite=1.0, niv=1, ouvert=1, **k),
            dict(p=vis, nom="EQ_RADOME_VIS", libelle="Huit vis à tête ronde cruciforme qui tiennent le radome", ref="[M] F-HEGM", eclate=(0, 0, 27), atlas="X", densite=1.4, niv=1, ouvert=1, **k),
            dict(p=haut, nom="EQ_RADAR_COLLIER", libelle="Collier du dessus : deux oreilles posées sur le bord d'attaque et carénage qui meurt sur l'extrados", ref="[M] F-HEGM, vue de dessus officielle ; [E] congés", eclate=(0, 9, 6), atlas="Y", densite=1.2, niv=5, **k),
            dict(p=bas, nom="EQ_RADAR_CORPS", libelle="Corps de la nacelle du radar, fondu dans le bord d'attaque", ref="[M] F-HEGM, EBACE 554, N850BN", eclate=(0, -7, 6), atlas="Y", densite=1.2, niv=5, **k),
            dict(p=que, nom="EQ_RADAR_QUEUE", libelle="Queue de la nacelle, démontable, sous l'intrados", ref="[M] EBACE 554, N850BN", eclate=(0, -10, -4), atlas="Y", densite=1.1, niv=5, **k),
            dict(p=mas, nom="EQ_RADAR_MASTIC", libelle="Cordon de mastic entre la nacelle et l'aile", ref="[P] F-HEGM, N850BN", eclate=(0, -3, 2), atlas="X", densite=.7, **k),
            dict(p=lis, nom="EQ_RADAR_LISERE", libelle="Filet de mastic au bord du carénage du dessus", ref="[P] vue officielle, TBM 980", eclate=(0, 5, 0), atlas="X", densite=.7, **k),
            dict(p=garde_sens(gros), nom="EQ_RADAR_VIS", libelle="Vis fraisées de la queue de nacelle et du collier", ref="[P] F-HEGM, N850BN", eclate=(0, -14, 0), atlas="X", densite=1.2, niv=1, ouvert=1, **k)]


# ================================================================== PITOT (AN5812, un par aile)
PI_ = G.PITOT; PROFIL_AN = np.array([(.0, .0), (.053, .285), (.160, .485), (.321, .640), (.482, .711), (.696, .749), (.910, .732), (1.125, .671), (1.339, .572), (1.660, .367), (1.875, .157), (1.915, .0)])
NA = norme((.1135, -1.0, 0.0))                                                 # perpendiculaire à l'aile, vers le bas


def profil_mat(k=1.0, av=.9575):
    """contour du mât (X vers l'avant, Y) : profil de la norme agrandi k fois, corde centrée sur X = 0"""
    s, e = PROFIL_AN[:, 0] * k, PROFIL_AN[:, 1] * k / 2; x = av * k - s; return [(x[0], 0.0)] + list(zip(x[1:-1], e[1:-1])) + [(x[-1], 0.0)] + list(zip(x[1:-1][::-1], -e[1:-1][::-1]))


def pitot():
    x, av = PI_["x"], PI_["a"]; a = av - .99; o = PEAU.point(uv(x, a, "b"))[0]; M = F.repere(o, NA, (0, 0, 1)); prof = float(PI_["sous_peau"]); D = Decale(x, a, "b"); z1 = 1.05      # le mât peint descend à 1,05 in, le tube coudé continue
    ovale = F.adouci([(1.36, -.40), (1.36, .40), (.55, .68), (-.75, .60), (-1.45, .16), (-1.45, -.16), (-.75, -.60), (.55, -.68)], [.35, .35, .8, .9, .12, .12, .9, .8], 24)
    emb = semelle("EQ_PITOT_EMBASE", D, ovale, d0=-.06, d1=.055, maille=(1.2, 1.2)); mat = F.bloc(profil_mat(1.075), -.30, z1, .035, "fuselage_ext").T(M); L = []
    for sx in (.9575 * 1.075 - .336, .9575 * 1.075 - .336 - 1.10):
        for sy in (1, -1): st = (.9575 * 1.075 - sx) / 1.075; e = float(np.interp(st, PROFIL_AN[:, 0], PROFIL_AN[:, 1])) * 1.075 / 2; de = float(np.interp(st + .05, PROFIL_AN[:, 0], PROFIL_AN[:, 1]) - np.interp(st - .05, PROFIL_AN[:, 0], PROFIL_AN[:, 1])) / .2; L.append(F.repere((sx, sy * (e - .004), .74), (de, sy, 0), (0, 0, 1)))
    vis = T.seme(petite_vis(.21, 8), [M @ q for q in L]); vis = vis + T.seme(petite_vis(.20, 7), [q for q in D.reperes([(1.10, .0), (-.98, .28), (-.98, -.28)], .05)])
    # tube coudé chromé : mât profilé à coin arrière-bas arrondi, tube horizontal, nez conique percé
    Mxz = np.eye(4); Mxz[:3, 0], Mxz[:3, 1], Mxz[:3, 2] = (1, 0, 0), (0, 0, 1), (0, -1, 0); r = PI_["d"] / 2; tip = .9575 + 3.5; cote_ = F.adouci([(-.95, .6), (.96, .6), (.96, prof + r), (-.95, prof + r)], [.02, .02, .02, 1.15], 12)
    mt = c.inter(c.prisme(profil_mat(1.0), np.eye(4), .6, prof + r + .2, r=.02), c.prisme(cote_, Mxz, -1, 1, r=.02), r=.10); tu = c.cylindre((-.15, 0, prof), (tip - .625, 0, prof), r, ch=.01); ne = c.cylindre((tip - .64, 0, prof), (tip, 0, prof), r, ch=.02, rb=.150)
    f = c.moins(c.union(mt, c.union(tu, ne, r=.12), r=.28), c.cylindre((tip - .55, 0, prof), (tip + .3, 0, prof), .118, ch=.004), r=.012); chaud = c.plan((2.55, 0, 0), (-1, 0, 0))
    tb = c.coule(f, (-1.05, -.45, .55), (tip + .05, .45, prof + r + .08), "EQ_PITOT_TUBE", triangles=780, fin="chrome", M=M, pas=.035, zones=[(chaud, "acier_chaud")], directions=np.vstack([np.eye(3)[1:], -np.eye(3)[1:], [[1, 0, 0]]]))
    trous = somme([revolution([(0, .055), (.004, .048), (.004, 0)], 8, "fond_vis").T(M @ F.repere(p, n, (0, 1, 0))) for p, n in (((1.9, 0, prof + r - .001), (0, 0, 1)), ((-.40, 0, prof + r - 1.15 + 1.15 * math.cos(math.asin(.60 / 1.15)) - .002), (-.60, 0, .98)))]); fond = extrusion(cercle(0, 0, .112, 10), 0, .02, fin="interieur_noir").T(M @ F.repere((tip - .40, 0, prof), (1, 0, 0), (0, 1, 0)))
    return [dict(p=emb, nom="EQ_PITOT_EMBASE", libelle="Embase du pitot, qui épouse l'intrados", ref="[P] F-HAHF, N961PG ; [E] contour", eclate=(0, -4, 0), atlas="Y"), dict(p=mat, nom="EQ_PITOT_MAT", libelle="Mât caréné du pitot, peint", ref="[P] ; [E] hauteur", eclate=(0, -7, 0), atlas="Y", densite=1.2),
            dict(p=tb, nom="EQ_PITOT_TUBE", libelle="Tube de Pitot AN5812 chauffant, chromé, bout bruni par la chaleur", ref="[O] AN5812", eclate=(0, -11, 0), atlas="X", densite=1.4), dict(p=trous + fond, nom="EQ_PITOT_TROUS", libelle="Prise de pression totale et trous de drainage du pitot", ref="[O] AN5812", eclate=(0, -11, 0), atlas="X", niv=1, ouvert=1),
            dict(p=vis, nom="EQ_PITOT_VIS", libelle="Vis du mât et de l'embase du pitot", ref="[O] quatre vis du mât ; [E] trois vis d'embase", eclate=(0, -14, 0), atlas="X", niv=1, densite=1.2, ouvert=1)]


# ================================================================== PALETTE DE DECROCHAGE (aile droite)
def palette():
    x, l = G.PALETTE_D["x"], G.PALETTE_D["l"]; h = l / 2; v0, v1 = -1.35, 3.05; C = np.array(F.rect(l, v1 - v0, .34, -x, (v0 + v1) / 2)); vf = (.20, 1.35); fente = np.array(F.rect(.34, vf[1] - vf[0], .12, -x, sum(vf) / 2))
    pl = T.tole("EQ_PALETTE_PLATINE", PEAU, C, [fente], d0=-.03, d1=.066, maille=(1.5, .30), bord=(1.0, .32), biseau=.018, fin="alu_brosse", fin_dos="alu_brosse", fin_chant="alu_brosse"); fo = T.tole("EQ_PALETTE_FENTE", PEAU, np.array(F.rect(.42, vf[1] - vf[0] + .08, .1, -x, sum(vf) / 2)), d0=-.02, d1=.046, maille=(.5, .30), bord=(.5, .3), biseau=.004, fin="interieur_noir", fin_dos="interieur_noir")
    M = T.reperes(PEAU, [(-x, 1.02)], .03, (0, 1.0))[0]      # X local vers l'arrière (sous l'aile), Z sortant
    pal = extrusion(F.adouci([(-.10, 0), (.10, 0), (.10, .30), (.34, .34), (.34, .74), (-.34, .74), (-.34, .34), (-.10, .30)], [0, 0, .04, .05, .10, .10, .05, .04], 45), -.022, .022, fin="inox").T(M @ rot("Y", 12) @ F.repere((0, 0, 0), (1, 0, 0), (0, 1, 0)))
    vis = T.seme(T.vis_fraisee(.30, "visserie", "croix", h=.004, n=12), T.reperes(PEAU, [(-x + s * (h - .34), v) for s in (1, -1) for v in (v0 + .32, v1 - .32)], .066)); k = dict(cote="d")
    return [dict(p=pl, nom="EQ_PALETTE_PLATINE", libelle="Platine de métal nu du détecteur de décrochage, au bord d'attaque de l'aile droite", ref="[M] N961PG, F-HAHF", eclate=(0, 0, 10), atlas="X", densite=1.2, **k), dict(p=fo, nom="EQ_PALETTE_FENTE", libelle="Fond de la fente de la palette", ref="[P]", eclate=(0, 0, 8), atlas="X", densite=.6, **k),
            dict(p=pal, nom="EQ_PALETTE", libelle="Palette du détecteur de décrochage, dégivrée électriquement", ref="[P] N961PG ; [E] forme", eclate=(0, 0, 14), atlas="X", densite=1.4, **k), dict(p=garde_sens(vis), nom="EQ_PALETTE_VIS", libelle="Quatre vis de la platine", ref="[P]", eclate=(0, 0, 16), atlas="X", niv=1, ouvert=1, **k)]


# ================================================================== SONDE DE TEMPERATURE (aile gauche)
def sonde():
    o = G.OAT; x, a, r, h = o["x"], o["a"], o["d"] / 2, float(o["h"]); D = Decale(x, a, "b"); M = pose(x, a, "b"); pl = semelle("EQ_SONDE_EMBASE", D, F.enveloppe([(0, 0, .40), (.52, 0, .20), (-.52, 0, .20)], 16), d0=-.04, d1=.05, fin="alu_brosse", maille=(.6, .6))
    p = six_pans(.55, .20, 0, "acier_nu", .045) + revolution([(.20, 0), (.20, .215), (.30, .215), (.34, r), (h - .06, r), (h - .015, r * .72), (h, 0)], 14, "acier_chaud"); vis = T.seme(petite_vis(.20, 8), D.reperes([(.52, 0), (-.52, 0)], .046)); k = dict(cote="g")
    return [dict(p=pl, nom="EQ_SONDE_EMBASE", libelle="Embase de la sonde de température extérieure", ref="[P] F-HAHF EBACE ; [E] contour", eclate=(0, -4, 0), atlas="X", **k), dict(p=p.T(M), nom="EQ_SONDE", libelle="Sonde de température extérieure, sous l'aile gauche", ref="[M] tige de 7,5 mm, haute de 42 mm", eclate=(0, -8, 0), atlas="X", densite=1.4, **k),
            dict(p=vis, nom="EQ_SONDE_VIS", libelle="Vis de l'embase de la sonde", ref="[P]", eclate=(0, -11, 0), atlas="X", niv=1, ouvert=1, **k)]


# ================================================================== CARBURANT
BO = G.BOUCHON


def bouchon():
    x, a, rb, rt, rw = BO["x"], BO["a"], BO["d"] / 2, BO["trou"], BO["d_blanc"] / 2; D = Decale(x, a, "h"); M = pose(x, a, "h"); n = 44; ri = rt - .10
    blanc = T.moulure(PEAU, D(cercle(0, 0, (ri + rw) / 2, n)), [(-(rw - ri) / 2, -.05), ((rw - ri) / 2, -.05), ((rw - ri) / 2 - .008, .014), (-(rw - ri) / 2 + .02, .018)], "autocollant_blanc")
    emb = revolution([(-.16, rb - .45), (-.16, rt + .32), (-.23, rt + .32), (-.23, rb + .05), (-1.05, rb - .02), (-1.05, rb - .20), (-.30, rb - .20), (-.24, rb - .45)], 40, "alu_noir_fond", ferme=True).T(M); joint = revolution([(-.18, rt - .24), (-.065, rt - .24), (-.065, rt - .015), (-.18, rt - .015)], 40, "gris_boitier", ferme=True).T(M)
    # bouchon rouge : couronne à vingt crans carrés, calotte, poignée en T repliée dans son logement
    N, pr = 20, .17; q = 2 * PI / N; dents = []
    for i in range(N): t = i * q; dents += [(rb * math.cos(t - .27 * q), rb * math.sin(t - .27 * q)), (rb * math.cos(t + .27 * q), rb * math.sin(t + .27 * q)), ((rb - pr) * math.cos(t + .31 * q), (rb - pr) * math.sin(t + .31 * q)), ((rb - pr) * math.cos(t + .69 * q), (rb - pr) * math.sin(t + .69 * q))]
    cap = F.bloc(dents, -.12, .058, .02, "rouge_peint") + revolution([(.04, 0), (.04, rb - pr - .03), (.085, rb - pr - .06), (.115, rb - .36), (.120, 0)], 32, "rouge_peint", seuil=50)
    # poignée : barre arquée côté arrière, tige vers l'axe [O] dessin du manuel, pivotée pour que « FWD » soit vers le nez
    R0, R1 = 1.02, 1.80; an = np.radians(np.linspace(180 - 52, 180 + 52, 9)); arc = [(R1 * math.cos(t), R1 * math.sin(t)) for t in an] + [(R0 * math.cos(t), R0 * math.sin(t)) for t in an[::-1] if abs(math.degrees(t) - 180) > 28];
    haut_ = [p for p in arc[9:] if p[1] < 0]; bas_ = [p for p in arc[9:] if p[1] >= 0]; T_ = arc[:9] + haut_ + [(-.83, -.56), (.18, -.56), (.46, -.26), (.46, .26), (.18, .56), (-.83, .56)] + bas_; poi = F.bloc(T_, .10, .205, .035, "rouge_vif")
    creux = extrusion([(1.93 * math.cos(t), 1.93 * math.sin(t)) for t in np.radians(np.linspace(180 - 57, 180 + 57, 12))] + [(.80 * math.cos(t), .80 * math.sin(t)) for t in np.radians(np.linspace(180 + 62, 180 - 62, 8))], .10, .134, fin="joint_brun"); axe = revolution([(.19, 0), (.19, .24), (.225, .24), (.245, .20), (.245, .07), (.215, .05), (.215, 0)], 14, "inox", seuil=30)
    L = [dict(p=blanc, nom="EQ_BOUCHON_ANNEAU", libelle="Anneau blanc du remplissage de carburant", ref="[M] DGA, F-HAHF ; [P]", eclate=(0, 5, 0), atlas="Y", densite=1.2), dict(p=emb + joint, nom="EQ_BOUCHON_EMBASE", libelle="Embase usinée du remplissage, serrée sous la peau, et son joint", ref="[E] coupe de l'embase", eclate=(0, 2, 0), atlas="X", densite=.6),
         dict(p=cap.T(M), nom="EQ_BOUCHON", libelle="Bouchon de carburant rouge à vingt crans", ref="[O] dessin du manuel ; [M] diamètre", eclate=(0, 9, 0), atlas="X", densite=1.3), dict(p=creux.T(M), nom="EQ_BOUCHON_LOGEMENT", libelle="Logement de la poignée dans le bouchon", ref="[O] dessin du manuel", eclate=(0, 10, 0), atlas="X"),
         dict(p=poi.T(M) + axe.T(M), nom="EQ_BOUCHON_POIGNEE", libelle="Poignée en T repliée : soulever et tourner", ref="[O] dessin du manuel", eclate=(0, 13, 0), atlas="X", densite=1.3)]
    return L


def plaque_terre():
    """plaque dressée dans le sens de la corde, dessus descendant vers l'arrière [P] DGA1372, guide 960 p. 6"""
    t = G.TERRE; af, ar = t["a"]; a = (af + ar) / 2; l = af - ar; D = Decale(t["x"], a, "h"); o = PEAU.point(uv(t["x"], a, "h"))[0]; q = PEAU.point(D([(l / 2, 0), (-l / 2, 0)])); X = norme(q[0] - q[1]); N = norme(np.cross(np.cross(X, (-.1135, 1, 0)), X)); M = F.repere(o, np.cross(X, N), X); h = float(t["h"])
    lame = F.bloc(F.adouci([(l / 2, -.12), (l / 2 - .10, h), (-l / 2 + .12, h * .62), (-l / 2, -.12)], [0, .30, .30, 0], 18), -.05, .05, .02, "alu_brosse", bas=.02, trous=[cercle(l / 2 - .62, h * .55, .14, 14)]).T(M); pied = semelle("EQ_TERRE_PIED", D, F.rect(l + .30, .74, .22), d0=-.04, d1=.055, fin="alu_brosse", maille=(1.2, .8))
    prise = tube(-.075, .075, .10, .185, 14, "inox", .015).T(M @ tra(l / 2 - .62, h * .55, 0)); vis = T.seme(petite_vis(.21, 8), D.reperes([(sx, sy) for sx in (1.45, -1.45) for sy in (.22, -.22)], .05))
    return [dict(p=lame + prise, nom="EQ_TERRE", libelle="Plaque de mise à la terre pour l'avitaillement, en métal nu, avec sa prise", ref="[M] DGA1372, 960 ; [E] prise", eclate=(0, 6, 0), atlas="X", densite=1.2), dict(p=pied, nom="EQ_TERRE_PIED", libelle="Pied de la plaque de mise à la terre", ref="[E]", eclate=(0, 3, 0), atlas="X"), dict(p=vis, nom="EQ_TERRE_VIS", libelle="Vis du pied de la plaque de terre", ref="[E]", eclate=(0, 9, 0), atlas="X", niv=1, ouvert=1)]


def mise_a_l_air():
    """demi-ogive creuse, pointe vers l'avant, ouverte vers l'arrière [P] D-FBNV, F-HAHF EBACE"""
    m_ = G.MISE_A_L_AIR; af, ar = m_["a"]; L = af - ar; w, h = float(m_["l"]) / 2, float(m_["h"]); D = Decale(m_["x"], af, "b"); st = np.r_[.004, .02, .06, .13, .24, .38, .55, .76, 1.0]; f = (1 - (1 - st) ** 2.15) ** .60; th = np.linspace(0, PI, 13); e = .055
    def rang(s, k, de=0.0, fd=-.07):      # une section : demi-ellipse posée, plus un bord enfoui sous la peau
        y = np.r_[(w * k - de) * np.cos(th[0]), (w * k - de) * np.cos(th), (w * k - de) * np.cos(th[-1])]; z = np.r_[fd, (h * k - de) * np.sin(th), fd]; return PEAU.point(D(np.stack([np.full(len(y), -s * L), y], 1)), z)
    X = np.stack([rang(s, k) for s, k in zip(st, f)] + [rang(1.0, 1.0, .018), rang(1.0, 1.0, e), rang(.80, .97, e + .03)]); n, m = X.shape[:2]; V = np.vstack([X.reshape(-1, 3), X[0].mean(0)[None], X[-1].mean(0)[None]]); FA, U, fi = [], [], []; dec = np.r_[0, np.cumsum(np.linalg.norm(np.diff(X, axis=0), axis=2).max(1))]; ab = np.r_[0, np.cumsum(np.linalg.norm(np.diff(X[len(st) - 1], axis=0), axis=1))]
    for i in range(n - 1):
        for j in range(m): l = (j + 1) % m; FA.append((i * m + j, (i + 1) * m + j, (i + 1) * m + l, i * m + l)); a1 = ab[l] if l else ab[-1] + 2 * w; U.append([(ab[j], dec[i]), (ab[j], dec[i + 1]), (a1, dec[i + 1]), (a1, dec[i])]); fi.append("fuselage_ext" if i < n - 2 else "interieur_noir")
    for j in range(m): l = (j + 1) % m; FA.append((n * m, j, l)); U.append([(0, -.1), (ab[j], 0), (ab[l] if l else ab[-1] + .1, 0)]); fi.append("fuselage_ext"); FA.append((n * m + 1, (n - 1) * m + l, (n - 1) * m + j)); U.append([(50, 0), (50 + np.cos(6.28 * l / m), np.sin(6.28 * l / m)), (50 + np.cos(6.28 * j / m), np.sin(6.28 * j / m))]); fi.append("interieur_noir")
    og = lisse(Piece().ajoute(V, FA, U, fi), 40); Mv = []
    for s in (.34, .84): k = float(np.interp(s, st, f)); t = .24; y, z = w * k * math.cos(t), h * k * math.sin(t); p = PEAU.point(D([(-s * L, -y)]), z)[0]; M = D.reperes([(-s * L, 0)])[0]; n_ = M[:3, :3] @ norme((.10, -math.cos(t) / w, math.sin(t) / h)); Mv.append(F.repere(p - n_ * .005, n_, M[:3, 0]))
    return [dict(p=og, nom="EQ_MISE_A_L_AIR", libelle="Mise à l'air libre du réservoir : demi-ogive ouverte vers l'arrière, sous l'aile", ref="[M] D-FBNV, F-HAHF", eclate=(0, -6, 0), atlas="Y", densite=1.3), dict(p=T.seme(petite_vis(.20, 8, "vis_peinte"), Mv), nom="EQ_MISE_A_L_AIR_VIS", libelle="Deux vis de la mise à l'air libre", ref="[P] F-HAHF EBACE", eclate=(3, -8, 0), atlas="X", niv=1, ouvert=1)]


def purges():
    """robinets de purge : cuvette sombre, bride à huit vis, joint torique, poussoir à deux plats et fente en croix [O] dessin du manuel, pièce TB1052050001"""
    L = []
    for i, (x, a) in enumerate(G.PURGES):
        M = pose(x, a, "b"); D = Decale(x, a, "b"); cuv = T.moulure(PEAU, D(cercle(0, 0, 1.16, 32)), [(-.14, -.04), (.12, -.04), (.10, .012), (.0, .022), (-.14, .014)], "anodise_noir"); br = revolution([(-.05, 0), (-.05, 1.06), (.012, 1.06), (.030, 1.03), (.030, .64), (.022, 0)], 30, "alu_noir_fond"); jo = revolution([(.02, .575), (.055, .59), (.068, .545), (.055, .50), (.02, .49)], 24, "joint_noir", ferme=True)
        t = [(.52 * math.cos(q), max(-.40, min(.40, .52 * math.sin(q)))) for q in np.linspace(0, 2 * PI, 24, endpoint=False)]; b_, w_ = .27, .045; croix = [(b_, -w_), (b_, w_), (w_, w_), (w_, b_), (-w_, b_), (-w_, w_), (-b_, w_), (-b_, -w_), (-w_, -w_), (-w_, -b_), (w_, -b_), (w_, -w_)]; croix = [((p - q) * .7071, (p + q) * .7071) for p, q in croix]; po = F.bloc(t, -.01, .105, .025, "bronze", trous=[croix, cercle(.41, 0, .045, 8)]); vis = T.seme(revolution([(.02, .088), (.040, .080), (.050, .036), (.040, 0)], 7, "visserie", seuil=60), [tra(.835 * math.cos(q), .835 * math.sin(q), 0) for q in np.radians(np.arange(8) * 45 + 22.5)])
        n = "EXT" if i == 0 else "INT"; mot = "extérieure, derrière le puits" if i == 0 else "d'emplanture"
        L += [dict(p=cuv + (br + jo + po).T(M), nom="EQ_PURGE_" + n, libelle="Purge de carburant " + mot + " : bride, joint torique et poussoir de laiton", ref="[O] manuel ; [M] place ; [E] épaisseurs", eclate=(0, -5, 0), atlas="X", densite=1.2), dict(p=vis.T(M), nom="EQ_PURGE_VIS_" + n, libelle="Huit vis de la purge " + mot, ref="[O] manuel", eclate=(0, -8, 0), atlas="X", niv=1, ouvert=1)]
    return L


def amarrage():
    """ferrure plate dans le sens de la corde, bas arrondi, trou allongé vertical [M] F-HAHF, N961PG"""
    m_ = G.AMARRAGE; x, a, l, h = m_["x"], m_["a"], float(m_["l"]), float(m_["h"]); D = Decale(x, a, "b"); o = PEAU.point(uv(x, a, "b"))[0]; M = F.repere(o, NA, (0, 0, 1)); Mp = M @ F.repere((0, 0, 0), (0, -1, 0), (1, 0, 0))      # plan (a, profondeur)
    C = F.adouci([(-l / 2, -.25), (l / 2, -.25), (l / 2, h), (-l / 2, h)], [0, 0, l * .485, l * .485], 15); T0 = F.rect(mm(20.0), mm(30.0), mm(9.8), 0, h - .80, 24); lug = F.bloc(C, -.155, .155, .035, "acier_nu", bas=.035, trous=[T0]).T(Mp)
    emb = semelle("EQ_AMARRAGE_EMBASE", D, F.rect(2.55, 1.30, .28), d0=-.05, d1=.085, fin="acier_nu", biseau=.03, maille=(1.4, 1.4)); vis = T.seme(petite_vis(.30, 9), D.reperes([(sx, sy) for sx in (.98, -.98) for sy in (.38, -.38)], .08))
    return [dict(p=lug, nom="EQ_AMARRAGE", libelle="Ferrure d'amarrage et de mise sur vérin, percée d'un trou allongé", ref="[M] AOPA 960, F-HAHF ; [E] épaisseur", eclate=(0, -7, 0), atlas="X", densite=1.2), dict(p=emb, nom="EQ_AMARRAGE_EMBASE", libelle="Embase de la ferrure d'amarrage", ref="[E] contour", eclate=(0, -4, 0), atlas="X"), dict(p=vis, nom="EQ_AMARRAGE_VIS", libelle="Quatre vis de la ferrure d'amarrage", ref="[E]", eclate=(0, -10, 0), atlas="X", niv=1, ouvert=1)]


def pieces():
    L = radar() + pitot() + palette() + sonde() + bouchon() + plaque_terre() + mise_a_l_air() + purges() + amarrage()
    for d in L: d.setdefault("os_", "AILE")
    return L


# ================================================================== MARQUAGES (dessins redessinés : dessins_aile_equipement.py)
def _sur(x, a, face): P = uv(x, a, face); return tuple(map(float, PEAU.point(P)[0])), tuple(map(float, PEAU.normale(P)[0]))


def _decors():
    L = []; bx, ba = BO["x"], BO["a"]
    def e(nom, x, a, face, sens, l, h, libelle, ref, sur=None, **k): o, n = _sur(x, a, face); L.append(dict(nom=nom, sur=sur or ("AILE_EXTRADOS" if face == "h" else "AILE_INTRADOS"), o=o, n=n, x=sens, l=l, h=h, libelle=libelle, ref=ref, **k))
    # lecture par quelqu'un debout devant l'aile : sens de lecture vers le bout de l'aile gauche, haut des lettres vers l'arrière
    e("eq_jet_arriere", bx, ba - 3.42, "h", (1, 0, 0), 5.6, 1.50, "Marquage « JET FUEL ONLY » autour du bouchon", "[O] dessin du manuel, redessiné"); e("eq_jet_avant", bx, ba + 3.42, "h", (1, 0, 0), 5.6, 1.50, "Marquage « JET A1 - JP4 » autour du bouchon", "[O] dessin du manuel, redessiné")
    e("eq_placard_carburant", 208.65, -149.1, "h", (1, 0, 0), 5.5, 2.10, "Plaquette du carburant : type, capacité, additif", "[O] manuel, redessinée")
    o, n = _sur(bx, ba, "h"); o = tuple(np.array(o) + .12 * np.array(n)); L.append(dict(nom="eq_bouchon_textes", sur="EQ_BOUCHON", o=o, n=n, x=(1, 0, 0), l=3.70, h=3.70, forme="disque", plat="haut", libelle="Textes du bouchon : OPEN, CLOSE, U.S. GALLONS, FWD", ref="[O] dessin du manuel, redessiné"))
    p = PEAU.point(Decale(bx, ba, "h")([(-1.36, 0)]), .205)[0]; L.append(dict(nom="eq_bouchon_poignee", sur="EQ_BOUCHON_POIGNEE", o=tuple(map(float, p)), n=n, x=(1, 0, 0), l=1.50, h=.36, plat="haut", libelle="« LIFT & TURN » sur la poignée du bouchon", ref="[O] dessin du manuel, redessiné"))
    e("eq_amarrage", G.AMARRAGE["x"] + 1.75, G.AMARRAGE["a"], "b", (0, 0, 1), 2.3, .85, "Repère du point d'amarrage et de levage", "[R] marquage au catalogue ; [E] dessin"); e("eq_purge_ext", G.PURGES[0][0], G.PURGES[0][1] + 1.95, "b", (-1, 0, 0), 1.9, .55, "Repère de la purge de carburant extérieure", "[E] texte", image="eq_purge"); e("eq_purge_int", G.PURGES[1][0], G.PURGES[1][1] + 1.95, "b", (-1, 0, 0), 1.9, .55, "Repère de la purge de carburant d'emplanture", "[E] texte", image="eq_purge")
    e("eq_pitot", G.PITOT["x"] - 1.9, G.PITOT["a"] - 1.0, "b", (0, 0, 1), 2.2, .60, "Avertissement près du pitot chauffant", "[E] texte")
    return L


DECORS = _decors()
