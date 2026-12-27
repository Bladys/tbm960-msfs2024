# -*- coding: utf-8 -*-
"""Module « cable » du groupe Guinault GB2/3 : câble 28 V suspendu jusqu'à l'avion, fiche MS25488 rouge et son logement, passe-câble, rouleau du grand bac, câble alternatif et sa fiche à six broches dans le bac gauche.

Les tracés et les mouvements sont dans mouv_gb23_cable.py (calculs d'équilibre rangés dans mouv_gb23_cable.npz) ; ici on les habille.
Repère de la fiche : origine au centre de la face avant, X vers la douille négative, Y épaisseur (repères sur la face +Y), Z vers le câble. Cotes en pouces ; les cotes en millimètres sont divisées par IN."""
import math
import numpy as np
import cotes_gb23 as G, mouv_gb23_cable as C
from geo import *
from formes import repere, bloc, balaye, coude, adouci, norme
from famille import BUDGET

IN = 25.4; GAINE, ROUGE, JAUNE, CAOUT, TOLE, LAITON, ZINC = "gb_gaine", "gb_fiche", "gb_jaune", "caoutchouc_noir", "gb_sombre", "or_verin", "gb_zingue"      # laiton : la bibliothèque n'en a pas, or_verin en a la couleur
R28 = C.R_CABLE; R28F = R28 - .020                                               # brins fixes du rouleau : un demi-millimètre plus minces, ils coulissent dans les jambes des arches sans que les deux peaux se touchent
N28, NR, NF, N20, R20, PAS_FOND = 14, 14, 10, 10, 10.0 / IN, 20.3                                # pans du câble 28 V sorti, des arches, des brins du fond, du câble alternatif : peu de pans, beaucoup d'anneaux, c'est la courbe qui se voit ; rayon du câble alternatif (Ø 20) [E] ; virage par anneau dans le rouleau du fond, en degrés


# ================================================================== outils
def cadre(l, h, r, pas=22.5, cx=0.0, cy=0.0):
    """rectangle à coins ronds, demi-largeur l, demi-hauteur h ; 4 (90 / pas + 1) points, sens direct"""
    k = round(90 / pas); return [(cx + x + r * math.cos(b), cy + y + r * math.sin(b)) for x, y, a in ((l - r, r - h, -90), (l - r, h - r, 0), (r - l, h - r, 90), (r - l, r - h, 180)) for b in np.radians(np.linspace(a, a + 90, k + 1))]


def ovale(a, b, n): return [(a * math.cos(2 * math.pi * i / n), b * math.sin(2 * math.pi * i / n)) for i in range(n)]


