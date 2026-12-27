# -*- coding: utf-8 -*-
"""Aileron, compensateur, spoiler et toute leur commande (aile gauche, repere H en pouces, etat de repos : gouvernes au neutre, spoiler leve de 2,4 deg).

Formes : G.section_aileron pour l'aileron ; photos N2PD (spoiler leve), DGA 1372 (dessus), N850BN, D-FBNV, XO (dessous), usine 2014 (biellettes nues), N101NX (baie, ferrure de charniere) ; dessins 7.4.2 A, C, D et 7.4.4 B ;
photo de la vraie commande de spoiler 2148706, redressee : 0,333 mm par pixel dans le plan du longeron. Points et longueurs de la cinematique : mouv_aile_gauchissement.py (K)."""
import math
import numpy as np
import cotes_aile as G, mouv_aile_gauchissement as K
import tolerie as T, rubans as RB
from cotes_aile import y_haut, y_bas, x_plan, PEAU
from geo import *
from formes import *
from mathutils import Vector
from mathutils.geometry import tessellate_polygon

MM = 1 / 25.4
PEINT, INT, BLANC = "fuselage_ext", "aile_int_blanc", "peinture_blanche"
NOIR, GRIS, BRONZE = "fond_vis", "soute_gris", "acier_sombre"      # gris tres fonce du fond des joints ; appret gris du logement du spoiler et des joues de ses ferrures ; vis gris-bronze
lin = np.linspace
V3 = lambda *q: np.array(q, float)
def uni(v): v = np.asarray(v, float); return v / np.linalg.norm(v)
def base(o, x, y, z): return K.mat(o, x, y, z)
def ech(P): return [(a * MM, b * MM) for a, b in P]      # contour en mm -> pouces


# ================================================================== outils : solides a sections, plaques ouvertes
_six = six_pans      # celui de geo.py
# FINESSE < 1 : pieces au fond du logement du spoiler, de la baie de l'aileron ou contre le longeron, vues a moins de 3 % (refonte/ailes/mesures) : memes formes et memes cotes, moins de cotes aux cylindres, aretes sans chanfrein (leur arrondi est cuit dans le relief)
FINESSE = [1.0]
_rev, _tige, _bloc = revolution, tige, bloc
def _nf(n): return n if FINESSE[0] >= 1 or n < 7 else max(6, round(n * FINESSE[0]))
def revolution(profil, n=48, *a, **k): return _rev(profil, _nf(n), *a, **k)
def tige(z0, z1, r, n=16, fin="acier", ch=.03): return _tige(z0, z1, r, n, fin, ch) if FINESSE[0] >= 1 else _rev([(z0, 0), (z0, r), (z1, r), (z1, 0)], _nf(n), fin)
def bloc(contour, z0, z1, c=.06, fin="acier", bas=0.0, trous=(), fin_haut=None): return _bloc(contour, z0, z1, c, fin, bas, trous, fin_haut) if FINESSE[0] >= 1 else _bloc(contour, z0, z1, 0, fin, 0, trous)
def six_pans(plat, h, trou=0.0, fin="cadmium", z0=0.0, deux_faces=False, n_trou=12): return propre(_six(plat, h, trou, fin, z0, deux_faces, n_trou)) if FINESSE[0] >= 1 else extrusion([polaire(plat / math.sqrt(3), 60 * k) for k in range(6)], z0, z0 + h, fin=fin)      # sans les sommets inutilises
def sobre(f, fin=.72):
    FINESSE[0] = fin
    try: return f()
    finally: FINESSE[0] = 1.0


def plat(C):
    """triangule une boucle plane de l'espace ; rend les triangles et les coordonnees a plat"""
    C = np.asarray(C, float); q = C - C.mean(0); n = uni(np.cross(q, np.roll(q, -1, 0)).sum(0)); x = q[np.argmax((q ** 2).sum(1))]; x = uni(x - (x @ n) * n); P = np.stack([q @ x, q @ np.cross(n, x)], 1)
    return [tuple(t) for t in tessellate_polygon([[Vector((a, b, 0)) for a, b in P]])], P


def coulee(S, fin, ilots=None, fins=None, fin_bout=None, dec=0.0, bouts=True):
    """solide dont les sections (n, m, 3) sont des boucles fermees ; ilots : numero d'ilot d'UV de chaque cote de la boucle ; fins : une finition par cote"""
    S = np.asarray(S, float); n, m = S.shape[:2]; j2 = (np.arange(m) + 1) % m; L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(S, axis=0), axis=2).mean(1))]; P = np.concatenate([np.zeros((n, 1)), np.cumsum(np.linalg.norm(S[:, j2] - S, axis=2), axis=1)], 1); F, UV, M = [], [], []; il = ilots or [0] * m
    for i in range(n - 1):
        for j in range(m):
            k = int(j2[j]); d = dec + 300.0 * il[j]; F.append((i * m + j, i * m + k, (i + 1) * m + k, (i + 1) * m + j)); UV.append([(d + L[i], P[i, j]), (d + L[i], P[i, j + 1]), (d + L[i + 1], P[i + 1, j + 1]), (d + L[i + 1], P[i + 1, j])]); M.append(fins[j] if fins else fin)
    if bouts:
        for i, s in ((0, 1), (n - 1, -1)):
            t, q = plat(S[i])
            for a in t: a = a if s > 0 else a[::-1]; F.append(tuple(i * m + z for z in a)); UV.append([(dec - 60 + 25 * s + s * q[z][0], q[z][1]) for z in a]); M.append(fin_bout or fin)
    return Piece().ajoute(S.reshape(-1, 3), F, UV, M)


def disques(pts, dirs, r, h, fin, n=8, bombe=.7):
    """rivets et tetes affleurantes : petits disques bombes, sans dessous (objet a declarer ouvert)"""
    p = revolution([(-.012, r), (h * .45, r), (h, r * bombe), (h, 0)], n, fin, seuil=50); return garde_sens(somme([p.T(repere(q, d)) for q, d in zip(pts, dirs)]))


def libre(p): return garde_sens(p)      # coque ouverte : garde le sens donne


def boulon(d, l0, l1, fin="cadmium_jaune", tete=True, ecrou_=True, ht=None, n=8):
    """boulon le long de Z : tige de l0 a l1, tete six pans sous l0, ecrou au-dessus de l1"""
    h = ht or .55 * d * 1.2; p = tige(l0 - .01, l1 + .02, d / 2, n, fin, ch=.01)
    if tete: p = p + six_pans(1.6 * d, h, fin=fin, z0=0).T(tra(0, 0, l0) @ rot("X", 180))
    if ecrou_: p = p + six_pans(1.6 * d, h * 1.15, fin=fin, z0=l1) + tige(l1 + h, l1 + h * 1.5 + .05, d / 2, n, fin, ch=.02)
    return p


def hexa(plat, h, z0=0.0, fin="cadmium_jaune", bout=0.0):
    """tete ou ecrou six pans economique, pour les pieces peu visibles ; bout : longueur de tige qui depasse"""
    r = plat / math.sqrt(3); p = revolution([(z0, 0), (z0, r), (z0 + h, .93 * r), (z0 + h, 0)], 6, fin, seuil=20); return p + revolution([(z0 + h - .01, 0), (z0 + h - .01, .30 * plat), (z0 + h + bout, .27 * plat), (z0 + h + bout, 0)], 6, fin, seuil=50) if bout else p


def axe2(plat, h, l0, l1, fin="cadmium_jaune"):
    """tete sous l0 et ecrou sur l1, sans la tige (cachee)"""
    return hexa(plat, h, fin=fin).T(tra(0, 0, l0) @ rot("X", 180)) + hexa(plat, h * 1.1, l1, fin, .35 * h)