def tendu(S, fins, bouts=(True, True)):
    """peau tendue sur une suite de contours (z, points) de même nombre de points ; fins : une finition, ou une par bande ; dépliage d'un seul tenant, chaque contour à sa vraie longueur, centré : pas de couture en travers des faces"""
    n = len(S[0][1]); V = [(x, y, z) for z, P in S for x, y in P]; fins = [fins] * (len(S) - 1) if isinstance(fins, str) else fins; F, UV, M = [], [], []; hz = 0.0
    U = [np.r_[0, np.cumsum([math.dist(P[j], P[(j + 1) % n]) for j in range(n)])] for _, P in S]; U = [u - u[-1] / 2 for u in U]; g = max(U, key=lambda u: u[-1]); isl = [40.0 * int((x - g[0]) // 9.0) if g[-1] - g[0] > 11 else 0.0 for x in g]
    for i, fin in enumerate(fins):
        a, b = S[i][1], S[i + 1][1]; dz = max(math.hypot(S[i + 1][0] - S[i][0], sum(math.dist(p, q) for p, q in zip(a, b)) / n), .02)
        for j in range(n): q = (j + 1) % n; F.append((i * n + j, i * n + q, (i + 1) * n + q, (i + 1) * n + j)); k = isl[j]; UV.append([(k + U[i][j], hz), (k + U[i][j + 1], hz), (k + U[i + 1][j + 1], hz + dz), (k + U[i + 1][j], hz + dz)]); M.append(fin)
        hz += dz
    for i, sg, ok in ((0, -1, bouts[0]), (len(S) - 1, 1, bouts[1])):
        if ok: q = [i * n + j for j in range(n)][::sg]; F.append(tuple(q)); UV.append([(200 + 20 * sg + V[z][0], V[z][1]) for z in q]); M.append(fins[0 if i == 0 else -1])
    return Piece().ajoute(V, F, UV, M)


def soude(P, d=1e-5):
    """réunit les sommets confondus d'une même coque"""
    c = {}; ind = []; V = []
    for v in P.v:
        k = tuple(np.round(v / d).astype(int))
        if k not in c: c[k] = len(V); V.append(v)
        ind.append(c[k])
    q = Piece(); q.v = np.array(V); q.f = [tuple(ind[i] for i in f) for f in P.f]; q.uv = P.uv; q.m = P.m; return q


def mis(p, M): return lisse(p.T(M), getattr(p, "angle", 35.0))                    # déplace une pièce en gardant son angle de lissage


def regulier(P, r, n, pas, lmax=3.4, droits=False, fin=GAINE):
    """câble dont chaque anneau tourne du même angle (pas : degrés, ou fonction du point) ; les anneaux sont pris sur la courbe elle-même, entre les points calculés s'il le faut ; droits : les deux bouts droits restent exactement droits"""
    P = np.asarray(P, float); e = np.diff(P, axis=0); l = np.linalg.norm(e, axis=1); s = np.r_[0, np.cumsum(l)]; T = e / l[:, None]; t = np.degrees(np.arccos(np.clip((T[1:] * T[:-1]).sum(1), -1, 1))); c = 2 * t / (l[1:] + l[:-1]); c = np.r_[c[0], c, c[-1]]; D = np.vstack([T[:1], (P[2:] - P[:-2]) / (s[2:] - s[:-2])[:, None], T[-1:]])
    i = np.nonzero(t > .8)[0] + 1; a, b = (s[i[0]], s[i[-1]]) if droits else (0.0, s[-1]); g = np.linspace(a, b, 1500)
    def pt(x): k = np.clip(np.searchsorted(s, x, side="right") - 1, 0, len(l) - 1); h = l[k][:, None]; u = ((x - s[k]) / l[k])[:, None]; return (1 + 2 * u) * (1 - u) ** 2 * P[k] + u * (1 - u) ** 2 * h * D[k] + u * u * (3 - 2 * u) * P[k + 1] + u * u * (u - 1) * h * D[k + 1]
    d = np.maximum(np.interp(g, s, c) / (np.array([pas(q) for q in pt(g)]) if callable(pas) else pas), 1 / lmax); w = np.r_[0, np.cumsum((d[1:] + d[:-1]) / 2 * np.diff(g))]; m = max(1, int(round(w[-1]))); x = np.interp(np.arange(m + 1) * w[-1] / m, w, g)
    return balaye(pt(np.r_[0.0, x, s[-1]] if droits else x), r, n, fin)


def six_fendue(d=.30, h=.075, f=.034, fin="visserie"):
    """vis à tête hexagonale fendue, ouverte dessous : deux demi-têtes et le fond de la fente ; d : cote sur plats, base en z = 0"""
    r = d / math.sqrt(3); p = Piece()
    for s in (1, -1):
        Q = [(r * math.cos(a), s * r * math.sin(a)) for a in np.radians([60, 120])]; y = s * f / 2; x = r - abs(y) / math.tan(math.radians(60)); q = [(x, y), Q[0], Q[1], (-x, y)]; q = q if s > 0 else q[::-1]; t = [(a * .90, b * .90 if abs(b) > f else b) for a, b in q]; p = p + tendu([(-.02, q), (h - .022, q), (h, t)], fin, (False, True))
    x = r * .95; z = h * .5; return p + Piece().ajoute([(-x, -f / 2 - .004, z), (x, -f / 2 - .004, z), (x, f / 2 + .004, z), (-x, f / 2 + .004, z)], [(0, 1, 2, 3)], [[(-x, 0), (x, 0), (x, f), (-x, f)]], "fond_vis")


def six_pans_vis(d=.24, h=.15, fin="visserie", rondelle=True):
    """tête hexagonale, avec sa rondelle, ouverte dessous, base en z = 0 ; d : diamètre nominal"""
    z = .035 if rondelle else -.02; p = revolution([(z, 1.0 * d), (z + h - .03, 1.0 * d), (z + h, .86 * d), (z + h, 0)], 6, fin, seuil=20)
    return p + revolution([(-.02, 1.28 * d), (.030, 1.28 * d), (.045, 1.18 * d), (.045, 0)], 8, fin, seuil=30) if rondelle else p


def etoupe(r, n=12, h=.62, k=1.45, fin="plastique_noir", dome=True):
    """presse-étoupe nylon posé sur une tôle, base en z = 0, traversé par le câble de rayon r : écrou à six pans et chapeau bombé, pleins"""
    R = r * k + .10; p = revolution([(-.03, 0), (-.03, R * 1.12), (.20, R * 1.12), (.24, R * 1.03), (.24, 0)], 6, fin, seuil=20); return p + revolution([(.20, 0), (.20, R * .98), (h * .72, R * .98), (h, R * .74), (h, 0)], n, fin, seuil=40) if dome else p


# ================================================================== fiche MS25488
NL, NR_, NZ = C.CORPS["nez"]; TL, TR_, TZ = C.CORPS["tete"]; PL, PR_, PZ = C.CORPS["poignee"]; CL, CR_, CZ = C.CORPS["collet"]; EP = C.CORPS["epaule"]
DOUILLES = ((1.0, .250, .318), (0.0, .250, .318), (-1.0, .180, .248))            # abscisse, alésage, bord extérieur du laiton : négatif, positif, petite broche positive ; broches de l'avion Ø .42 et .31, longues de 1,41
FACE = .09                                                                       # retrait de la face avant ; le nez a une dépouille de 0,05 in de la tête vers l'avant, comme une pièce moulée : il entre sans toucher dans le blindage de la prise de l'avion
_a0 = math.degrees(math.atan2(NR_ - FACE, .5)); _q = [0, _a0 / 3, 2 * _a0 / 3, _a0, (_a0 + 90) / 2, 90]; ANG = _q[:-1] + [180 - a for a in _q[::-1]][:-1] + [180 + a for a in _q[:-1]] + [360 - a for a in _q[::-1]][:-1]      # vingt directions communes aux trois cellules de la face avant


def _bord(cx, t, l=NL - FACE, r=NR_ - FACE):
    """point du bord de la cellule centrée en cx (carré de 1 in de large, limité par l'ovale) dans la direction t (degrés)"""
    c, s = math.cos(math.radians(t)), math.sin(math.radians(t)); d = []; e = l - r
    if abs(c) > 1e-9:
        x = cx + math.copysign(.5, c)
        if abs(x) < 1.4: d.append(.5 / abs(c))
    if abs(s) > 1e-9:
        k = r / abs(s)
        if abs(cx + k * c) <= e + 1e-9: d.append(k)
    if cx: g = math.copysign(e, cx); b = (cx - g) * c; q = (cx - g) ** 2 - r * r; k = -b + math.sqrt(b * b - q); d += [k] if abs(cx + k * c) >= e - 1e-9 and (cx + k * c) * cx > 0 else []
    k = min(d); return (cx + k * c, k * s)


def ecarte(p, d, e=NL - NR_):
    """point de l'ovale repoussé de d vers l'extérieur"""
    x, y = p; g = min(max(x, -e), e); v = np.array([x - g, y]); v = v / max(np.linalg.norm(v), 1e-9); return (x + d * v[0], y + d * v[1])


def perce(cx, cy, B, A, R, r, prof, fin, z0=0.0, lev=.045):
    """cellule d'une face percée : du bord B (n points) au trou ; douille de laiton à lèvre biseautée, fond sombre ; vue de face, la normale sort vers -z"""
    n = len(B); c = [(math.cos(math.radians(a)), math.sin(math.radians(a))) for a in A]; an = lambda q, z: [(cx + q * x, cy + q * y, z) for x, y in c]; V = [(*b, z0) for b in B] + an(R, z0) + an(r, z0 + lev) + an(r, z0 + prof); F, UV, M = [], [], []; u = 20 + 5 * cx + 3 * cy; w = 2 * math.pi * r / n
    for i in range(n):
        j = (i + 1) % n; F += [(i, n + i, n + j, j), (n + i, 2 * n + i, 2 * n + j, n + j), (2 * n + i, 3 * n + i, 3 * n + j, 2 * n + j)]; UV += [[V[q][:2] for q in F[-3]], [(V[q][0] + 60, V[q][1]) for q in F[-2]], [(u + w * i, 4), (u + w * i, 4 + prof), (u + w * (i + 1), 4 + prof), (u + w * (i + 1), 4)]]; M += [fin, LAITON, LAITON]
    F.append(tuple(range(3 * n, 4 * n))[::-1]); UV.append([(80 + V[q][0], V[q][1]) for q in F[-1]]); M.append("interieur_noir"); return V, F, UV, M


def nez():
    """nez rouge d'une seule coque : face avant percée de trois douilles de laiton, flanc ovale, arrière noyé dans la tête"""
    P = Piece(); ext = {}
    for cx, r, R in DOUILLES:
        B = [_bord(cx, a) for a in ANG]; P.ajoute(*perce(cx, 0.0, B, ANG, R, r, 1.64, ROUGE, lev=.085))
        for b in B:
            if abs(abs(b[1]) - (NR_ - FACE)) < 1e-6 or abs(math.hypot(abs(b[0]) - (NL - NR_), b[1]) - (NR_ - FACE)) < 1e-6: ext[tuple(np.round(b, 6))] = b
    E = sorted(ext.values(), key=lambda q: math.atan2(q[1], q[0])); return soude(P + tendu([(0.0, E), (.05, [ecarte(q, FACE - .05) for q in E]), (NZ + .10, [ecarte(q, FACE) for q in E])], ROUGE, (False, True)))


def tete():
    """tête et poignée moulées : épaules biaises, arêtes rondes"""
    q = lambda l, h, r: cadre(l, h, r); return tendu([(NZ, q(TL - .07, TR_ - .07, .30)), (NZ + .02, q(TL - .02, TR_ - .02, .35)), (NZ + .07, q(TL, TR_, .37)), (TZ - .05, q(TL, TR_, .37)), (TZ + .06, q(TL - .035, TR_, .37)), (EP - .06, q(PL + .035, PR_, .37)), (EP + .06, q(PL, PR_, .37)), (PZ + .04, q(PL, PR_, .37))], ROUGE)


def collet():
    q = lambda d: cadre(CL - d, CR_ - d, .40 - d); return lisse(tendu([(PZ - .01, q(.05)), (PZ + .03, q(0)), (CZ - .04, q(0)), (CZ, q(.05))], JAUNE), 40)


def manchon_strie(n=16, cotes=5):
    """manchon de caoutchouc à grosses côtes, ovale contre la poignée, rond contre le câble"""
    z0, z1 = CZ - .06, C.CORPS["manchon"][2]; a0, a1 = C.CORPS["manchon"][:2]; pas = (z1 - z0 - .14) / cotes; S = [(z0, ovale(a0 - .02, .80, n))]
    for k in range(cotes):
        for f, creux in ((.16, 0), (.62, 0), (.86, .085)):
            z = z0 + .10 + (k + f) * pas; t = (z - z0) / (z1 - z0); a = a0 + (a1 - a0) * t; S.append((z, ovale(a - creux, (.80 + (a1 - .80) * t) - creux, n)))
    return lisse(tendu(S + [(z1, ovale(a1 - .05, a1 - .05, n))], CAOUT), 65)


def bagues(n=16): return lisse(somme([revolution([(a, R28 - .02), (a + .035, R28 + .095), (b - .035, R28 + .095), (b, R28 - .02)], n, JAUNE, ferme=True, seuil=50) for a, b in C.CORPS["bagues"]]), 50)


VIS_FICHE = ((.55, 1.95, 1), (-.55, 1.95, 1), (.95, 4.95, 1), (-.95, 4.95, 1), (0, 6.75, 1), (0, 8.05, 1), (0, 6.75, -1), (0, 8.05, -1))      # x, z, face : six têtes sur la face des repères, comme sur le modèle de la personne (les deux du nez juste derrière le bord du blindage de la prise de l'avion, qui s'arrête à 1,60 in), deux au dos de la poignée


def vis_fiche():
    p = Piece()
    for i, (x, z, s) in enumerate(VIS_FICHE): y = NR_ if z < NZ else TR_ if z < TZ else PR_; p = p + six_fendue().T(repere((x, s * y, z), (0, s, 0), (math.cos(.6 + 1.3 * i), 0, math.sin(.6 + 1.3 * i))))
    return lisse(p, 30)


def anneau():
    """anneau de traction en fil d'acier, dans un piton de la face visible du collet, pendant devant le manchon ; sur le flanc, il accrocherait les appuis du logement quand la fiche monte"""
    z = CZ - .16; o = np.array([0, CR_ + .15, z]); piton = tendu([(-.03, cadre(.11, .12, .04, 90)), (.22, cadre(.11, .12, .04, 90)), (.29, cadre(.06, .08, .03, 90))], "inox").T(repere((0, CR_ - .02, z), (0, 1, 0), (0, 0, 1))); u = norme(np.array([0, .06, 1.0])); R, r = .52, .055
    t = revolution([(r * math.sin(2 * math.pi * i / 5), R + r * math.cos(2 * math.pi * i / 5)) for i in range(5)], 14, "inox", ferme=True, seuil=100).T(repere(o + (R - .03) * u, np.cross((1, 0, 0), u), u)); return lisse(piton + t, 75)


# ================================================================== câble souple 28 V
def cable_28():
    """anneaux calculés avec les os (mouvement), forme branchée ; un anneau de plus noyé dans le manchon de la fiche"""
    F = C.fiche(1.0); bout = F[:3, 3] + (C.LF - 1.60) * F[:3, 2]; return lisse(balaye(np.vstack([C.ANNEAUX, bout]), R28, N28, GAINE, lg=22.0), 70)


# ================================================================== logement sur la face arrière
XL, AF = G.LOGE["x"] / IN, G.SORTIE["a"] / IN; HB, HT = G.LOGE["h"][0] / IN, G.LOGE["h"][1] / IN; ETAL = .079
LOGE = np.eye(4); LOGE[:3, 0], LOGE[:3, 1], LOGE[:3, 2], LOGE[:3, 3] = (-1, 0, 0), (0, 1, 0), (0, 0, -1), (XL, 0, AF)      # u vers la droite de celui qui regarde l'arrière, v en haut, w hors de la face
AX = AF - C.FICHE_A / IN; LJ = TL + .02 + .11 + ETAL; WL = AX + TR_ + .11 + ETAL + .03      # axe de la fiche hors de la face ; demi-largeur hors tout de l'étui ; dehors de ses lèvres
def H(z): return C.NEZ_H / IN - z                                                 # hauteur d'un point de la fiche rangée
def joue(s, u): return np.array([[0, 0, -1.0, u], [0, 1.0, 0, 0], [1.0, 0, 0, .03], [0, 0, 0, 1.0]])      # contour (w, v), épaisseur vers -u


def epaule_h(x): return H(EP) + .06 + (x - PL - .035) * (EP - TZ - .12) / (TL - PL - .07)      # hauteur de l'épaule biaise de la fiche rangée, à x du milieu


def logement():
    """étui de tôle de 2 mm : dos, deux joues échancrées, lèvres qui retiennent la tête, deux appuis inclinés sous les épaules"""
    e = ETAL; W = WL - .037; hb, hl, hh = H(EP) - .35, H(TZ) + 1.55, HT - .10; b_ = LJ - .005; p = bloc(adouci([(-b_, HB), (b_, HB), (b_, HT), (-b_, HT)], .35, 45), .012, .012 + e, .02, TOLE)      # dos à peine plus étroit que les joues : pas deux faces dans le même plan
    for s in (1, -1):
        p = p + bloc(adouci([(0, hb), (W, hb), (W, hl), (W * .52, hh), (0, hh)], [0, .22, .30, .45, 0], 45), 0, e, .02, TOLE).T(joue(s, s * LJ + (e if s < 0 else 0)))
        p = p + bloc(adouci([(0, hb + .22), (.36, hb + .30), (.36, hl - .38), (0, hl - .30)], [0, .10, .10, 0], 45), 0, e, .02, TOLE).T(np.array([[-s, 0, 0, s * (LJ - .02)], [0, 1, 0, 0], [0, 0, 1, WL - e], [0, 0, 0, 1.0]]))
        a, b = (np.array([x, epaule_h(x) - .03]) for x in (CL + .07, LJ - e + .02)); q = [tuple(a), tuple(b), tuple(b + [0, -.30]), tuple(a + [0, -.30])]; p = p + bloc([(s * x, y) for x, y in q], .05, W - .02, .02, TOLE)
    return lisse(p, 30)


def doublure():
    e, t = ETAL, .10; W = WL - .03 - e; hl, hh = H(TZ) + 1.45, HT - .95; h0 = H(TZ) + .23; d = AX - TR_ - .012; p = bloc(adouci([(-LJ + e + .01, h0), (LJ - e - .01, h0), (LJ - e - .01, hh), (-LJ + e + .01, hh)], .12, 90), .08, d, .02, CAOUT)
    for s in (1, -1): p = p + bloc(adouci([(d - .05, h0), (W, h0), (W, hl), (W * .52, hh - .1), (d - .05, hh - .1)], [0, .10, .25, .30, 0], 90), 0, t, .02, CAOUT).T(joue(s, s * (LJ - e + .006) + (t if s < 0 else 0)))
    return lisse(p, 30)


BOULONS_LOGE = [(s * (LJ - .40), h / IN) for s in (1, -1) for h in (492.0, 706.0)]
PIVOT = np.array([(XL - C.LOQUET[0]), C.LOQUET[1]]); L_LOQ = 2 * PIVOT[0]          # axe du loquet dans le repère du logement ; portée jusqu'au bouton de l'autre lèvre


def loquet():
    """barrette zinguée à bout relevé, tournant sur sa vis : fermée, elle barre la tête de la fiche"""
    w = WL + .035; b = bloc([(PIVOT[0] - x, PIVOT[1] + y) for x, y in cadre(L_LOQ / 2 + .24, .235, .23, 45, L_LOQ / 2 + .01)][::-1], w, w + .075, .02, ZINC); return lisse(b + six_pans_bas(.13, .13).T(tra(PIVOT[0], PIVOT[1], w + .06)) + revolution([(w + .06, 0), (w + .06, .10), (w + .31, .135), (w + .36, .10), (w + .36, 0)], 8, CAOUT, seuil=50).T(tra(PIVOT[0] - L_LOQ, PIVOT[1], 0)), 35)


def six_pans_bas(d, h, fin="visserie"): return revolution([(0, 0), (0, d), (h - .03, d), (h, .86 * d), (h, 0)], 6, fin, seuil=20)


def entretoises():
    """entretoises soudées sur les deux lèvres : axe et appui du loquet"""
    return lisse(somme([revolution([(WL - .02, 0), (WL - .02, .17), (WL + .033, .15), (WL + .033, 0)], 6, ZINC, seuil=50).T(tra(x, PIVOT[1], 0)) for x in (PIVOT[0], PIVOT[0] - L_LOQ)]), 40)


# ------------------------------------------------------------------ capuchon du nez, pendu à côté du logement
CAP = np.array([36.0, 610.0]) / IN                                                # place du piton sur la face arrière (x, h) [E]


def capuchon():
    """capuchon de caoutchouc du nez, creux, ouvert vers le bas, avec sa languette percée"""
    q = lambda d: cadre(NL + d, NR_ + d, NR_ + d - .01, 30); z = 1.0
    p = tendu([(.55, q(-.03)), (0, q(.012)), (0, q(.13)), (.20, q(.13)), (.235, q(.085)), (1.44, q(.075)), (1.54, q(-.03))], [CAOUT] * 6)
    return lisse(p + tendu([(1.50, cadre(.26, .075, .06, 90)), (1.80, cadre(.24, .07, .06, 90)), (1.93, cadre(.13, .06, .05, 90))], CAOUT), 45)


def pose_capuchon():
    M = np.eye(4); w = NR_ + .15; M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = (-1, 0, 0), (0, 0, -1), (0, 1, 0), (CAP[0], CAP[1] - 1.18 - 1.80, AF - w); return M


def cordon():
    """boucle de cordon noir entre le piton de la tôle et la languette du capuchon"""
    x, h = CAP; w = NR_ + .15; a, b = np.array([x, h - .10, AF - .30]), np.array([x, h - 1.22, AF - w]); n = 5; P = [a + (b - a) * t + np.array([.16 * math.sin(math.pi * t) * s, 0, -.05 * math.sin(math.pi * t)]) for s, T in ((1, np.linspace(0, 1, n)[:-1]), (-1, np.linspace(1, 0, n)[:-1])) for t in T]
    P = np.array(P); P[0] += [0, .05, 0]; P[n - 1] -= [0, .05, 0]; return lisse(balaye(np.vstack([P, P[:1]]), .055, 5, CAOUT), 80)


def piton():
    """piton à œil vissé dans la tôle"""
    M = repere((CAP[0], CAP[1], AF), (0, 0, -1), (0, 1, 0)); p = revolution([(-.02, .17), (.05, .17), (.07, .14), (.07, 0)], 7, ZINC, seuil=40); return lisse((p + revolution([(.05, .06), (.20, .05)], 5, ZINC, seuil=40) + revolution([(.035 * math.sin(k), .115 + .035 * math.cos(k)) for k in np.arange(4) * math.pi / 2], 6, ZINC, ferme=True, seuil=100).T(repere((0, 0, .30), (1, 0, 0), (0, 0, 1)))).T(M), 60)


# ================================================================== passe-câble
PASSE = repere(G.BOUCHE, G.DIR_BOUCHE, (0, 1, 0))                                # z = 0 au nu de la face arrière, z > 0 vers l'extérieur


def passe_cable(n=22):
    """presse-étoupe de caoutchouc : corps qui traverse le trou, trois gradins souples et lèvre ; l'alésage serre le câble à la tôle et s'évase un peu au bout"""
    g, r = C.GUIDE, R28; return lisse(revolution([(-.30, r + .030), (-.30, 1.30), (.17, 1.34), (.40, 1.22), (.44, 1.08), (.66, 1.00), (.70, .90), (g - .10, .83), (g, r + .15), (g - .02, r + .085), (.30, r + .030)], n, CAOUT, ferme=True, seuil=50), 42)


def bague_vissee(n=28):
    """bague zinguée et son joint de caoutchouc, une seule coque ; rayon limité par l'étiquette « 28 V DC » posée juste au-dessus"""
    return lisse(revolution([(.012, 1.46), (.012, 1.69), (.095, 1.69), (.095, 1.725), (.18, 1.725), (.215, 1.69), (.215, 1.38)], n, fins=[CAOUT, CAOUT] + [ZINC] * 4 + [CAOUT], ferme=True, seuil=30), 35)


def vis_passe(): return lisse(somme([six_pans_vis(.135, .11, rondelle=False).T(tra(1.555 * math.cos(a), 1.555 * math.sin(a), .215)) for a in np.radians(np.arange(6) * 60 + 30)]), 30)


def manchon_interieur(n=10, k=1):
    """manchon souple derrière la tôle : le câble y entre depuis le rouleau ; contre-écrou contre la tôle"""
    r = R28F; L0, L1 = .34, C.FOND + .16; w = [(-.25, r + .035), (-.25, .96)]
    for i in range(k): a = L0 + (L1 - L0 - .12) * i / k; b = L0 + (L1 - L0 - .12) * (i + .62) / k; w += [(-a - .04, .97 - .04 * i), (-b, .97 - .04 * i), (-b - .08, .87 - .04 * i)]
    p = revolution((w[:-1] + [(-L1, r + .07), (-L1, r + .012)])[::-1], n, CAOUT, ferme=True, seuil=40); return lisse(p + revolution([(-.36, 1.20), (-.36, 1.66), (-.32, 1.70), (-.10, 1.70), (-.10, 1.20)], 6, ZINC, ferme=True, seuil=20), 45)


# ================================================================== câble alternatif, bac gauche
F6 = np.eye(4); F6[:3, 0], F6[:3, 1], F6[:3, 2], F6[:3, 3] = (0, 0, 1), (1, 0, 0), (0, -1, 0), C.ALT_FICHE      # fiche à six contacts : x local le long de a, y local vers la gauche, z local vers le bas ; origine au centre de la face
AV_G = min(G.BAC_G["a"][1], G.ARCEAU_AV["a"] - G.ARCEAU_AV["d"] / 2 - 1.6)        # bout avant du bac gauche, juste derrière l'arceau : même calcul que le module carrosserie
L6, E6 = 45.0 / IN, 25.5 / IN                                                     # demi-longueur et demi-épaisseur de son corps [E]
CONTACTS = [(x, y, (.255, .190) if not (y < 0 and x > -1) else (.180, .125)) for x in (-1.12, 0.0, 1.12) for y in (.44, -.44)]      # trois phases et le neutre, puis deux petits contacts de commande ; bord et alésage


def fiche_six():
    """fiche à six douilles, corps noir moulé : cuvette de la face, tête, taille, manchon strié"""
    q = lambda l, h, r: cadre(l, h, r, 30); P = Piece(); X = [-1.63, -.56, .56, 1.63]; Y = [-.87, 0.0, .87]; A = np.arange(8) * 45.0
    for x, y, (R, r) in CONTACTS:
        i, j = [k for k in range(3) if X[k] < x < X[k + 1]][0], 0 if y < 0 else 1; x0, x1, y0, y1 = X[i], X[i + 1], Y[j], Y[j + 1]; P.ajoute(*perce(x, y, [(x1, y), (x1, y1), (x, y1), (x0, y1), (x0, y), (x0, y0), (x, y0), (x1, y0)], A, R, r, .45, CAOUT, .06, .080))
    xs = [X[0], -1.12, X[1], 0.0, X[2], 1.12, X[3]]; ys = [Y[0], -.44, 0.0, .44, Y[2]]; E = [(x, ys[0]) for x in xs[:-1]] + [(xs[-1], y) for y in ys[:-1]] + [(x, ys[-1]) for x in xs[:0:-1]] + [(xs[0], y) for y in ys[:0:-1]]; p = soude(P + tendu([(.06, E), (.55, E)], CAOUT, (False, True)))
    p = p + tendu([(.58, q(1.655, .885, .20)), (.0, q(1.665, .895, .21)), (.0, q(L6 - .045, E6 - .045, .28)), (.045, q(L6, E6, .32)), (2.05, q(L6, E6, .32)), (2.22, q(L6 - .12, E6 - .10, .30)), (4.6, q(1.42, .84, .34)), (5.9, q(.90, .70, .40))], CAOUT)
    return lisse(p + revolution([(5.85, 0), (5.85, .66), (6.50, .60), (7.24, R20 + .06), (7.24, 0)], 10, CAOUT, seuil=60), 45)      # manchon lisse : au fond du bac, jamais vu de près


def bride_six():
    """bride de feuillard zingué autour de la taille de la fiche, vissée sur la paroi avant du bac gauche, sous son rebord incliné"""
    af = (AV_G - G.BAC_G["ep"]) / IN - .012; l, h = .897, 1.592; x0, a0 = C.ALT_FICHE[0], C.ALT_FICHE[2]; e = .06; hc = C.ALT_FICHE[1] - 84.0 / IN; w = .36; o = .46
    c = adouci([(x0 - l - o, af - e), (x0 - l - e, af - e), (x0 - l - e, a0 - h - e), (x0 + l + e, a0 - h - e), (x0 + l + e, af - e), (x0 + l + o, af - e), (x0 + l + o, af), (x0 + l, af), (x0 + l, a0 - h), (x0 - l, a0 - h), (x0 - l, af), (x0 - l - o, af)], [0, .0, .34, .34, .0, 0, 0, .0, .28, .28, .0, 0], 30)
    return lisse(extrusion(c, 0, 2 * w, fin=ZINC).T(np.array([[1, 0, 0, 0], [0, 0, 1, hc - w], [0, 1, 0, 0], [0, 0, 0, 1.0]])), 32), [(x0 + s * (l + .27), hc, af - e) for s in (1, -1)]


def raccord_coude():
    """raccord coudé sur la paroi intérieure du bac gauche : le câble en sort vers le haut"""
    x0 = (G.BAC_G["x"][0] + G.BAC_G["ep"]) / IN + .012; x, h, a = C.ALT_RACCORD; hc = h - 1.02; p = revolution([(-.02, 0), (-.02, .70), (.18, .70), (.22, .64), (.22, 0)], 6, "plastique_noir", seuil=20).T(repere((x0, hc, a), (1, 0, 0), (0, 0, 1)))
    c = balaye(coude([(x0 + .10, hc, a), (x, hc, a), (x, h - .28, a)], .55, 45), .52, 10, "plastique_noir"); return p + c + revolution([(0, 0), (0, .62), (.30, .62), (.40, .50), (.40, 0)], 6, "plastique_noir", seuil=20).T(repere((x, h - .38, a), (0, 1, 0), (0, 0, 1))), hc


# ================================================================== étiquettes et lignes peintes
def _point(x, y, z): return tuple(float(q) for q in (C.FICHE_REPOS @ np.array([x, y, z, 1.0]))[:3])
def _dir(*v): return tuple(float(q) for q in C.FICHE_REPOS[:3, :3] @ np.array(v, float))
def _haut_arche(P):
    """point du dessus de l'arche arrière, côté de celui qui regarde de derrière, et sa normale"""
    i = int(np.argmax(P[:, 1])); t = norme(P[i + 1] - P[i - 1]); n = np.array([0, .78, -.62]); n = norme(n - (n @ t) * t); return P[i] + R28 * n, n, t if t[0] < 0 else -t


_o, _n, _t = _haut_arche(C.ROULEAU["arche_1"])
DECORS = [dict(nom="gb23_cab_reperes", sur="CAB_FICHE_CORPS", o=_point(0, NR_, .38), n=_dir(0, 1, 0), x=_dir(-1, 0, 0), l=1.84, h=.36, libelle="Repères de la fiche : moins, plus, plus", ref="[M] modèle de la personne"),
          dict(nom="gb23_cab_28v", sur="CAB_FICHE_CORPS", o=_point(0, NR_, 3.10), n=_dir(0, 1, 0), x=_dir(1, 0, 0), l=1.70, h=.46, libelle="Marquage 28 V DC du corps de la fiche", ref="[E]"),
          dict(nom="gb23_cab_gaine", sur="CAB_ROULEAU_HAUT", o=tuple(_o), n=tuple(_n), x=tuple(_t), l=3.60, h=.34, leve=.030, pas=(.36, .17), libelle="Marquage discret de la gaine", ref="[O] 28 V, 8 m ; place [E]"),
          dict(nom="gb23_cab_400hz", sur="CAB_ALT_FICHE", o=tuple(C.ALT_FICHE + [E6, -1.10, 0]), n=(1, 0, 0), x=(0, 0, -1), l=2.60, h=1.05, libelle="Marquage de la fiche alternative : 115/200 V, 400 Hz", ref="[O] tension et fréquence ; place [E]")]
_nl = lambda z: NL - .05 * (1 - z / (NZ + .10)); _l = [(_nl(z), z) for z in (.06, 1.2, 2.7, 4.28)] + [ (TL - .02, 4.33), (TL, 4.45), (TL, 5.84), ((TL + PL) / 2, (TZ + EP) / 2), (PL, 7.02), (PL, 8.70)]
LIGNES = [dict(genre="joint", largeur=.045, P=[_point(s * x, 0, z) for x, z in _l]) for s in (1, -1)] + [dict(genre="joint", largeur=.045, P=[_point(x, 0, 0) for x in s]) for s in ((NL - FACE, 1.33), (.66, .34), (-.34, -.73), (-1.26, -NL + FACE))]      # plan de joint des deux coques rouges, face avant comprise


# ================================================================== liste
def pieces():
    L = []; F = C.FICHE_REPOS; O = dict(ouvert=1)                                 # vis : tête creuse posée sur la pièce, dessous ouvert, jamais visible
    def a(nom, p, os_, libelle, ref="[E]", ecl=(0, 0, 0), **k): L.append(dict(p=p, nom=nom, os_=os_, libelle=libelle, ref=ref, eclate=ecl, atlas="N", **k))
    # --- câble souple
    a("CAB_CABLE_28V", cable_28(), "CABLE", "Câble de sortie 28 V, un seul câble rond de 30 mm sous gaine de caoutchouc : il sort du bac et pend jusqu'à l'avion", "[O] longueur 8 m, [E] diamètre", densite=.6)
    # --- fiche
    fic = lambda nom, p, lib, ref, e, **k: a(nom, mis(p, F), "FICHE", lib, ref, tuple(float(q) for q in F[:3, :3] @ np.array(e, float)), **k)
    fic("CAB_FICHE_CORPS", lisse(nez() + tete(), 50), "Corps rouge de la fiche MS25488, moulé en deux coques, et ses trois douilles de laiton : négatif, positif, petite broche de commande", "[M] [O] MS25488", (0, 0, 0), densite=1.5)
    fic("CAB_FICHE_COLLET", collet(), "Épaulement jaune de la fiche", "[M]", (0, 0, 2.5)); fic("CAB_FICHE_MANCHON", manchon_strie(), "Manchon de caoutchouc strié, retient le câble à la sortie de la fiche", "[M]", (0, 0, 5)); fic("CAB_FICHE_BAGUES", bagues(), "Deux bagues jaunes de repérage du câble", "[M]", (0, 0, 8))
    fic("CAB_FICHE_VIS", vis_fiche(), "Huit vis hexagonales fendues qui assemblent les deux coques", "[M] six visibles, [E] deux au dos", (0, 3, 0), niv=1, **O); fic("CAB_FICHE_ANNEAU", anneau(), "Anneau de traction : on débranche sans tirer sur le câble", "[E]", (0, -3, 3))
    # --- logement
    log = lambda nom, p, lib, ref, w, os_="CHARIOT", **k: a(nom, mis(p, LOGE), os_, lib, ref, (0, 0, -w), **k)
    log("CAB_LOGE_ETUI", logement(), "Logement de la fiche : étui de tôle noire boulonné sur la face arrière du bac", "[E]", 5); log("CAB_LOGE_DOUBLURE", doublure(), "Doublure de caoutchouc du logement", "[E]", 8, densite=.5); log("CAB_LOGE_BOULONS", lisse(somme([six_pans_vis(.12, .10, rondelle=v < HB + 1).T(tra(u, v, .091)) for u, v in BOULONS_LOGE]), 30), "Boulons du logement", "[E]", 11, niv=1, **O)
    log("CAB_LOGE_ENTRETOISES", entretoises(), "Axe et butée du loquet, soudés sur les lèvres du logement", "[E]", 9); log("CAB_LOGE_LOQUET", loquet(), "Loquet pivotant qui retient la fiche rangée : un quart de tour et il pend", "[E]", 14, "LOQUET_FICHE")
    a("CAB_CAPUCHON", mis(capuchon(), pose_capuchon()), "CHARIOT", "Capuchon de caoutchouc du nez de la fiche : il reste au logement", "[E]", (0, -3, -7)); a("CAB_CAPUCHON_CORDON", cordon(), "CHARIOT", "Cordon du capuchon", "[E]", (0, 0, -6)); a("CAB_CAPUCHON_PITON", piton(), "CHARIOT", "Piton du cordon, vissé dans la tôle", "[E]", (0, 2, -5), niv=1, **O)
    # --- passe-câble
    pas = lambda nom, p, lib, ref, w, **k: a(nom, mis(p, PASSE), "CHARIOT", lib, ref, (0, 0, -w), **k)
    pas("CAB_PASSE_CABLE", passe_cable(), "Presse-étoupe de caoutchouc du câble 28 V", "[M]", 6); pas("CAB_PASSE_BAGUE", bague_vissee(), "Bague vissée du presse-étoupe et son joint", "[E]", 9); pas("CAB_PASSE_VIS", vis_passe(), "Six vis de la bague", "[E]", 12, niv=1, **O); pas("CAB_PASSE_MANCHON", manchon_interieur(), "Manchon souple et contre-écrou, à l'intérieur du bac : guident le câble qui se déroule", "[E]", -5, densite=.5)
    # --- rouleau du grand bac
    R = C.ROULEAU; a("CAB_ROULEAU_FOND", lisse(regulier(R["rouleau_a"], R28F, NF, PAS_FOND, droits=True) + regulier(R["rouleau_u"], R28F, NF, PAS_FOND, droits=True) + regulier(R["rouleau_x"], R28F, NF, PAS_FOND, droits=True), 70), "CHARIOT", "Câble 28 V lové dans le grand bac : arrivée du pupitre, deux tours au fond, montées, départ vers le presse-étoupe", "[M] [P]", (0, 14, 0), densite=.45)
    a("CAB_ROULEAU_HAUT", lisse(regulier(R["arche_1"], R28, NR, 9.7, droits=True) + regulier(R["arche_2"], R28, NR, 9.7, droits=True), 70), "ROULEAU", "Deux boucles du dessus, qui dépassent du bac : elles s'enfoncent quand le câble se déroule", "[M] [P]", (0, 20, 0), densite=.7)
    y = np.array([*R["rouleau_a"][0][:2], 0]); av, ca = G.BAC["a"][1] / IN, G.PUPITRE["a"][0] / IN; p = etoupe(R28F, 12, .80).T(repere(y + [0, 0, av - .079 - .012], (0, 0, -1), (0, 1, 0))) + etoupe(R28F, dome=False).T(repere(y + [0, 0, av + .012], (0, 0, 1), (0, 1, 0))) + etoupe(R28F, dome=False).T(repere(y + [0, 0, ca - .012], (0, 0, -1), (0, 1, 0)))
    a("CAB_ROULEAU_ETOUPES", lisse(p, 40), "CHARIOT", "Presse-étoupes du câble 28 V entre le caisson du pupitre et le grand bac", "[E]", (0, 8, 4)); a("CAB_ROULEAU_ARRIVEE", lisse(balaye([y + [0, 0, av - .10], y + [0, 0, ca + .10]], R28F, 12, GAINE), 70), "CHARIOT", "Arrivée du câble 28 V depuis le contacteur du pupitre", "[E]", (0, 8, 2))
    # --- câble alternatif
    a("CAB_ALT_CABLE", lisse(regulier(C.ALTERNATIF, R20, N20, lambda p: 10.8 if p[1] > 23.2 else 29.0), 70), "CHARIOT", "Câble alternatif 115/200 V de 20 mm, deux boucles dressées dans le bac gauche", "[P] [E] diamètre", (9, 8, 0), densite=.6)
    a("CAB_ALT_FICHE", mis(fiche_six(), F6), "CHARIOT", "Fiche à six contacts du câble alternatif, tête en haut : trois phases, neutre et deux petits contacts", "[O] MS90362 ; dessin [E]", (12, 10, 0)); p, vb = bride_six(); a("CAB_ALT_BRIDE", p, "CHARIOT", "Bride zinguée qui tient la fiche alternative", "[E]", (14, 6, 4), densite=.6)
    a("CAB_ALT_VIS", lisse(somme([six_pans_vis(.11, .10, rondelle=False).T(repere(q, (0, 0, -1), (0, 1, 0))) for q in vb]), 30), "CHARIOT", "Vis de la bride", "[E]", (14, 6, 0), niv=1, **O)
    p, hc = raccord_coude(); xi, xc = G.BAC_G["x"][0] / IN, G.PUPITRE["x"][1] / IN; q = np.array([0, hc, C.ALT_RACCORD[2]]); p = p + etoupe(R20, dome=False, k=1.3).T(repere(q + [xi - .012, 0, 0], (-1, 0, 0), (0, 1, 0))) + etoupe(R20, 12, .50, k=1.3).T(repere(q + [xc + .012, 0, 0], (1, 0, 0), (0, 1, 0)))
    a("CAB_ALT_ETOUPES", lisse(p, 40), "CHARIOT", "Raccord coudé et presse-étoupes du câble alternatif, entre le caisson du pupitre et le bac gauche", "[E]", (7, 4, 0)); a("CAB_ALT_ARRIVEE", lisse(balaye([q + [xc - .10, 0, 0], q + [xi + .10, 0, 0]], R20 - .008, N20, GAINE), 70), "CHARIOT", "Arrivée du câble alternatif depuis le contacteur 400 Hz", "[E]", (6, 4, 0))
    n = {d["nom"]: sum(len(f) - 2 for f in d["p"].f) for d in L}; print("   triangles :", n, "total", sum(n.values()), "/", BUDGET["cable"]); return L