def crenele(d, z0, fin="cadmium_jaune"):
    """ecrou crenele : six pans et couronne a six creneaux, goupille en travers"""
    h = .5 * d
    if FINESSE[0] < 1: return six_pans(1.6 * d, h, fin=fin, z0=z0) + extrusion([polaire((.72, .72, .52)[k % 3] * d, 120 * (k // 3) + (-19, 19, 60)[k % 3]) for k in range(9)], z0 + h, z0 + h * 1.62, fin=fin) + tige(z0 + h, z0 + h * 1.95, .40 * d, 8, fin) + _rev([(-.85 * d, 0), (-.85 * d, .07 * d), (.85 * d, .07 * d), (.85 * d, 0)], 4, "inox").T(tra(0, 0, z0 + h * 1.35) @ rot("Y", 90))
    C = []
    for k in range(6):
        a = 60 * k; C += [polaire(.72 * d, a - 19), polaire(.72 * d, a + 19), polaire(.50 * d, a + 21), polaire(.50 * d, a + 39)]
    return six_pans(1.6 * d, h, fin=fin, z0=z0) + extrusion(C, z0 + h - .01, z0 + h * 1.62, fin=fin) + tige(z0 + h, z0 + h * 1.95, .40 * d, 8, fin, ch=.02) + tige(-.85 * d, .85 * d, .07 * d, 5, "inox").T(tra(0, 0, z0 + h * 1.35) @ rot("Y", 90) @ rot("Z", 0))


def anneau(profil, n, fin, a0=0.0, a1=360.0):
    """couronne de profil ferme [(z, r)], entiere ou partielle ; les bouts d'une couronne partielle sont fermes"""
    if a1 - a0 > 359.9: return revolution(profil, n, fin, ferme=True)
    t = np.radians(lin(a0, a1, _nf(n) + 1)); return coulee([[(r * math.cos(q), r * math.sin(q), z) for z, r in profil] for q in t], fin)


# ================================================================== 1. AILERON ET COMPENSATEUR
STATIONS = [0, .12, .24, .36, .48, .59, .69, .77, .84, .90, .95, 1]
_XS = lin(198.8, 241.4, 48)


def nappe_plans(f, st=STATIONS, pi="aileron_i", pe="aileron_e"):
    """f(x) -> (m, 2) points (a, y) de la section a l'abscisse x ; rend (n, m, 3) : chaque section est dans un plan oblique, des bouts a l'autre (memes plans que les voisins)"""
    tab = np.array([f(x) for x in _XS]); m = tab.shape[1]; R = np.empty((len(st), m, 3)); J = np.arange(m)
    for i, s in enumerate(st):
        x = np.full(m, 199.9 + 39.2 * s)
        for _ in range(6): k = np.clip(np.searchsorted(_XS, x) - 1, 0, len(_XS) - 2); w = ((x - _XS[k]) / (_XS[k + 1] - _XS[k]))[:, None]; q = tab[k, J] * (1 - w) + tab[k + 1, J] * w; xi, xe = x_plan(pi, q[:, 1], q[:, 0]), x_plan(pe, q[:, 1], q[:, 0]); x = xi + s * (xe - xi)
        R[i] = np.stack([x, q[:, 1], q[:, 0]], 1)
    return R


def _peau(x, a, f): a = np.asarray(a, float); return np.stack([a, f(np.full(len(a), float(x)), a)], 1)
JOINT, CREUX = .29, .15      # joint avant d'extrados : jour visible entre la levre et le bord avant de l'aileron, [M] DGA 1372 : .33 in de noir equivalent, tranche de la levre comprise (manque de lumiere integre en travers du trait, donc sans effet du flou) ; le nez est .15 in sous le dessus


def _cercles(x):
    """axe (a, y) de l'aileron ; levre d'extrados ; rayon ou l'extrados passe .036 in sous la levre ; angle du bord avant de l'extrados vu de l'axe (0 = avant, 90 = haut)"""
    O = G.axe_aileron(x)[[2, 1]]; L = float(G.AILERON_H(x)); r = math.hypot(L - O[0], float(y_haut(x, L)) - float(G.EP_LEVRE) - O[1]) - .036; return O, L, r, math.acos((L - JOINT - O[0]) / r)


def _arc(O, r, T): return O + np.asarray(r, float)[..., None] * np.stack([np.cos(T), np.sin(T)], -1)


def _nez(x):
    """nez arrondi centre sur l'axe, du pied du bord avant jusqu'a la droite tangente qui descend au bord avant bas : 17 points ; et l'abscisse du debut de l'intrados"""
    O, L, r, t = _cercles(x); S = G.section_aileron(x, 17, 2); b = S[24] - O; r1 = r - CREUX; A = _arc(O, np.full(15, r1), lin(t, math.atan2(b[1], b[0]) + math.acos(min(r1 / float(np.hypot(*b)), 1.0)), 15)); return np.concatenate([A, [(A[-1] + S[24]) / 2, S[24]]]), float(S[25, 0])
def th(x): return float(G.TAB_H(x))
def tb(x): return float(G.TAB_B(x))


def dessus(x, a0, n):
    """extrados de l'aileron, de a0 a son bord avant, .32 in derriere la levre : n + 6 points. Le dernier demi-pouce s'abaisse sous le niveau de la levre, sinon il la heurterait quand l'aileron monte de 2 a 6 deg ; bord avant arrondi"""
    O, L, r, t = _cercles(x); P = _peau(x, np.r_[lin(a0, L - .80, n), L - .62, L - .47], y_haut); k = np.hypot(*(P - O).T); k = np.where((P[:, 0] > L - 1.0) & (k > r), r / k, 1.0); q = np.radians([0, 30, 60, 90]); c = .045
    return np.concatenate([O + (P - O) * k[:, None], _arc(O, r - c * (1 - np.cos(q)), t + c * (1 - np.sin(q)) / r)])


def f_joint(x):
    """fond sombre du joint avant : bande qui s'arrete contre le bord avant de l'aileron, .10 in plus bas que lui, et remonte sous la levre, .12 in en avant de son bord : on ne voit plus la structure blanche entre les deux ; le nez, blanc, tourne dessous"""
    O, L, r, t = _cercles(x); h = r - CREUX + .045; T_ = lin(t - .012 / r, math.acos((L + .12 - O[0]) / h), 4); e = .03 / h; return np.concatenate([_arc(O, np.full(4, h), T_), _arc(O, [r + .020, r + .020, h - .025, h - .025], np.array([T_[3], T_[3] - e, T_[3] - e, T_[0]]))])


def f_droite(x):
    N, ab = _nez(x); bf = float(G.a_bf(x)); return np.concatenate([dessus(x, bf, 7), N, _peau(x, lin(ab, bf, 7), y_bas)])


def f_gauche(x):
    """aileron gauche, arrete a la ligne du compensateur : logement creux ou tourne le nez du compensateur"""
    N, ab = _nez(x); t0, t1 = th(x), tb(x); h, b = float(y_haut(x, t0)), float(y_bas(x, t1)); e = max(h - b - .30, .12)
    return np.concatenate([dessus(x, t0 + JOUR_TAB / 2, 6), N, _peau(x, lin(ab, t1 + .06, 6), y_bas), [(t1 + .062, b + .045), (t1 + .46, b + .075), (t0 + .34, b + e + .06), (t0 + JOUR_TAB / 2, h - .15)]])


JOUR_TAB = .060      # jour d'extrados entre l'aileron et le compensateur, le meme a toutes les stations [M] DGA 1372 : .067 in de noir equivalent


def f_tab(x):
    bf = float(G.a_bf(x)); t0, t1 = th(x), tb(x); h, b = float(y_haut(x, t0)), float(y_bas(x, t1)); return np.concatenate([_peau(x, lin(bf, t0 - JOUR_TAB / 2, 4), y_haut), [(t0 - .034, h - .16), (t1 - .115, b + .135)], _peau(x, lin(t1 - .235, bf, 4), y_bas)])


def sur(x, a, face="b", d=0.0):
    """point et normale de la peau"""
    P = np.array([G.uv(float(x), float(a), face)[0]]); return PEAU.point(P, d)[0], PEAU.normale(P)[0]


def ailerons():
    # bord avant et bas du nez en gris tres fonce : ce sont les fonds des deux joints, dessus et dessous [M] DGA 1372, XO, OE-EKZ ; le haut du nez reste blanc, comme sur l'aileron baisse de N2PD
    nez = [NOIR] * 2 + [PEINT] * 7 + [NOIR] * 10; R = []; S = nappe_plans(f_gauche); m = S.shape[1]; il = [0] * 11 + [1] * 17 + [2] * 6 + [3] * (m - 34)
    R.append(dict(p=lisse(coulee(S, PEINT, il, fins=[PEINT] * 10 + nez + [PEINT] * 5 + ["joint_noir"] * (m - 34)), 32), nom="AILERON_CORPS_G", os_="AILERON", libelle="Aileron gauche, nez arrondi centré sur la charnière, arrêté à la ligne du compensateur", ref="[M] plan d'usine, DGA 1372, N850BN", eclate=(0, 0, -14), atlas="Y", cote="g", niv=5))
    S = nappe_plans(f_droite); m = S.shape[1]; il = [0] * 12 + [1] * 17 + [2] * 7 + [3]
    R.append(dict(p=lisse(coulee(S, PEINT, il, fins=[PEINT] * 11 + nez + [PEINT] * 7), 32), nom="AILERON_CORPS_D", os_="AILERON", libelle="Aileron droit, d'une seule pièce, sans compensateur", ref="[M] plan d'usine, D-FBNV", eclate=(0, 0, -14), atlas="Y", cote="d", niv=5))
    R.append(dict(p=lisse(coulee(nappe_plans(f_joint), NOIR), 32), nom="AILERON_JOINT_NOIR", os_="AILERON_JOINT", libelle="Fond sombre du joint avant de l'aileron, entre la lèvre d'extrados et lui", ref="[M] DGA 1372", eclate=(0, 2, -7), atlas="X", densite=.5, niv=2))
    S = nappe_plans(f_tab); R.append(dict(p=lisse(coulee(S, PEINT, [0] * 3 + [1] * 3 + [2] * 3 + [3], fins=[PEINT] * 3 + [NOIR] * 3 + [PEINT] * 4), 32), nom="TAB_CORPS", os_="TAB", libelle="Compensateur de l'aileron gauche, sur toute l'envergure", ref="[M] plan d'usine, N694PB, DGA 1372", eclate=(0, 0, -20), atlas="Y", cote="g", niv=5))
    # charniere piano : fut noir et regulier au fond du jour, .05 in sous l'extrados d'un bout a l'autre (memes stations que les deux bords, sinon le trait changeait d'epaisseur), et sa broche qui depasse un peu aux deux bouts
    S = nappe_plans(lambda x: np.array([(th(x) + .026 * math.cos(q), float(y_haut(x, th(x))) - .076 + .026 * math.sin(q)) for q in np.radians(180 - 45 * np.arange(8))])); p = coulee(S, "noir_satin")
    for i, j in ((0, 1), (-1, -2)): o = S[i].mean(0); p = p + tige(-.04, .05, .018, 8, "acier_sombre", ch=.008).T(repere(o, uni(o - S[j].mean(0))))
    R.append(dict(p=lisse(p, 50), nom="TAB_CHARNIERE", os_="AILERON", libelle="Charnière piano du compensateur et sa broche", ref="[C] figure 7.4.4 B", eclate=(0, 2, -17), atlas="X", cote="g", niv=2))
    # fixations claires : trois groupes de trois devant la ligne, isolees sur le compensateur
    pas, d = 27 * MM, 16 * MM; D = [sur(x0 + k * pas, th(x0) + d, "h", .014 if x0 + k * pas > 238 else .002) for x0 in (203.9, 215.4, 237.4) for k in (-1, 0, 1)]; R.append(RB.dict_ruban("TOLE_AILERON_FIXATIONS", "AILERON", RB.pastille(D, "vis_peinte_4", .295 / MM), "vis_peinte_4", "Trois groupes de trois fixations peintes devant la charnière du compensateur", "[M] DGA 1372 ; peintes [M] N961PG", eclate=(0, 3, -14), cote="g", ouvert=1, niv=2))
    D = [sur(x0, th(x0) - 13 * MM, "h", .017 if x0 > 238 else .002) for x0 in (205.1, 216.5, 238.9)]; R.append(RB.dict_ruban("TOLE_TAB_FIXATIONS", "TAB", RB.pastille(D, "vis_peinte_4", .295 / MM), "vis_peinte_4", "Fixations isolées du compensateur, peintes", "[M] DGA 1372 ; peintes [M] N961PG", eclate=(0, 3, -20), cote="g", ouvert=1, niv=2))
    return R


# ================================================================== 2. COMMANDE DU COMPENSATEUR (aile gauche, sous l'aileron)
def uvb(P, face="b"): return np.array([G.uv(float(x), float(a), face)[0] for x, a in P])


GOUTTE = dict(x=203.10 + K.DX_TAB, a0=-174.92, a1=-177.31, w=62 * MM, h=30 * MM)      # carter : pointe devant, bouche ouverte derriere ; largeur et hauteur a la bouche [M]


CUVETTE = [(1.0, -.06), (.955, .32), (.80, .82), (.56, 1.0)]      # demi-section de la bouche : flancs inclines, fond plat de 35 mm [M] N2PD
def goutte(x0, a0, a1, w, h, ep=.055, n=9):
    """coque en goutte posee sous la peau, ouverte derriere ; l'interieur est noir. Le nez est assez rond pour que les deux tiges, a 10 mm de part et d'autre du milieu, sortent de la peau sans toucher son bord a -14 deg"""
    S = []; C = CUVETTE + [(-u, v) for u, v in CUVETTE[::-1]]; k = len(C)
    for t in lin(0, 1, n):
        a = a0 + (a1 - a0) * t; f = math.sin(min(t / .92, 1) * math.pi / 2) ** .40 if t > 0 else 0.0; f = max(f, .12); g = max(math.sin(min(t / 1.0, 1) * math.pi / 2) ** .95, .05); o, nr = sur(x0, a); xd = uni(V3(1, 0, 0) - nr[0] * nr); av = V3(0, 0, .19 * t ** 6); s = lambda W, H: [o + xd * W * u + nr * H * v + av * (1 - max(v, 0.0) ** 1.5) for u, v in C]
        S.append(s(w / 2 * f, h * g) + s(max(w / 2 * f - ep, .02), max(h * g - ep, .012))[::-1])
    return coulee(S, PEINT, [0] * (k - 1) + [1] + [2] * (k - 1) + [1], fins=[PEINT] * (k - 1) + [PEINT] + ["fond_vis"] * (k - 1) + [PEINT])


def tige_tab(i):
    """tige du compensateur dans son repere : Z du boulon vers le verin. Chape a deux oreilles, bout filete (nu sous le bord avant du compensateur, qui descend jusque-la a +14 deg), contre-ecrou, ridoir six pans, contre-ecrou, tube"""
    M = K._repere_tige(K.BOULONS[i], K.GUIDES[i], K.DIR_TAB); e = .075; o = somme([bloc(enveloppe([(0, 0, .205), (.46, 0, .140)], 12), z - e / 2, z + e / 2, .014, "acier_usine", bas=.014).T(rot("Y", -90)) for z in (-.150, .150)])
    p = o + bloc(rect(.39, .28, .06), .44, .61, .03, "acier_usine", bas=.03) + tige(.56, 1.95, .072, 10, "acier_usine", ch=.01) + six_pans(.29, .09, fin="cadmium_jaune", z0=.92, deux_faces=True) + six_pans(.33, .56, fin="acier_usine", z0=1.03, deux_faces=True) + six_pans(.29, .09, fin="cadmium_jaune", z0=1.61, deux_faces=True) + revolution([(1.72, 0), (1.72, .100), (1.95, .112), (3.85, .112), (3.85, 0)], 12, "alu_brut"); return p.T(M)


def compensateur():
    R = []; EC = (0, -9, -10); C = [(202.0, -164.4), (207.3, -164.4), (206.9, -170.3), (201.6, -170.3)]; c = T.arrondi(T.direct(uvb(C)), .28, .1); cmt = dict(cote="g")
    R.append(dict(p=T.moulure(PEAU, c, [(.030, .003), (-.004, .003)], NOIR, boucle=False, bord=(1.0, 1.5)), nom="AILERON_TRAPPE_JOINT", os_="AILERON", libelle="Trait sombre autour de la trappe du vérin", ref="[M] XO, N850BN", eclate=(0, -6, -12), atlas="Y", ouvert=1, niv=1, **cmt))
    R.append(dict(p=T.tole("AILERON_TRAPPE", PEAU, c, d0=-.01, d1=.018, biseau=.010, fin=PEINT, fin_chant=NOIR, maille=(2.0, 3.0), dos=False), nom="AILERON_TRAPPE", os_="AILERON", libelle="Trappe du vérin du compensateur", ref="[M] N850BN, N101NX", eclate=(0, -7, -12), atlas="Y", ouvert=1, niv=2, **cmt))
    vs = [(206.9, -164.75), (206.80, -166.95), (206.60, -169.65), (204.25, -169.95), (202.05, -169.85), (202.14, -167.1), (202.3, -164.75), (204.6, -164.72)]; v = RB.tete_croix(.30, BRONZE, .012, 11); R.append(dict(p=libre(T.seme(v, T.reperes(PEAU, uvb(vs), .016, sens=(.6, .8)))), nom="AILERON_TRAPPE_VIS", os_="AILERON", libelle="Huit vis de la trappe", ref="[M] N850BN", eclate=(0, -8.5, -12), atlas="Y", ouvert=1, niv=1, **cmt))
    # carter : semelle a trois vis et coque en goutte a bouche ouverte
    dx = K.DX_TAB; A3 = [(203.12 + dx, -174.36), (204.86 + dx, -176.66), (201.80 + dx, -176.52)]; q = enveloppe([(-x, a, r) for (x, a), r in zip(A3, (.30, .30, .22))] + [(-202.02 - dx, -177.20, .18), (-204.18 - dx, -177.16, .18)], 12); q = uvb([(-u, a) for u, a in q]); s = T.tole("AILERON_CARTER_SEMELLE", PEAU, q, d0=-.01, d1=.036, biseau=.014, fin=PEINT, maille=(2.0, 3.0), dos=False)
    R.append(dict(p=s, nom="AILERON_CARTER_SEMELLE", os_="AILERON", libelle="Semelle du carter des biellettes", ref="[M] N850BN, XO", eclate=(0, -6, -14), atlas="Y", ouvert=1, niv=2, **cmt)); R.append(dict(p=lisse(goutte(GOUTTE["x"], GOUTTE["a0"], GOUTTE["a1"], GOUTTE["w"], GOUTTE["h"]), 40), nom="AILERON_CARTER", os_="AILERON", libelle="Carter en goutte des biellettes du compensateur, bouche ouverte vers l'arrière", ref="[M] N850BN, XO, N2PD", eclate=(0, -6, -14), atlas="Y", niv=3, **cmt))
    R.append(dict(p=libre(T.seme(v, T.reperes(PEAU, uvb(A3), .034, sens=(.3, .9)))), nom="AILERON_CARTER_VIS", os_="AILERON", libelle="Trois vis du carter", ref="[M] N850BN", eclate=(0, -8, -14), atlas="Y", ouvert=1, niv=1, **cmt))
    # trou a cinq cotes de la peau, cache par le carter : fond noir
    t = uvb([(x + dx, a) for x, a in ((203.72, -175.65), (203.90, -177.20), (203.0, -177.21), (202.30, -176.90), (202.62, -175.85))]); t = T.arrondi(T.direct(t), .10, .1); R.append(dict(p=T.tole("AILERON_PASSAGE", PEAU, t, d0=.0, d1=.044, biseau=.006, fin="fond_vis", maille=(9, 9), bord=(9, 9), dos=False), nom="AILERON_PASSAGE", os_="AILERON", libelle="Passage à cinq côtés des biellettes dans la peau de l'aileron", ref="[M] usine 2014", eclate=(0, 0, -14), atlas="X", ouvert=1, niv=1, densite=.6, **cmt))
    # guignol : auge blanche, deux parois ecartees de 20 mm, fermee en rond derriere, ouverte devant et dessous
    x0, l, e = 203.035 + dx, .43, .07; a1 = float(G.a_bf(x0)) + .54; av = [-177.80, -177.98, -178.13, -178.15, -178.26, -178.45, -179.1]; dem = lambda k: [(k * math.cos(z), a1 + l * .95 - k * .95 * math.sin(z)) for z in np.radians(lin(0, 180, 9))]; ext = [(l, q) for q in av] + dem(l) + [(-l, q) for q in av[::-1]]; it = [(l - e, q) for q in av] + dem(l - e) + [(-l + e, q) for q in av[::-1]]; S = []
    haut = lambda a: float(np.interp(-a, [177.80, 177.98, 178.13, 178.15, 178.26, 178.45, -a1], [2.0, 4.0, 7.0, 17.5, 21.8, 23.6, 3.6]))      # bord avant en biais : le boulon est a l'angle avant bas, la biellette passe devant [M] usine 2014
    for E_, I_ in zip(ext, it): S.append([o + n * h for o, n, h in [(*sur(x0 + dx, a), h) for dx, a, h in ((*E_, -.03), (*E_, haut(E_[1]) * MM), (*I_, haut(I_[1]) * MM), (*I_, -.03))]])      # sections de la paroi, d'un bout a l'autre du U : la tranche suit le bord avant en biais
    R.append(dict(p=coulee(S, BLANC), nom="TAB_GUIGNOL", os_="TAB", libelle="Guignol du compensateur : auge blanche à deux parois", ref="[M] usine 2014", eclate=(0, -5, -20), atlas="X", niv=3, **cmt)); p = Piece()
    for i in (0, 1): p = p + boulon(.19, -.20, .20, "or_verin", ht=.11).T(repere(K.BOULONS[i], K.DIR_TAB if i else -K.DIR_TAB, (0, 0, 1)))
    R.append(dict(p=p, nom="TAB_BOULONS", os_="TAB", libelle="Deux boulons jaune d'or des biellettes", ref="[M] usine 2014", eclate=(0, -7, -20), atlas="X", niv=2, **cmt))
    for i in (0, 1): R.append(dict(p=tige_tab(i), nom="TAB_BIELLETTE_%d" % (i + 1), os_="TAB_TIGE_%d" % (i + 1), libelle="Biellette du compensateur, avec son ridoir et ses contre-écrous", ref="[C] figure 7.4.4 B", eclate=(0, -5, -17), atlas="X", niv=2, **cmt))
    # verin dans l'aileron : boitier etage sur une equerre a goussets, fourreaux des deux tiges
    o, n = sur(203.1 + dx, -169.35); z = -n; f = V3(0, 0, 1); f = uni(f - (f @ z) * z); M = base(o, uni(np.cross(f, z)), f, z); c = lambda x, y, zz, fin="gris_boitier", ch=.05: bloc([(x[0], y[0]), (x[1], y[0]), (x[1], y[1]), (x[0], y[1])], zz[0], zz[1], ch, fin, bas=ch)
    p = c((-1.0, 1.0), (-.2, 1.5), (.38, 1.95)) + c((-.85, .85), (1.45, 1.95), (.45, 1.75)) + c((-.62, .62), (1.9, 2.75), (.5, 1.45)) + c((-1.25, 1.25), (-.32, -.18), (.12, 2.05), "alu_brut", .02) + c((-1.35, 1.35), (-.32, 2.2), (.10, .19), "alu_brut", .03)
    for s in (-1.18, 1.18): p = p + extrusion([(-.25, .15), (2.05, .15), (2.05, .24), (-.25, 1.98)], s - .035, s + .035, [cercle(.62, .72, .34, 14)], "alu_brut").T(np.array([[0, 0, 1, 0], [1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1.0]]))
    p = p.T(M)
    for i in (0, 1): d = uni(K.BOULONS[i] - K.GUIDES[i]); p = p + revolution([(-.15, 0), (-.15, .27), (.45, .27), (.75, .175), (5.55, .175), (5.55, .13), (5.35, 0)], 12, "acier_usine").T(repere(K.GUIDES[i], d))
    R.append(dict(p=p, nom="TAB_VERIN", os_="AILERON", libelle="Vérin électrique du compensateur, sur son équerre (dans l'aileron)", ref="[C] figure 7.4.4 B", eclate=(0, -14, -10), atlas="X", niv=2, densite=.7, **cmt)); return R


# ================================================================== 3. BANDE PLIEE DE L'AILERON DROIT ET MECHES
def bande_droite():
    b = G.BANDE_D; x0, x1 = b["x"]; c = b["corde"]; pl = math.radians(b["pli"]); ep = .045; S = []
    prof = [(-.42, .0), (.0, .0), (.42 * c, .07), (.80 * c, .15), (.95 * c, .27), (c, .46)]      # (distance derriere le bord de fuite, retrait de chaque bout)
    st = lin(0, 1, 8); G0 = np.empty((8, 6, 3)); G1 = np.empty((8, 6, 3))
    for i, s in enumerate(st):
        for j, (d, r) in enumerate(prof):
            x = x0 + r + (x1 - x0 - 2 * r) * s; bf = float(G.a_bf(x)); yb = float(y_bas(x, bf + .4)), float(y_bas(x, bf)); t = uni(V3(0, yb[1] - yb[0], -.4)); n = V3(0, -t[2] * -1, 0); n = uni(np.cross(V3(1, 0, 0), t)); n = n if n[1] < 0 else -n; o = V3(x, yb[1], bf)
            if d <= 0: P = V3(x, float(y_bas(x, bf - d)), bf - d) + n * .004
            else: P = o + n * .004 + d * (math.cos(pl) * t + math.sin(pl) * n)
            G0[i, j], G1[i, j] = P, P + n * ep
    S = [list(G0[i]) + list(G1[i][::-1]) for i in range(8)]; p = coulee(S, PEINT, [0] * 5 + [1] + [2] * 5 + [1]); R = [dict(p=p, nom="AILERON_BANDE", os_="AILERON", libelle="Petite bande fixe pliée, au bord de fuite de l'aileron droit", ref="[M] D-FBNV", eclate=(0, -2, -18), atlas="Y", cote="d", niv=3)]
    P, D = [], []
    for x in lin(x0 + .5, x1 - .5, 7): bf = float(G.a_bf(x)); o, n = sur(x, bf + .21); P.append(o + n * .05); D.append(n)
    R.append(dict(p=lisse(disques(P, D, .085, .028, "vis_peinte", 8), 40), nom="AILERON_BANDE_RIVETS", os_="AILERON", libelle="Sept rivets de la bande", ref="[M] D-FBNV", eclate=(0, -3.5, -18), atlas="Y", cote="d", ouvert=1, niv=1)); return R


def meches():
    m = G.MECHES["aileron"]; R = []; print("   meche", m)
    x, a = 227.5, -178.40
    for cote, os_, nom, l in (("g", "TAB", "TAB_MECHE", "Mèche d'électricité statique, sur le compensateur"), ("d", "AILERON", "AILERON_MECHE_D", "Mèche d'électricité statique de l'aileron droit")):
        bf = float(G.a_bf(x)); o, n = sur(x, bf + .42); t = V3(0, 0, -1); t = uni(t - (t @ n) * n); M = base(o, t, np.cross(n, t), n); d = uni(math.cos(math.radians(25)) * t + math.sin(math.radians(25)) * n); p = bloc(rect(.62, .30, .13), -.012, .035, .012, PEINT).T(M @ tra(-.02, 0, 0)); o1 = o + n * .10 - t * .12; p = p + bloc(rect(.34, .17, .05), .02, .15, .03, PEINT).T(M @ tra(-.06, 0, 0))
        L = 165 * MM; p = p + revolution([(0, 0), (0, .070), (.05, .085), (1.30, .080), (1.42, .045), (L - .55, .036), (L - .52, .052), (L - .04, .050), (L, .030), (L, 0)], 8, "meche_noire", fins=["meche_noire"] * 5 + ["jaune_vif"] * 4).T(repere(o1, d)); R.append(dict(p=p, nom=nom, os_=os_, libelle=l, ref="[M] D-FBNV, N2PD", eclate=(0, -1, -24), atlas="Y", cote=cote, niv=3))
    return R


# ================================================================== 4. SPOILER : plaque, caisson, ferrures (groupe SPOILER, repos leve de 2,4 deg)
R15 = G.tourne_spoiler(G.SPOILER_REPOS); JEU = 1.5 * MM
AV, AR = (lambda x: float(G.SPOILER_AV(x))), (lambda x: float(G.SPOILER_AR(x)))


def rep_spoiler(x, leve=True):
    """repere d'une ferrure du spoiler : origine sur l'axe, X vers l'arriere le long de la plaque, Y vers l'exterieur de la peau, Z vers le bout d'aile"""
    z = K.AXE_SPOILER; t = V3(0, float(y_haut(x, AR(x)) - y_haut(x, AV(x))), AR(x) - AV(x)); t = uni(t - (t @ z) * z); M = base(K._axs(x), t, np.cross(z, t), z); return R15 @ M if leve else M


MF, MA = rep_spoiler(G.X_SPOILER_COMMANDE), rep_spoiler(G.X_SPOILER_APPUI); Q_F = G.applique(np.linalg.inv(MF), K.Q_H) * 25.4      # boulon de la biellette dans le repere de la ferrure (mm)


def peau_leve(x, c, d):
    """point du spoiler leve : c mm derriere son bord avant, d mm sous sa face ; x, c, d : tableaux de meme longueur"""
    x, c, d = np.broadcast_arrays(np.asarray(x, float), np.asarray(c, float), np.asarray(d, float)); P = np.stack([-x, np.asarray(G.SPOILER_AV(x)) - JEU - c * MM], 1); Q = np.array([G.uv(float(u), float(a), "h")[0] for u, a in zip(x, P[:, 1])]); return G.applique(R15, PEAU.point(Q, -d * MM))


CORDE_SP = 79.0      # corde de la plaque (mm)
def bande_sp(X, prof): return np.array([peau_leve(np.full(len(p), x), [q[0] for q in p], [q[1] for q in p]) for x, p in zip(X, prof)])


def feraille(M, contour, z0, z1, fin=BLANC, c=.02, trous=()):
    """plaque d'une ferrure : contour en mm dans le repere M, de z0 a z1 mm"""
    return bloc(ech(contour), z0 * MM, z1 * MM, c, fin, bas=c, trous=[ech(t) for t in trous]).T(M)


# profils des bras (mm, repere de la ferrure : la face de la plaque y est a 18,2 mm au-dessus de l'axe, son dessous a 16,3) : a 58 deg le coin de la peau vient a 31 mm de l'axe, sous lui ; le col passe donc dessous
JOUE = [(-7.2, 1.5), (-6.4, -4.5), (-2.0, -8.8), (6.0, -12.0), (18, -14.8), (30, -17.4), (Q_F[0] - 3, Q_F[1] - 8.4), (Q_F[0] + 5.5, Q_F[1] - 6.8), (62, -4.5), (103, 10.6), (104, 14.6), (24.2, 14.6), (23.6, 8.0), (22.4, .6), (19.4, -4.2), (14.0, -5.6), (9.6, -3.0), (7.4, 1.8), (3.6, 6.6), (-2.6, 7.0)]
GRIFFE = [(-7.2, 1.2), (-6.8, -3.2), (-2.6, -7.2), (6, -9.2), (13, -12.4), (20, -15.8), (27, -17.6), (33, -17.0), (37.4, -13.6), (40.2, -7.0), (43.6, 1.0), (50, 6.6), (64, 10.2), (67.5, 12.2), (67.5, 16.9), (37.0, 16.9), (36.0, 8.0), (35.2, -2.5), (33.6, -10.0), (31.4, -12.8), (28.0, -13.7), (23.5, -12.4), (18.5, -9.0), (13.5, -5.6), (9.4, -3.0), (7.4, 1.8), (3.6, 6.6), (-2.6, 7.0)]


def spoiler():
    R = []; e = G.ENCOCHE_SPOILER; x0, x1 = G.X_SPOILER[0] + JEU, G.X_SPOILER[1] - JEU; xf = G.X_SPOILER_COMMANDE; EC = (0, 9, -4); xc = G.X_CLOISON_SPOILER
    X = [x0, 153, 158, 163, 168, 173.5, 179, 184, 189, 193, x1]; p = coulee(bande_sp(X, [[(0, 0), (CORDE_SP / 3, 0), (CORDE_SP * 2 / 3, 0), (CORDE_SP, 0), (CORDE_SP, 2), (0, 2)]] * len(X)), PEINT, [0, 0, 0, 1, 2, 1], fins=[PEINT] * 4 + [INT, PEINT])      # tranche et dessous clairs, spoiler leve [M] N2PD ; le trait sombre du neutre [M] DGA 1372 vient de SPOILER_JOINT_NOIR
    B = lambda d: [(37, 1.2), (43.2, min(11.6, d - 1.4)), (45, d), (76.2, d), (77.8, min(11.6, d - 1.4)), (78.4, 1.2)]; d1 = 20.0 * MM      # le caisson s'arrete franc contre la ferrure
    for X, D in (([x0 + .02, 153, xf - d1], [13] * 3), ([xf + d1, 168, 174, 180, 187, x1 - .02], [13] * 6)): p = p + coulee(bande_sp(X, [B(d) for d in D]), INT, [0, 1, 1, 1, 0, 2], dec=1600)
    p = p + coulee(bande_sp([xf - d1 - .27, xf + d1 + .27], [[(74.4, 1.2), (74.4, 12.9), (76.1, 12.9), (77.7, 11.5), (78.3, 1.2)]] * 2), INT, dec=1900)      # la paroi arriere du caisson passe sans coupure derriere la ferrure [M] N2PD
    p = p + coulee(bande_sp([xc - 1.12, xc + 1.12], [[(47, 12.6), (74.6, 12.6), (74.0, 14.1), (47.6, 14.1)]] * 2), "caoutchouc_noir", dec=1950)      # patin noir de 57 mm sous le caisson, au droit de la nervure : tache sombre [M] N2PD, nature [E]
    R.append(dict(p=lisse(p, 30), nom="SPOILER_PLAQUE", os_="SPOILER", libelle="Plaque du spoiler, raidie par un caisson sous sa moitié arrière", ref="[M] N2PD, DGA 1372 ; [C] figure 7.4.2 C", eclate=EC, atlas="Y", niv=5))
    # joint sombre entre la plaque et le bord du logement, derriere elle et le long de ses deux bouts : au neutre il fait le trait noir de la photo DGA 1372 ; il s'enfonce dans le logement quand le spoiler se leve, dont la tranche et le dessous sont clairs sur N2PD
    j = coulee(bande_sp(np.r_[x0 + .02, X[1:-1], x1 - .02], [[(79.10, .3), (79.36, .3), (79.36, 5.4), (79.10, 5.4)]] * len(X)), NOIR)
    for a, b in ((x0 - .032, x0 - .016), (x1 + .016, x1 + .032)): j = j + coulee(bande_sp([a, b], [[(26.0, .3), (79.0, .3), (79.0, 5.4), (26.0, 1.6)]] * 2), NOIR)
    R.append(dict(p=lisse(j, 30), nom="SPOILER_JOINT_NOIR", os_="SPOILER_JOINT", libelle="Joint sombre derrière la plaque du spoiler, au ras du logement", ref="[M] DGA 1372", eclate=(0, 6, -5), atlas="X", densite=.5, niv=2))
    # languette claire dans l'encoche : dessus de la ferrure, biseautee dessous ; 5,8 mm de jeu devant et 4,6 dehors, presque rien dedans : le trait noir en L de la photo DGA 1372
    g, d = xf - e["l"] / 2 + .015, xf + e["l"] / 2 - 4.6 * MM; f = -(e["avant"] / MM - 1.0); L = [(f, .0), (-.5, .0), (1.2, .4), (1.2, 2.2), (f + 4.6, 2.2), (f + 2.0, 1.9), (f, .7)]; R.append(dict(p=coulee(bande_sp([g, xf, d], [L] * 3), "vis_peinte"), nom="SPOILER_LANGUETTE", os_="SPOILER", libelle="Languette claire de la ferrure, dans l'encoche du logement", ref="[M] DGA 1372", eclate=EC, atlas="Y", niv=3))
    # ferrure commandee : semelle et deux joues, dont les oreilles portent la charniere ; derriere la biellette une paroi en pente les ferme : c'est le rectangle blanc vu de derriere, spoiler leve [M] N2PD, [C] figure 7.4.2 C. Les quatre vis noyees de la semelle restent cachees dedans
    p = feraille(MF, [(22.5, 13.3), (105, 13.3), (105, 16.9), (22.5, 16.9)], -17.2, 19.6, BLANC) + feraille(MF, [(26, -7.0), (32, -8.6), (36, 13.8), (27, 13.8)], -10.8, 10.8, BLANC) + feraille(MF, [(61.5, -3.2), (102, 11.4), (102, 13.8), (96, 13.8), (60.5, 0.6)], -10.8, 10.8, BLANC)
    for a, b in ((-16.9, -10.5), (10.5, 19.3)): p = p + feraille(MF, epure(adouci(JOUE, 1.6, 40), .12), a, b, GRIS, .03)      # joues gris sombre [M] N2PD : trois fois plus sombres que le logement
    R.append(dict(p=lisse(p, 30), nom="SPOILER_FERRURE", os_="SPOILER", libelle="Ferrure commandée du spoiler : semelle et chape à deux joues", ref="[M] N2PD ; [C] figure 7.4.2 C", eclate=(0, 5, -2), atlas="X", niv=3)); p = Piece()
    for a, b in ((-11.0, -7.0), (7.0, 11.0)): p = p + feraille(MA, epure(adouci(GRIFFE, 1.6, 40), .12), a, b, GRIS, .02)      # gris sombre, pattes claires [M] N2PD
    oreille = lambda b: [(33.0, 16.9), (33.4, b + 1.4), (35.6, b), (39.5, b + 2.0), (58, 12.8), (58, 16.9)]      # patte dont la pointe pend sous le bord avant de la plaque [M] N2PD
    for s in (1, -1): p = p + coulee([[(x * MM, y * MM, s * z * MM) for x, y in oreille(b)][::s] for z, b in ((10.6, 6.6), (17.5, 3.0), (24.0, 6.8))], BLANC).T(MA)
    p = p + feraille(MA, [(42, 9.0), (62, 11.6), (62, 16.9), (42, 16.9)], -7.3, 7.3, BLANC); R.append(dict(p=lisse(p, 30), nom="SPOILER_APPUI", os_="SPOILER", libelle="Charnière simple du spoiler : ferrure en oméga à deux âmes en col de cygne", ref="[M] N2PD ; [E] col de cygne", eclate=(0, 5, -2), atlas="X", niv=3))
    # boulons : axe des deux charnieres, boulon de la biellette avec sa rotule
    q = lambda M, d, a, b, x=0.0, y=0.0: boulon(d * MM, a * MM, b * MM).T(M @ tra(x * MM, y * MM, 0)); p = q(MF, 6.4, -16.9, 19.3) + q(MA, 6.4, -11.0, 11.0) + q(MF, 6.4, -16.9, 19.3, Q_F[0], Q_F[1]) + revolution([(-6.5 * MM, 3 * MM), (-6.5 * MM, 4.6 * MM), (-3 * MM, 6.2 * MM), (3 * MM, 6.2 * MM), (6.5 * MM, 4.6 * MM), (6.5 * MM, 3 * MM)], 12, "acier_poli", ferme=True, seuil=60).T(MF @ tra(Q_F[0] * MM, Q_F[1] * MM, 0))
    for z in (-17.5, 17.5): p = p + hexa(7 * MM, 3.4 * MM, bout=2 * MM).T(MA @ tra(50 * MM, 9.2 * MM, z * MM) @ rot("X", 90))      # une vis par patte de la charniere simple
    R.append(dict(p=p, nom="SPOILER_BOULONS", os_="SPOILER", libelle="Boulons des ferrures du spoiler", ref="[C] figure 7.4.2 C", eclate=(0, 5, -2), atlas="X", niv=2)); return R


# ================================================================== 5. LOGEMENT DU SPOILER : chapes fixes, nervure, panneau embouti
def prof_fond(x): b = float(G.LEVRE_B(x)); return .22 * float(y_haut(x, b) - y_bas(x, b)) - .079 - .062      # dessus du panneau du logement du volet (module peau), moins un jeu


def logement_spoiler():
    R = []; p = Piece(); b = Piece()
    for x, l in ((G.X_SPOILER_COMMANDE, 9.3), (G.X_SPOILER_APPUI, 6.8)):      # chape fixe : semelle sur le longeron, bras, oeil sur l'axe
        o = K._axs(x); z = K.AXE_SPOILER; ar = V3(0, 0, -1); ar = uni(ar - (ar @ z) * z); M = base(o, ar, np.cross(z, ar), z); f = (o[2] - float(G.LONGERON_AR(o[0]))) * 25.4; f = f + 1.0      # f < 0 : distance (mm) de l'axe au longeron, vers l'avant
        p = p + feraille(M, enveloppe([(0, 0, 7.2), (f + 5, -2, 4), (f + 5, -26, 4)], 16), -4.5, 4.5, GRIS, .04) + feraille(M, cercle(0, 0, 7.2, 16), -l, l, GRIS, .02) + feraille(M, [(f, 3), (f, -37), (f + 4, -37), (f + 4, 3)], -21, 21, GRIS, .02)
        for u, v in ((-15, -4), (15, -4), (-15, -30), (15, -30)): b = b + hexa(9 * MM, 4.5 * MM, bout=3 * MM).T(M @ tra((f + 3.9) * MM, v * MM, u * MM) @ rot("Y", 90))
    R.append(dict(p=lisse(p, 30), nom="COMMANDE_CHAPES", os_="AILE", libelle="Deux supports fixes de la charnière du spoiler, sur le longeron arrière", ref="[E] ; places [M] N2PD", eclate=(0, 0, 4), atlas="X", niv=2)); R.append(dict(p=b, nom="COMMANDE_CHAPES_VIS", os_="AILE", libelle="Boulons des supports de charnière", ref="[E]", eclate=(0, 0, 2), atlas="X", niv=1))
    # nervure en travers, a mi-longueur : haute devant l'ouverture, basse sous la plaque ; grise comme tout le logement [M] N2PD
    x = G.X_CLOISON_SPOILER; av, ar = AV(x), AR(x); al = float(G.LONGERON_AR(x)) - .06; H = lambda a, d: (a, float(y_haut(x, a)) - d); C = [H(al - .06, .95), H(al - .06, .235), H(al - .93, .235), H(al - .97, .15), H(av + .22, .15), H(av + .16, .62), H(ar + .45, .62), H(ar + .45, prof_fond(x) + .02), H(av + .42, prof_fond(x) + .02), H(av + .42, 2.3), H(al, 3.1)]; M = base(V3(x, 0, 0), (0, 0, 1), (0, 1, 0), (-1, 0, 0))
    q = extrusion(C, -.03, .03, [cercle((al + av) / 2 + .2, float(y_haut(x, al)) - 1.51, .55, 14)], GRIS).T(M) + somme([bloc(rect(.42, w, .03), 0, .05, .012, GRIS).T(M @ base(V3(a, y, 0), (0, 0, 1), (math.cos(t), math.sin(t), 0), (math.sin(t), -math.cos(t), 0)) @ tra(.19, 0, 0)) for a, y, w, t in ((((av + .16) + (ar + .45)) / 2, float(y_haut(x, (av + ar) / 2)) - .67, 2.4, math.atan2(float(y_haut(x, av) - y_haut(x, ar)), av - ar)),)])
    R.append(dict(p=q, nom="COMMANDE_CLOISON", os_="AILE", libelle="Nervure en travers du logement du spoiler", ref="[M] N101NX, N2PD", eclate=(0, 2, 2), atlas="X", niv=2))
    # panneau du fond embouti : deux moulures dans le sens de l'envergure, deux rangees de rivets
    p = Piece(); P, D = [], []; F = [0, .20, .27, .37, .44, .58, .65, .75, .82, 1]; Hm = [0, 0, .10, .10, 0, 0, .10, .10, 0, 0]
    for xa, xb, ba, bb in ((148.54, 157.36, 0, 1), (160.36, 171.85, 1, 0), (171.95, 185.43, 0, 1), (187.04, 196.44, 1, 0)):      # ba, bb : 1 = bord d'une ouverture, oblique comme la ferrure et comme l'echancrure du panneau (module peau)
        S = []
        for x, k in ((xa, ba), ((xa + xb) / 2, (ba + bb) / 2), (xb, bb)):
            a = AV(x) + .26 + (AR(x) - .32 - AV(x) - .26) * np.array(F); X = x + .06 * k * (a[0] - a); y = y_haut(X, a) - prof_fond(x); S.append(np.concatenate([np.stack([X, y + np.array(Hm), a], 1), np.stack([X, y + np.array(Hm) - .036, a + np.array([.036] + [0] * 9)], 1)[::-1], [(x, float(y_haut(x, AV(x))) - .37, a[0] + .036), (x, float(y_haut(x, AV(x))) - .37, a[0])]]))      # bord avant releve : il ferme le jour sous la levre, le fond du logement se voit gris et non noir [M] N2PD
        p = p + coulee(S, GRIS)
        for k, x in enumerate(np.arange(xa + .55, xb - .3, 1.38)): x = float(x); f = (.055, .145)[k % 2]; a = AV(x) + .26 + (AR(x) - .32 - AV(x) - .26) * f; P.append(V3(x, float(y_haut(x, a)) - prof_fond(x), a)); f = (.91, .95)[k % 2]; a = AV(x) + .26 + (AR(x) - .32 - AV(x) - .26) * f; P.append(V3(x, float(y_haut(x, a)) - prof_fond(x), a))
    R.append(dict(p=lisse(p, 50), nom="COMMANDE_FOND", os_="AILE", libelle="Fond embouti du logement du spoiler", ref="[M] N101NX", eclate=(0, 3, 1), atlas="X", niv=2)); r = garde_sens(revolution([(-.004, .084), (.024, 0)], 6, "alu_brut", seuil=80)); R.append(dict(p=libre(somme([r.T(repere(q, (0, 1, .2))) for q in P])), nom="COMMANDE_FOND_RIVETS", os_="AILE", libelle="Deux rangées de rivets du fond", ref="[M] N101NX", eclate=(0, 3, 1), atlas="X", ouvert=1, niv=1)); return R


# ================================================================== 6. COMMANDE DU SPOILER (repere de la commande : X = u, Y = v, Z vers l'avant ; mm, z derriere l'ame)
MC = K.M_CMD; PU, PV = K.P_RENVOI; REN, TAM = K.C0["renvoi"], K.C0["tambour"]
PATTES = dict(A=(74.3, -1.0), B=(107.6, 48.6), C=(59.3, 47.0), D=(-63.0, 23.3))
arc = lambda cx, cy, r, a0, a1, n: cercle(cx, cy, r, n, a0, a1)
CONTOUR_JOUE = arc(-63, 23.3, 8.6, 101, 245, 5) + [(-24, -7)] + arc(0, 0, 17, 215, 318, 4) + [(30, -9.6), (60, -9.4)] + arc(74.3, -1, 8.6, 262, 300, 2) + [(87, -5)] + arc(101, 2, 15.6, 222, 390, 8) + [(107.2, 20), (107.6, 34)] + arc(107.6, 48.6, 8.6, -48, 110, 6) + [(90, 52.4), (76, 51.4)] + arc(59.3, 47, 8.6, 48, 102, 3)


def cm(contour, z1, z2, c=.03, fin=BLANC, trous=(), bas=None, fin_haut=None): return bloc(ech(contour), -z2 * MM, -z1 * MM, c, fin, bas=c if bas is None else bas, trous=[ech(t) for t in trous], fin_haut=fin_haut)
def tr(u, v, z=0.0): return tra(u * MM, v * MM, -z * MM)
def rv(profil, n, fin, **k): return revolution([(-z * MM, r * MM) for z, r in profil][::-1], n, fin, **k)      # profil (z vers l'arriere, rayon) en mm
def tourne2(P, deg, c=(0, 0)): s, k = math.sin(deg * RAD), math.cos(deg * RAD); return [(c[0] + a * k - b * s, c[1] + a * s + b * k) for a, b in P]


def epure(C, tol=.2):
    """contour ferme sans ses points alignes (a tol mm pres), qui troublent la triangulation"""
    C = [np.asarray(q, float) for q in C]; i = 0
    while i < len(C) and len(C) > 3:
        a, b, c = C[i - 1], C[i], C[(i + 1) % len(C)]; d = c - a; n = float(np.hypot(*d))
        if n > 1e-9 and abs(d[0] * (b - a)[1] - d[1] * (b - a)[0]) / n < tol and 0 <= (b - a) @ d <= n * n: C.pop(i); i = max(0, i - 1)
        else: i += 1
    return [tuple(float(k) for k in q) for q in C]


def joue(z0, z1, pattes, moyeux, vmax=99.0, lisse_av=False):
    """joue moulee : voile mince, rebord, nervures, moyeux ; pattes : tubes ronds vers l'avant ; lisse_av : nervures derriere seulement [M] photo 2148706"""
    CJ = epure([(a, min(b, vmax - .02 * abs(a - 108))) for a, b in CONTOUR_JOUE]) if vmax < 99 else CONTOUR_JOUE; dedans = [(a / MM, b / MM) for a, b in rentre(ech(CJ), 3.3 * MM)]; mi = (z0 + z1) / 2; milieu = [(a / MM, b / MM) for a, b in rentre(ech(CJ), 1.7 * MM)]
    p = cm(CJ, z0, z1, .025, trous=[dedans]) + cm(milieu, mi - 1.3, mi + 1.3, .01)
    for a, b in (((0, 0), PATTES["D"]), ((0, 0), PATTES["C"]), ((0, 0), PATTES["A"]), ((101, 2), PATTES["C"]), ((101, 2), PATTES["B"])):
        a, b = np.array(a, float), np.array(b, float); u = uni(b - a); w = np.array([-u[1], u[0]]) * 1.3; q0, q1 = a + u * 9, b - u * 5; p = p + cm([tuple(q0 - w), tuple(q1 - w), tuple(q1 + w), tuple(q0 + w)], mi if lisse_av else z0 + .8, z1 - .8, .02)
    for (u, v), r, za, zb, n in moyeux: p = p + rv([(za, 0), (za, r - .8), (za + .8, r), (zb - .8, r), (zb, r - .8), (zb, 0)], n, BLANC).T(tr(u, v))
    for k, za, zb, r in pattes: p = p + rv([(za, 0), (za, r - .8), (za + .8, r), (zb, r), (zb, 0)], 14, BLANC).T(tr(*PATTES[k]))
    return p


def tambour_avant():
    """tambour de devant : jante a gorge fendue, voile en retrait a deux lumieres, moyeu fendu serre par un boulon, plot d'acier dans l'encoche ; angles releves sur la photo, puis tournes a la position de repos"""
    fente, plot = -60.9, 117.7; dz = TAM + 171.3      # la photo montre la commande a -171,3 deg de tourillon
    J = [(8, 41), (8, 49.7), (8.8, 50.5), (11.4, 50.5), (13.6, 46), (16.4, 46), (18.6, 50.5), (21.2, 50.5), (22, 49.7), (22, 44.5), (17.5, 39), (10.5, 39)]; pr = [(-z * MM, r * MM) for z, r in J]
    p = anneau(pr, 20, BLANC, fente + 1.3, plot - 7.6) + anneau(pr, 20, BLANC, plot + 7.6, fente + 358.7) + anneau([(z, r) for z, r in [(-10.5 * MM, 38.5 * MM), (-10.5 * MM, 42 * MM), (-19 * MM, 42 * MM), (-19 * MM, 38.5 * MM)]], 2, BLANC, plot - 8, plot + 8)
    def rein(a0, a1, r0=17.5, r1=36.5, c=5.5):      # haricot a coins ronds
        k = lambda r, t: (r * math.cos(t * RAD), r * math.sin(t * RAD)); d = lambda r: math.degrees(c / r); n = max(3, int((a1 - a0) / 14)); return arc(0, 0, r1, a0 + d(r1), a1 - d(r1), n) + [k(r1 - .32 * c, a1 - .32 * d(r1)), k(r1 - c, a1), k(r0 + c, a1), k(r0 + .32 * c, a1 - .32 * d(r0))] + arc(0, 0, r0, a1 - d(r0), a0 + d(r0), 4) + [k(r0 + .32 * c, a0 + .32 * d(r0)), k(r0 + c, a0), k(r1 - c, a0), k(r1 - .32 * c, a0 + .32 * d(r1))]
    C = arc(0, 0, 40, fente + 1.6, fente + 358.4, 36) + arc(0, 0, 9, fente + 353, fente + 7, 10); p = p + cm(C, 14.2, 18.4, .012, trous=[rein(141, 219), rein(27, 101)])
    F = lambda P: tourne2(P, fente); p = p + anneau([(-1.0 * MM, 6.4 * MM), (-1.0 * MM, 10.2 * MM), (-15 * MM, 10.2 * MM), (-15 * MM, 6.4 * MM)], 12, BLANC, fente + 9, fente + 351)
    for s in (1, -1): p = p + cm(F([(7.4, s * 1.1), (27.5, s * 1.1), (27.5, s * 8.8), (3.0, s * 9.4), (4.5, s * 4.6)][::s]), 1.0, 15, .03)
    n = np.array([math.cos((fente + 90) * RAD), math.sin((fente + 90) * RAD), 0]); c = np.array([*F([(20, 0)])[0], -7.0]) * np.array([MM, MM, MM]); q = boulon(4.8 * MM, -8.8 * MM, 8.8 * MM, "cadmium_jaune", ecrou_=False) + crenele(4.8 * MM, 8.8 * MM); p = p + q.T(repere(c, n, (0, 0, 1)))
    a = plot * RAD; p = p + revolution([(-21.5 * MM, 0), (-21.5 * MM, 5.4 * MM), (-9.5 * MM, 5.4 * MM), (-7.6 * MM, 4.2 * MM), (-7.0 * MM, 0)], 14, "acier_poli", seuil=60).T(tra(45 * math.cos(a) * MM, 45 * math.sin(a) * MM, 0)); return p.T(rot("Z", dz))


def tambour_arriere():
    """tambour de derriere : gorge du cable du manche ; il porte le tourillon de la petite biellette"""
    J = [(48.3, 40), (48.3, 49.7), (49.1, 50.5), (50.6, 50.5), (52.0, 46.5), (53.6, 46.5), (55.0, 50.5), (56.5, 50.5), (57.3, 49.7), (57.3, 40), (55.2, 39), (50.4, 39)]; p = anneau([(-z * MM, r * MM) for z, r in J], 36, BLANC)
    T0 = K.T_H; p = p + rv([(51.2, 0), (51.2, 39.6), (54.4, 39.6), (54.4, 0)], 24, BLANC) + rv([(48.0, 0), (48.0, 11), (57.6, 11), (57.6, 0)], 14, BLANC) + rv([(48.2, 0), (48.2, 9.5), (54, 9.5), (54, 0)], 12, BLANC).T(tr(*T0)); q = boulon(6 * MM, -54.2 * MM, -42.6 * MM, "cadmium_jaune", ecrou_=False, ht=2.6 * MM) + crenele(6 * MM, -42.7 * MM); return p + q.T(tr(*T0))


CONTOUR_RENVOI = arc(0, 0, 15.6, 62, 284, 9) + [(7, -33.5), (20.5, -56.0)] + arc(32.4, -47.6, 13.3, 218, 352, 6) + [(52, -40), (60.5, -26)] + arc(61, 0, 21.8, -84, 128, 10) + [(41.6, 10.0), (36.5, 1.6), (28.5, -2.1), (19.6, -.4), (12.8, 8.0)]
BANDE_RENVOI = arc(0, 0, 15.2, 62, 270, 8) + [(9, -27), (57, -25.5)] + arc(61, 0, 21.4, -84, 128, 10) + [(41.6, 9.6), (36.5, 1.2), (28.5, -2.5), (19.6, -.8), (12.6, 7.6)]


def renvoi():
    p = cm(tourne2(CONTOUR_RENVOI, REN), 38.9, 42.7, .025) + cm(tourne2(BANDE_RENVOI, REN), 37.7, 42.2, .03); p = p + rv([(37.6, 0), (37.6, 13), (38.2, 13.6), (56.8, 13.6), (57.4, 13), (57.4, 0)], 16, BLANC); L = tourne2([(61, 0)], REN)[0]; S = tourne2([(57.6 * math.cos(K.OUVRE * RAD), -57.6 * math.sin(K.OUVRE * RAD))], REN)[0]
    p = p + rv([(31.0, 0), (31.0, 16.6), (31.6, 17.2), (32.6, 17.2), (32.6, 18.8), (33.4, 19.6), (51.2, 19.6), (52, 18.8), (52, 0)], 24, BLANC).T(tr(*L)) + (tige(-34 * MM, -28.5 * MM, 5.2 * MM, 10, "cadmium_jaune", ch=.01) + crenele(9.5 * MM, -31.2 * MM)).T(tr(*L))
    q = boulon(6 * MM, -48.6 * MM, -38.8 * MM, "cadmium_jaune", ecrou_=False) + crenele(6 * MM, -38.9 * MM); return (p + q.T(tr(*S))).T(tr(PU, PV))


def commande_spoiler():
    R = []; EC = (0, -2, 6); a = lambda **k: dict(ref=k.pop("ref", "[M] photo 2148706 ; [C] figure 7.4.2 C"), eclate=k.pop("eclate", EC), atlas="X", **k); M = MC
    R.append(dict(p=lisse(joue(29, 37, [("A", .3, 30, 7.4), ("B", 2.7, 30, 7.4), ("C", 2.7, 30, 7.4), ("D", .3, 30, 7.4)], [((0, 0), 13.5, 26.5, 38.2, 16), ((101, 2), 12.6, 27.6, 37.4, 16)], lisse_av=True).T(M), 32), nom="COMMANDE_JOUE_AV", os_="AILE", libelle="Joue avant de la commande du spoiler, à quatre pattes sur le longeron", niv=2, **a()))
    R.append(dict(p=lisse((joue(58, 66, [("B", 36.8, 59, 6.8), ("C", 36.8, 59, 6.8), ("D", 36.8, 59, 6.8)], [((0, 0), 13.5, 57.8, 68.2, 16), ((101, 2), 12.6, 57.6, 67.4, 16)], 55.4) + cm([(-17, 51.6), (17, 51.6), (13.5, 57.2), (-13.5, 57.2)], 36.8, 58.2, .02) + cm([(-13.5, -57.2), (13.5, -57.2), (17, -51.6), (-17, -51.6)], 36.8, 58.2, .02) + somme([cm([(s * 17, 40), (s * 17, 52.5), (s * 12, 52.5), (s * 12, 40)][::s], 58.1, 60, .01) + cm([(s * 17, -52.5), (s * 17, -12), (s * 12, -12), (s * 12, -52.5)][::s], 58.1, 60, .01) for s in (1, -1)])).T(M), 32), nom="COMMANDE_JOUE_AR", os_="AILE", libelle="Joue arrière, entretoises et blocs garde-câble trapézoïdaux", niv=2, **a(eclate=(0, -2, -3))))
    b = Piece()
    for k in "ABCD": b = b + (six_pans(9.5 * MM, 4 * MM, fin="cadmium_jaune") + tige(3.5 * MM, 7 * MM, 3 * MM, 6, "cadmium_jaune", ch=.01)).T(tr(*PATTES[k], 65.9) @ rot("X", 180))
    b = b + (hexa(8.5 * MM, 4.2 * MM, bout=2.5 * MM) + revolution([(-1.2 * MM, 0), (-1.2 * MM, 6.2 * MM), (.1 * MM, 6.2 * MM), (.1 * MM, 0)], 10, "cadmium_jaune")).T(tr(67, 21, 30.6))      # petit boulon au milieu du voile de la joue avant [M] photo 2148706
    b = b + (six_pans(12.5 * MM, 5 * MM, fin="cadmium_jaune")).T(tr(101, 2, 27.7)) + (six_pans(12.5 * MM, 5.5 * MM, fin="cadmium_jaune") + tige(5 * MM, 9 * MM, 3.8 * MM, 8, "cadmium_jaune", ch=.01)).T(tr(101, 2, 67.3) @ rot("X", 180)); R.append(dict(p=b.T(M), nom="COMMANDE_VISSERIE", os_="AILE", libelle="Boulons des joues et axe du renvoi", niv=1, **a()))
    R.append(dict(p=lisse(tambour_avant().T(M), 32), nom="COMMANDE_TAMBOUR_AV", os_="COMMANDE_TAMBOUR", libelle="Tambour avant (câble du bout d'aile), moyeu fendu et plot d'acier", niv=2, **a(eclate=(0, -2, 9)))); R.append(dict(p=lisse(tambour_arriere().T(M), 32), nom="COMMANDE_TAMBOUR_AR", os_="COMMANDE_TAMBOUR", libelle="Tambour arrière (câble du manche) et tourillon de la petite biellette", niv=2, **a(eclate=(0, -2, 1))))
    p = revolution([(-.3 * MM, 0), (-.3 * MM, 1.4 * MM), (-.3 * MM, 5.8 * MM), (-1.0 * MM, 6.4 * MM), (-69 * MM, 6.4 * MM), (-70 * MM, 5.4 * MM), (-70 * MM, 0)], 12, "acier_usine", fins=["fond_vis"] + ["acier_usine"] * 5); R.append(dict(p=p.T(M), nom="COMMANDE_AXE", os_="COMMANDE_TAMBOUR", libelle="Axe avant-arrière des deux tambours", niv=2, **a(eclate=(0, -2, 12))))
    R.append(dict(p=lisse(renvoi().T(M), 32), nom="COMMANDE_RENVOI_S", os_="COMMANDE_RENVOI", libelle="Renvoi à deux bras (61 et 57,6 mm, 55,8° entre eux) et ses écrous crénelés", niv=2, **a(eclate=(3, -2, 3))))
    MM_ = K.REPERES["COMMANDE_MAILLON"]; L = K.L_ST; q = bloc(ech(adouci([(0, 10.6), (-7.5, 7.5), (-10.6, 0), (-7.5, -7.5), (0, -10.6), (13, -7.4), (L - 14, -7.8), (L, -12.0), (L + 8.6, -8.6), (L + 12.0, 0), (L + 8.6, 8.6), (L, 12.0), (L - 14, 7.8), (13, 7.4)], 5, 30)), -47.7 * MM, -43.2 * MM, .02, BLANC, bas=.02)
    for x in (0, L): q = q + rv([(42.9, 0), (42.9, 7.6), (48.0, 7.6), (48.0, 0)], 12, "acier_usine").T(tra(x * MM, 0, 0))
    R.append(dict(p=q.T(MM_), nom="COMMANDE_MAILLON_S", os_="COMMANDE_MAILLON", libelle="Petite biellette entre le tambour arrière et le renvoi (103 mm)", niv=2, **a(eclate=(1, -4, 3), ref="[M] photo 2148706 ; longueur [E]")))
    # noix pivotante derriere le renvoi : elle porte le boulon transversal de la grande biellette
    N = K.REPERES["COMMANDE_NOIX"]; z = lambda v: (v - K.Z_L) * MM; q = tige(z(50.5), z(70), 8 * MM, 12, "acier_usine", ch=.02) + rv([(-z(66) / MM, 0), (-z(66) / MM, 13.5), (-z(71.5) / MM, 13.5), (-z(71.5) / MM, 0)], 14, BLANC)
    for s in (1, -1): q = q + bloc(ech(enveloppe([(0, 0, 7.2), (-13, -7.0, 1.5), (-13, 7.0, 1.5)], 14)), s * 12.6 * MM - 2 * MM, s * 12.6 * MM + 2 * MM, .015, BLANC, bas=.015).T(np.array([[0, 0, 1, 0], [0, -1, 0, 0], [1, 0, 0, 0], [0, 0, 0, 1.0]]))
    q = q + boulon(8 * MM, -14.6 * MM, 14.6 * MM).T(repere((0, 0, 0), (1, 0, 0), (0, 0, 1))); R.append(dict(p=q.T(N), nom="COMMANDE_NOIX_S", os_="COMMANDE_NOIX", libelle="Noix pivotante du renvoi et son boulon transversal", niv=2, **a(eclate=(3, -3, 0), ref="[C] figure 7.4.2 C")))
    B = K.REPERES["COMMANDE_BIELLETTE"]; L = K.BIELLETTE; q = tige(-9.8 * MM, 9.8 * MM, 8.3 * MM, 16, BLANC, ch=.03).T(rot("Y", 90)) + revolution([(3 * MM, 0), (3 * MM, 7.0 * MM), (12 * MM, 9.6 * MM), (30 * MM, 9.6 * MM), (30 * MM, 10.6 * MM), (31 * MM, 11.4 * MM), (35.5 * MM, 11.4 * MM), (36.5 * MM, 10.6 * MM), (36.5 * MM, 0)], 18, BLANC) + six_pans(15 * MM, 5 * MM, fin="cadmium_jaune", z0=36.4 * MM) + tige(41 * MM, 60 * MM, 5 * MM, 10, "bronze", ch=.01)
    q = q + anneau([(-5.4 * MM, 5.6 * MM), (-5.4 * MM, 9.4 * MM), (5.4 * MM, 9.4 * MM), (5.4 * MM, 5.6 * MM)], 16, "bronze").T(tra(0, 0, L * MM) @ rot("Y", 90)); R.append(dict(p=q.T(B), nom="COMMANDE_BIELLETTE_S", os_="COMMANDE_BIELLETTE", libelle="Biellette du spoiler, 67 mm entre axes, embout à rotule réglable", niv=2, **a(eclate=(4, 1, 0), ref="[C] figure 7.4.2 C ; [M] N2PD ; longueur [E]"))); return R


# ================================================================== 7. CHARNIERE EXTERIEURE DE L'AILERON, GUIGNOL, TOURILLON INTERIEUR (mm)
_xb = V3(0, 0, -1); _xb = uni(_xb - (_xb @ G.U_VOLET) * G.U_VOLET)
MB = base(G.AILERON_E, _xb, np.cross(G.U_VOLET, _xb), G.U_VOLET)      # repere du bras : X vers l'arriere, Y vers le haut, Z vers le bout d'aile ; plan parallele a la nervure de fermeture (qui est a z = -8,5)
ME = base(G.AILERON_E, -K._av, K._ha, K.AX_AIL)                       # repere du guignol : le meme, mais Z sur l'axe de charniere ; bout de l'aileron a z = -13,5
PENTE_BRAS = 16.0                                                     # le bras monte vers l'avant (deg) [M] N101NX


def peau_sous(M, x, z=0.0):
    """ordonnee (mm) de la peau d'intrados dans le repere M, au droit du point (x, 0, z)"""
    P = G.applique(M, V3(x, 0, z) * MM); return (float(y_bas(P[0], P[2])) - P[1]) * 25.4


def rase(M, C, z=0.0, d=2.2):
    """contour (mm) coupe a plat d mm au-dessus de la peau d'intrados : le bas du bras affleure la peau, comme sur N101NX"""
    b = [peau_sous(M, x, z) + d for x, _ in C]; n = len(C); s = [y < q for (_, y), q in zip(C, b)]
    return [(x, max(y, q)) for i, ((x, y), q) in enumerate(zip(C, b)) if not (s[i] and s[i - 1] and s[(i + 1) % n])]


def bras(C):
    """(u : le long du bras depuis le roulement vers l'avant, v : vers le haut) -> repere MB"""
    s, c = math.sin(PENTE_BRAS * RAD), math.cos(PENTE_BRAS * RAD); return [(v * s - u * c, u * s + v * c) for u, v in C]


VIS_BRAS = [(103, 22), (91, -17), (154, 0), (130, 8)]      # quatre boulons a temoin rouge [M] N101NX


def charniere_ext():
    R = []; a = lambda **k: dict(ref=k.pop("ref", "[M] N101NX ; [C] figure 7.4.2 D"), eclate=k.pop("eclate", (4, -1, 0)), atlas="X", niv=2, **k); f = lambda C, z0, z1, fin=BLANC, c=.02, trous=(), M=MB: feraille(M, C, z0, z1, fin, c, trous)
    ext = enveloppe([(0, 0, 14), (98, 24, 12), (98, -24, 12), (156, 0, 12)], 24); r = lambda e: rase(MB, bras(rentre(ext, e)), 0, 2.2 + e)
    p = f(rase(MB, bras(ext)), -5.6, 3.0, trous=[r(3.2)]) + f(r(1.6), -5.2, -2.6, trous=[bras(rect(19, 25, 8, 72, 7)), bras(cercle(45, 11, 4.2, 10))]) + f(rase(MB, cercle(0, 0, 14, 22)), -5.6, 4.4, c=.03)
    p = p + f(rase(MB, cercle(0, 0, 7.4, 14), 0, 2.6), -6.1, 5.0, "fond_vis", .01); R.append(dict(p=lisse(p, 32), nom="AILERON_BRAS", os_="AILE", libelle="Bras triangulaire de la charnière extérieure, boulonné sur la nervure de bout", **a()))
    b = Piece()
    for u, v in VIS_BRAS:
        (x, y), = bras([(u, v)]); q = revolution([(-.4 * MM, 0), (-.4 * MM, 6.6 * MM), (1.2 * MM, 6.6 * MM), (1.2 * MM, 0)], 12, "cadmium_jaune") + hexa(9.5 * MM, 4.6 * MM, 1.1 * MM, bout=1.6 * MM) + boite((-1.0 * MM, 1.0 * MM), (1.2 * MM, 9.0 * MM), (.2 * MM, 6.0 * MM), fin="pion_raye"); b = b + q.T(MB @ tra(x * MM, y * MM, -2.6 * MM) @ rot("Z", 90 + 25))
    R.append(dict(p=b, nom="AILERON_BRAS_VIS", os_="AILE", libelle="Quatre boulons du bras et leurs témoins de serrage rouges", **a(eclate=(6, -1, 0))))
    # tresse de masse : de la cosse prise sous l'axe jusqu'au voile du bras ; un bout sur l'axe, elle n'a pas a suivre l'aileron
    P = G.applique(MB, np.array([(-6, 5, -9.9), (-15, 12, -10.4), (-27, 19, -10.0), (-38, 21, -8.6), (-47, 21.5, -7.2)]) * MM); q = balaye(souple(P, .25), 4.2 * MM, 6, "tresse_metal", aplat=(1, .24, MB[:3, 1])) + f(rase(MB, cercle(0, 0, 6.4, 12), 0, 2.6), -10.6, -9.2, "inox", .01) + f([(-53, 16.5), (-43, 16.5), (-43, 26.5), (-53, 26.5)], -7.4, -5.3, "inox", .01)
    R.append(dict(p=q, nom="AILERON_TRESSE", os_="AILE", libelle="Tresse de masse entre le bras et l'aileron", **a(ref="[M] N101NX ; [E] trajet")))
    # guignol de l'aileron : bloc a flancs evases sur le bout de l'aileron, flasque dehors, entretoise derriere ; il contourne le bossage du bras (rayon 14)
    A0 = [(8.4, 14.5), (12.1, 11.7), (14.8, 8.6), (17.2, 7.0), (36, 10.5), (39, 16), (35, 27), (23, 34), (7, 34.5), (-4, 29), (-3, 20)]; A1 = [(8.4, 14.5), (12.1, 11.7), (14.8, 8.8), (17.6, 7.6), (30, 10.8), (32, 17), (29, 25), (20, 29.5), (9, 30.6), (1.6, 27.0), (.3, 20)]; m = lambda k: [(p0[0] * (1 - k) + p1[0] * k, p0[1] * (1 - k) + p1[1] * k) for p0, p1 in zip(A0, A1)]; h = -peau_sous(MB, 0.0)      # h : hauteur de l'axe au-dessus de la peau (mm)
    S = [[(x * MM, y * MM, z * MM) for x, y in C] for C, z in ((A0, -15.4), (A0, -10.8), (m(.55), -10.4), (m(.85), -4.0), (A1, 5.0), (rentre(A1, .7), 6.0))]; p = coulee(S, BLANC).T(ME)
    fl = arc(9, 22, 8.6, 60, 190, 7) + ([(-1.6, 12.5)] + arc(0, 0, 8.6, 150, 290, 7) + [(10.5, 0), (21, 5.5)] if h > 11 else [(2.4, 14.5), (7.5, 10.0), (16, 7.2), (24, 8.4)]) + [(30.5, 13), (31, 20), (24, 28.5)]      # flasque en os [C] ; sa rotule basse n'existe que si l'axe est assez haut au-dessus de la peau
    p = p + feraille(ME, fl, 15.4, 18.4, BLANC, .015) + feraille(ME, [(21.5, 11), (28.5, 13), (29, 20), (24, 26.5), (21.5, 26.5)], 5.0, 15.6, BLANC, .01)
    R.append(dict(p=lisse(p, 30), nom="AILERON_GUIGNOL", os_="AILERON", libelle="Guignol de l'aileron : bloc nervuré et flasque en os, au-dessus de l'axe", **a(eclate=(2, 0, -14), ref="[C] figure 7.4.2 D ; [E] bras ramené à 23,8 mm")))
    q = tige(-15 * MM, (18.6 if h > 11 else 4.6) * MM, min(3.2, max(1.6, h - 1.0)) * MM, 8, "cadmium_jaune", ch=.01) + (hexa(9.5 * MM, 4.4 * MM, 18.3 * MM) if h > 11 else Piece()) + (tige(4 * MM, 18.6 * MM, 3.1 * MM, 8, "cadmium_jaune", ch=.01) + hexa(9.5 * MM, 4.4 * MM, 18.3 * MM)).T(tra(9 * MM, 22 * MM, 0))
    for x, y in ((32.5, 15), (28, 26.5), (1.5, 29)): q = q + hexa(7 * MM, 3 * MM, -10.9 * MM).T(tra(x * MM, y * MM, 0))
    R.append(dict(p=q.T(ME), nom="AILERON_GUIGNOL_VIS", os_="AILERON", libelle="Axe de la charnière extérieure, boulon de la bielle et vis du guignol", **a(eclate=(5, 0, -14), ref="[C] figure 7.4.2 D")))
    MI = base(G.AILERON_I, -K._av, K._ha, K.AX_AIL); R.append(dict(p=revolution([(-8 * MM, 0), (-8 * MM, 3.6 * MM), (-7 * MM, 4.45 * MM), (29.2 * MM, 4.45 * MM), (29.2 * MM, 7.4 * MM), (38 * MM, 7.4 * MM), (38 * MM, 0)], 14, "acier_poli", seuil=40).T(MI), nom="AILERON_TOURILLON", os_="AILERON", libelle="Tourillon intérieur de l'aileron, dans le roulement du rail extérieur", **a(eclate=(-3, 0, -14), ref="[C] bague de 9,5 mm du rail T700A5755054001"))); return R


# ================================================================== 8. BAIE DE L'AILERON : raidisseur de l'auvent, pattes, attaches, U du bout interieur
DBL = float(G.EP_LEVRE) + .004      # dessous de l'auvent : doublure du module peau
A_RAID = lambda x: float(G.AILERON_H(x)) + 2.05      # milieu du raidisseur, 88 mm derriere le longeron [M] N101NX
def auvent(x, a): return float(y_haut(x, a)) - DBL


def baie():
    R = []; a = lambda **k: dict(os_="AILE", ref=k.pop("ref", "[M] N101NX"), eclate=k.pop("eclate", (0, -4, 1)), atlas="X", **k); X = lin(201.4, 238.2, 7); S = []
    for x in X: c = A_RAID(x); S.append([(x, auvent(x, c + d) - e, c + d) for d, e in ((-.54, 0), (.54, 0), (.54, .52), (.49, .52), (.49, .05), (-.54, .05))])
    R.append(dict(p=coulee(S, INT, [0, 1, 1, 1, 0, 1]), nom="COMMANDE_RAIDISSEUR", libelle="Raidisseur en cornière sous l'auvent de la baie de l'aileron", niv=2, densite=.6, **a()))
    r = garde_sens(revolution([(-.004, .079), (.022, 0)], 6, "alu_brut", seuil=80)); P = [V3(x, auvent(x, A_RAID(x) - .02) - .05, A_RAID(x) - .02) for x in np.arange(202.0, 238.0, 1.42)]
    # deux pattes etroites, du raidisseur au longeron, pied evase a un trou
    p, b = Piece(), Piece()
    for x in (211.0, 224.4):
        c = A_RAID(x) + .545; l = float(G.LONGERON_AR(x)) - .012; y0 = auvent(x, c); y1 = float(y_bas(x, l)) + 1.62; T0 = [(c, y0 - .06, .46), (c, y0 - .50, .40), (c + .10, y0 - .66, .27), (l - .14, y1 + .52, .24), (l, y1 + .34, .30), (l, y1 - .02, .46), (l, y1 - .40, .40)]; Q = np.array([(q[0], q[1]) for q in T0]); d = np.gradient(Q, axis=0); d = d / np.linalg.norm(d, axis=1, keepdims=True); nr = np.stack([-d[:, 1], d[:, 0]], 1)
        g = .03995; p = p + coulee([[(x - w, y, a_ - g * w), (x + w, y, a_ + g * w), (x + w, y + k * n[1], a_ + g * w + k * n[0]), (x - w, y + k * n[1], a_ - g * w + k * n[0])] for (a_, y, w), n in zip(T0, nr) for k in (-.05,)], INT); b = b + hexa(.36, .15, bout=.07).T(repere((x, y1 - .06, l - .045), (0, 0, -1), (1, 0, 0)))
    R.append(dict(p=lisse(p, 30), nom="COMMANDE_PATTES", libelle="Deux pattes étroites entre le raidisseur et le longeron", niv=2, **a())); q = somme([r.T(repere(q_, (0, -1, 0))) for q_ in P]); R.append(dict(p=libre(q), nom="COMMANDE_RAIDISSEUR_RIVETS", libelle="Rivets du raidisseur", ouvert=1, niv=1, **a()))
    # U blanc a trois boulons contre la paroi de bout (jeu de 6,4 mm avec le bout de l'aileron)
    MU = base(G.RAIL_E.pt(0, 0, 26.6), G.R_VOLET, G.H_VOLET, G.U_VOLET); L = lambda s, e: (s, 333.5 - .194 * (s + 158) + e); p = feraille(MU, [L(-170, -13), L(-46, -13), L(-46, 13), L(-170, 13)], 2.0, 3.1, INT, .008)
    for e in (-13, 11.6): p = p + feraille(MU, [L(-170, e), L(-46, e), L(-46, e + 1.4), L(-170, e + 1.4)], 2.1, 4.7, INT, .006)
    R.append(dict(p=p, nom="COMMANDE_U_BOUT", libelle="Profilé en U contre la paroi intérieure de la baie", niv=2, **a(eclate=(2, -3, 0))))
    for s in (-144.5, -106.2, -68): u, v = L(s, 0); b = b + (hexa(8 * MM, 1.8 * MM) + revolution([(-.4 * MM, 0), (-.4 * MM, 5.6 * MM), (.6 * MM, 5.6 * MM), (.6 * MM, 0)], 10, "cadmium_jaune")).T(MU @ tra(u * MM, v * MM, 3.1 * MM))
    # deux attaches en fer a cheval sur la semelle du longeron, faisceau et connecteur noir
    def sl(x, h, z): l = float(G.LONGERON_AR(x)); return V3(x, float(y_bas(x, l)) + h, l - z)      # point derriere le longeron : h au-dessus de la peau, z derriere l'ame
    p = Piece()
    for x in (201.55, 203.1):
        M = base(sl(x, 1.42, .036), K._V, -K._W, np.cross(K._V, -K._W)); p = p + anneau([(-.19, .185), (-.19, .235), (.19, .235), (.19, .185)], 8, INT, -8, 188).T(M)
        for s in (1, -1): p = p + bloc([(s * .19, 0), (s * .46, 0), (s * .46, .05), (s * .19, .05)][::s], -.19, .19, .008, INT, bas=.008).T(M); b = b + hexa(.17, .06, fin="alu_brut").T(M @ base((s * .35, .045, 0), (0, 0, 1), (1, 0, 0), (0, 1, 0)))
    R.append(dict(p=lisse(p, 40), nom="COMMANDE_ATTACHES", libelle="Deux attaches en fer à cheval du faisceau", niv=1, **a())); R.append(dict(p=b, nom="COMMANDE_BAIE_VIS", libelle="Boulons des pattes, du U et des attaches", niv=1, **a()))
    w = Piece()
    for k, (fin, dy, dz) in enumerate((("nylon_bleu", .04, .04), ("cable_blanc", -.05, .03), ("cable_blanc", .0, -.05))): w = w + cable([sl(200.2, 1.42 + dy, .11 + dz), sl(201.55, 1.42 + dy, .11 + dz), sl(203.1, 1.42 + dy, .11 + dz), sl(204.2, 1.36 + dy * 2 + .10 * (k == 0), .19 + dz), sl(205.35, 1.34 + dy * .8, .20 + dz * .8)], .042, 5, fin, 1.3)
    c = sl(205.3, 1.34, .20); w = w + (revolution([(0, 0), (0, .10), (.28, .14), (.30, .175), (.95, .175), (.97, .15), (1.75, .15), (1.77, .175), (2.15, .175), (2.45, .10), (2.45, 0)], 10, "flexible_noir", seuil=35)).T(repere(c, sl(207.8, 1.34, .20) - c)); R.append(dict(p=w, nom="COMMANDE_FAISCEAU", libelle="Faisceau électrique, fil bleu et connecteur noir au pied du longeron", niv=1, **a()))
    return R


# ================================================================== 9. COMMANDE DU BOUT D'AILE (figure 7.4.2 D) : cables, poulies, tambour, levier fendu, biellette en I, renvoi, bielle poussante
MD = base(K.D_TAMB, K._U, K._V, K._W); UD, VD = [float(q) for q in K.vers_cmd(K.D_TAMB)[:2]]      # repere du tambour exterieur, parallele a celui de la commande du spoiler
R_POULIE, V_P, Z_C = 16.0, -30.0, 25.0      # poulies du brin haut : rayon a fond de gorge, hauteur du brin entre elles, distance du cable au longeron (mm)
R_CABLE = 1.5


def brins():
    """les deux boucles de cable, en mm dans le repere de la commande (u, v, z)"""
    u1, u2 = [float(K.vers_cmd(np.array([x, K.O_CMD[1], float(G.LONGERON_AR(x))]))[0]) for x in (168.1, 197.3)]; vc = V_P + R_POULIE + R_CABLE; r = R_POULIE + R_CABLE; ra, rb = 46 + R_CABLE, 41 + R_CABLE
    def tangente(c0, r0, c1, r1, s0, s1):
        """tangente commune : points de contact ; s0, s1 = +1 si le brin passe au-dessus du centre, -1 dessous"""
        c0, c1 = np.array(c0, float), np.array(c1, float); d = c1 - c0; l = np.linalg.norm(d); e = d / l; n = np.array([-e[1], e[0]]); q = (s0 * r0 - s1 * r1) / l; m = n * math.sqrt(1 - q * q) + e * q; return c0 + s0 * r0 * m, c1 + s1 * r1 * m
    def tour(c, r, p, q, sens, n):
        a, b = math.atan2(p[1] - c[1], p[0] - c[0]), math.atan2(q[1] - c[1], q[0] - c[0]); b = b - 2 * math.pi if sens < 0 and b > a else b + 2 * math.pi if sens > 0 and b < a else b; return [(c[0] + r * math.cos(t), c[1] + r * math.sin(t)) for t in lin(a, b, n)]
    O, D, P1, P2 = (0, 0), (UD, VD), (u1, vc), (u2, vc); a0, a1 = tangente(O, ra, P1, r, 1, -1); b0, b1 = tangente(P1, r, P2, r, -1, -1); c0, c1 = tangente(P2, r, D, rb, -1, 1); d0, d1 = tangente(D, rb, O, ra, 1, 1)      # en revenant vers la gauche, le dessous du tambour est a gauche du sens de marche
    bas = [d0, d1]; W = [*tour(O, ra, bas[1], a0, -1, 13), *tour(P1, r, a1, b0, 1, 4), *tour(P2, r, b1, c0, 1, 4), *tour(D, rb, c1, bas[0], -1, 13)]; z = lambda u: float(np.interp(u, [-60, 8, u1 - 20], [15, 15, Z_C])); L = [(u, v, z(u)) for u, v in W]
    (u0, v0), (u3, v3) = bas; L += [(u0 + (u3 - u0) * t, v0 + (v3 - v0) * t, float(np.interp(u0 + (u3 - u0) * t, [5, 175, 1000], [15, 18.0, Z_C]))) for t in (.12, .24, .36, .48, .60, .72, .84, .908, .96, .985)]; Q = []
    for i, q in enumerate(L):      # troncons courts : les ilots d'UV restent raisonnables
        n = np.array(L[(i + 1) % len(L)]); q = np.array(q); k = max(1, int(np.linalg.norm(n - q) // 280)); Q += [q + (n - q) * j / k for j in range(k)]
    Q.append(np.array(L[0])); s = 46.5 + R_CABLE; int_ = [(-150 - 0 * j, s, 52.8) if j == 0 else (s * math.cos(t), s * math.sin(t), 52.8) for j, t in enumerate(np.radians(np.r_[90, lin(90, -90, 11)]))] + [(-150, -s, 52.8)]; return np.array(Q), np.array(int_), (P1, P2)


def commande_bout():
    R = []; a = lambda **k: dict(ref=k.pop("ref", "[C] figure 7.4.2 D"), eclate=k.pop("eclate", (0, -3, 5)), atlas="X", niv=k.pop("niv", 2), **k); Q, I, PO = brins(); vers = lambda P: K.cmd(P[:, 0], P[:, 1], P[:, 2])
    R.append(dict(p=balaye(vers(Q), R_CABLE * MM, 5, "inox") + balaye(vers(I), R_CABLE * MM, 5, "inox"), nom="COMMANDE_CABLES", os_="AILE", libelle="Câbles de gauchissement : boucle du bout d'aile et arrivée du câble du manche", densite=.5, **a(eclate=(0, -3, 0), niv=1, ref="[M] places des poulies ; [C] figures 7.4.2 C et D")))
    # deux poulies du brin haut dans leur chape, sur le longeron
    p = Piece()
    for u, v in PO:
        q = rv([(Z_C - 5, 0), (Z_C - 5, 19), (Z_C - 1.4, 16.2), (Z_C + 1.4, 16.2), (Z_C + 5, 19), (Z_C + 5, 0)], 14, "gris_boitier")
        for z in (Z_C - 8.2, Z_C + 6.4): q = q + cm([(-9, -7), (-5, -10), (5, -10), (9, -7), (13, 27), (-13, 27)], z, z + 1.8, 0)
        q = q + cm([(-12.8, 25), (12.8, 25), (12.8, 28), (-12.8, 28)], .7, Z_C + 8, 0) + cm([(-13.2, 25.4), (13.2, 25.4), (13.2, 44), (-13.2, 44)], .4, 2.4, 0) + axe2(10 * MM, 4 * MM, -(Z_C + 8.2) * MM, -(Z_C - 8.2) * MM) + somme([hexa(8 * MM, 4 * MM).T(tr(s, 36, 2.3) @ rot("X", 180)) for s in (-7, 7)]); p = p + q.T(tr(u, v))
    R.append(dict(p=lisse(p.T(MC), 32), nom="COMMANDE_POULIES", os_="AILE", libelle="Deux poulies du brin haut, dans leurs chapes", **a(eclate=(0, -3, -3), ref="[M] places ; [E] formes", niv=1)))
    # passe-cloisons en caoutchouc : nervure du logement du volet et paroi de bout
    p = Piece(); H = vers(Q)
    for plan in ((G.RAIL_E, -76.9), (G.RAIL_E, 25.6)):
        for i in range(len(H) - 1):
            A, B = H[i], H[i + 1]; s0, s1 = [float(plan[0].sht(q)[2]) - plan[1] for q in (A, B)]
            if s0 * s1 < 0: o = A + (B - A) * s0 / (s0 - s1); p = p + anneau([(-.09, .050), (-.09, .17), (.09, .17), (.09, .050)], 8, "joint_noir").T(repere(o, G.U_VOLET))
    R.append(dict(p=lisse(p, 40), nom="COMMANDE_PASSE_CABLES", os_="AILE", libelle="Passe-câbles en caoutchouc dans les cloisons", **a(eclate=(0, -3, 0), ref="[E]", niv=1)))
    # support du tambour : platine derriere l'ame, etrier, palier devant
    d4 = Z_C - 21; quart = [(46, 38), (38, 46), (12.5, 45.4), (12.5, 51)]; pl = [(sx * u, sy * v if v < 50 or sy < 0 else 48.8) for sx, sy, o in ((1, 1, 1), (-1, 1, -1), (-1, -1, 1), (1, -1, -1)) for u, v in quart[::o]]; p = cm(pl, 2.8, 5.8, 0) + rv([(-13.0, 0), (-13.0, 13.5), (-12.2, 14.3), (-3.4, 14.3), (-3.4, 0)], 12, BLANC) + rv([(5.4, 0), (5.4, 15), (12.6, 13), (12.6, 0)], 12, BLANC)
    for s, v0, v1 in ((1, 46.2, 48.4), (-1, 47.6, 50.6)): p = p + cm([(-12, v0 * s), (12, v0 * s), (12, v1 * s), (-12, v1 * s)][::s], 5.4, 32 + d4, 0)
    p = p + cm([(-12.3, -50.9), (12.3, -50.9), (12.3, -20), (15, 0), (12.3, 20), (12.3, 48.7), (-12.3, 48.7), (-12.3, 20), (-15, 0), (-12.3, -20)], 31.4 + d4, 34.2 + d4, 0) + rv([(29.8 + d4, 0), (29.8 + d4, 11), (38.4 + d4, 10.4), (38.4 + d4, 0)], 12, BLANC)
    for s, t in ((-37, 37), (37, 37), (-37, -37), (37, -37)): p = p + hexa(9 * MM, 4 * MM, bout=2 * MM).T(tr(s, t, 5.7) @ rot("X", 180)) + cm([(-13, 0), (-5, -5), (5, -5), (13, 0), (5, 5), (-5, 5)], -5.4, -3.2, 0, "acier_usine").T(tr(s, t))
    R.append(dict(p=lisse(p.T(MD), 32), nom="COMMANDE_SUPPORT_E", os_="AILE", libelle="Support du tambour extérieur : platine, étrier et paliers", **a(eclate=(0, -3, 2)))); EL = (0, -3, 7)
    J = [(14.6, 38), (14.6, 45.2), (17.2, 45.2), (19.3, 41), (22.7, 41), (24.8, 45.2), (27.4, 45.2), (27.4, 38)]; p = (anneau([(-z * MM, r * MM) for z, r in J], 24, BLANC) + rv([(19.3, 0), (19.3, 39.5), (22.7, 39.5), (22.7, 0)], 16, BLANC) + rv([(10.2, 0), (10.2, 11), (28.8, 11), (28.8, 0)], 12, BLANC)).T(tr(0, 0, d4)) + rv([(-31, 0), (-31, 6), (42 + d4, 6), (42 + d4, 0)], 10, "acier_usine")
    # levier fendu, devant l'ame : deux machoires serrees par un boulon, bras coude vers le bas
    p = p + cm([(1.2, 17.5), (1.2, 5.6), (-1.2, 5.6), (-1.2, 17.5), (-13.5, 17.5), (-13.5, -3), (-11, -11), (-7.2, -19), (-7.8, -29), (-9.2, -36)] + arc(0, -42, 9.4, 170, 370, 9) + [(9.2, -36), (6.4, -28), (7.4, -19), (11.5, -11), (13.5, -3), (13.5, 17.5)], -26.5, -14.2, .03); p = p + axe2(9 * MM, 4 * MM, -13.5 * MM, 13.5 * MM).T(tr(0, 11.4, -20.4) @ rot("Y", 90)) + axe2(10.5 * MM, 5 * MM, 10.2 * MM, 30.0 * MM).T(tr(0, -42, 0))
    R.append(dict(p=lisse(p.T(MD), 32), nom="COMMANDE_TAMBOUR_EXT", os_="COMMANDE_TAMBOUR_E", libelle="Tambour extérieur, son arbre et son levier fendu", **a(eclate=EL)))
    # biellette en I : chape sur le levier, oeil dans le renvoi, corps evide des deux cotes
    M = K.REPERES["COMMANDE_BIELLE_I"]; L = K.BIELLE_I * 25.4; F = np.array([[0, 0, -1, 0], [0, 1, 0, 0], [1, 0, 0, 0], [0, 0, 0, 1.0]]); B = lambda C, x0, x1, c=.02, trous=(): bloc(ech(C), x0 * MM, x1 * MM, c, BLANC, bas=c, trous=[ech(t) for t in trous]).T(F)      # contour (z le long, y) extrude suivant l'axe avant-arriere
    p = somme([B(enveloppe([(0, 0, 9), (24, 0, 8.6)], 10), *z) for z in ((6.8, 9.8), (-9.8, -6.8))]) + B([(17, -8.6), (26, -9.6), (62, -9), (71, -4.0), (82, -3.4), (82, 3.4), (71, 4.0), (62, 9), (26, 9.6), (17, 8.6)], -9.4, 9.4, .03, [adouci([(28, -5.8), (62, -5.8), (62, 5.8), (28, 5.8)], 5.4, 45)]) + B([(26, -7), (64, -7), (64, 7), (26, 7)], -2.4, 2.4, .005)
    e = np.linalg.inv(M)[:3, :3] @ V3(0, 1, 0); p = p + tige(-4.8 * MM, 4.8 * MM, 10.4 * MM, 12, BLANC, ch=.02).T(repere((0, 0, L * MM), e)); R.append(dict(p=lisse(p.T(M), 32), nom="COMMANDE_BIELLE_EN_I", os_="COMMANDE_BIELLE_I", libelle="Biellette en I entre le levier fendu et le renvoi", **a(eclate=(1, -4, 7))))
    # renvoi a axe vertical : petit bras vers la bielle poussante, grand bras evide a chape
    d0 = K._dir(K.PSI0_A); MR = base(K.R_PIV, d0, np.cross((0, 1, 0), d0), (0, 1, 0)); b = -K.OUVRE_R; rg = lambda C: tourne2(C, b); q = lambda C, z0, z1, c=.03, trous=(): bloc(ech(C), z0 * MM, z1 * MM, c, BLANC, bas=c, trous=[ech(t) for t in trous]); bb, ba = K.BR_B * 25.4, K.BR_A * 25.4
    gb = enveloppe([(0, 0, 13.5), (bb - 26, 0, 10.5)], 12); p = q(rg(gb), -11.8, 11.8, trous=[rg(rect(bb - 44, 14, 5, (bb - 26 + 17) / 2 + 2, 0, 45))]) + q(rg(rect(bb - 38, 17, 0, (bb - 26 + 17) / 2 + 2)), -1.7, 1.7, .005) + somme([q(rg(enveloppe([(bb, 0, 10.4), (bb - 30, 0, 10.2)], 12)), *z, .02) for z in ((8.7, 11.8), (-11.8, -8.7))]) + q(enveloppe([(0, 0, 12.5), (ba, 0, 9.2)], 12), -4.6, 4.6) + revolution([(-13.4 * MM, 0), (-13.4 * MM, 13.4 * MM), (13.4 * MM, 13.4 * MM), (13.4 * MM, 0)], 14, BLANC)
    p = p + axe2(10.5 * MM, 4.0 * MM, -11.8 * MM, 11.8 * MM).T(tra(*[v * MM for v in rg([(bb, 0)])[0]], 0) @ rot("X", 180)); R.append(dict(p=lisse(p.T(MR), 32), nom="COMMANDE_RENVOI_EXT", os_="COMMANDE_RENVOI_E", libelle="Renvoi du bout d'aile, à deux bras", **a(eclate=(2, -4, 7))))
    ML = base(K.R_PIV, (1, 0, 0), (0, 0, -1), (0, 1, 0)); C = [(-28, -24), (22, -24), (22, 4), (9, 21), (-15, 21), (-28, 8)]; p = somme([extrusion(ech(C), z * MM, (z + 2) * MM, fin=BLANC) for z in (14.2, -16.2)]) + extrusion(ech([(-28.3, -26), (22.3, -26), (22.3, -23.6), (-28.3, -23.6)]), -20 * MM, 30 * MM, fin=BLANC) + axe2(15 * MM, 6 * MM, -16.2 * MM, 16.2 * MM).T(rot("X", 180))
    for x in (-19, 13):
        for z in (-5.5, 24): p = p + hexa(8 * MM, 4 * MM).T(tra(x * MM, -23.7 * MM, z * MM) @ rot("X", -90))
    R.append(dict(p=lisse(p.T(ML), 32), nom="COMMANDE_EQUERRES", os_="AILE", libelle="Deux équerres du renvoi du bout d'aile et son axe", **a(eclate=(2, -4, 9))))
    # bielle poussante : chape, gros tube, bague, petit tube, tete en travers sur le guignol
    M = K.REPERES["COMMANDE_POUSSOIR"]; L = K.TIGE * 25.4; J_ = np.linalg.inv(M)[:3, :3]; e, h = J_ @ V3(0, 1, 0), J_ @ K.AX_AIL; Fk = repere((0, 0, 0), e, (0, 0, 1))
    p = somme([bloc(ech(enveloppe([(0, 0, 9), (22, 0, 8.6)], 10)), *[v * MM for v in z], .02, BLANC, bas=.02).T(Fk) for z in ((5.2, 9.0), (-9.0, -5.2))]) + bloc(ech(rect(14, 17, 3, 24)), -9 * MM, 9 * MM, .03, BLANC, bas=.03).T(Fk) + axe2(10.5 * MM, 4.5 * MM, -9 * MM, 9 * MM).T(Fk @ rot("X", 180))
    p = p + revolution([(z * MM, r * MM) for z, r in ((26, 0), (26, 9.6), (33, 9.6), (35, 11.2), (106, 11.2), (111, 8.8), (125, 8.8), (125.5, 10.8), (137, 10.8), (137.5, 9.4), (142, 9.4), (142.5, 7), (L - 21, 7), (L - 17, 5.4), (L - 17, 0))], 12, BLANC, seuil=32) + (tige(-4 * MM, 4 * MM, 8.4 * MM, 14, BLANC, ch=.015) + bloc(ech([(-6, 0), (6, 0), (6, 24), (-6, 24)]), -3.9 * MM, 3.9 * MM, .01, BLANC, bas=.01)).T(repere((0, 0, L * MM), h, np.cross((0, 0, -1), h))); R.append(dict(p=lisse(p.T(M), 32), nom="COMMANDE_BIELLE_POUSSANTE", os_="COMMANDE_POUSSOIR", libelle="Bielle poussante : gros tube, bague et petit tube jusqu'au guignol", **a(eclate=(4, -3, 5))))
    return R


def pieces():
    return ailerons() + sobre(compensateur, .85) + bande_droite() + meches() + spoiler() + sobre(logement_spoiler) + sobre(commande_spoiler) + sobre(charniere_ext, .8) + sobre(baie) + sobre(commande_bout, .65)
