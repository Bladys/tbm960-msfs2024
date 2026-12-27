# -*- coding: utf-8 -*-
"""Pupitre du groupe de parc Guinault GB2/3 : caisson de tôle, face des commandes, quatre cadrans à aiguille, boutons lumineux, clé, compteur d'heures, arrêt d'urgence, couvercle transparent.

Disposition de la face : modèle fourni par la personne (fourni_01, fourni_02, quart haut gauche de GB23_ALBD) ; construction (couvercle vissé, vis du pourtour, plaque du dessus, joue repliée) : photo_gb23.
Longueurs en MILLIMÈTRES dans les fonctions, converties en pouces à la sortie. Repères : F face des commandes (u, v, d), B bandeau vertical (a, h, d), H dessus (a, x, d), S profil (x, h, a).
Places, cadrans, courses et tailles d'étiquettes : mouv_gb23_pupitre (une seule table pour la pièce, le dessin et l'aiguille)."""
import math
import numpy as np
from geo import *
from formes import repere, bloc, adouci, rentre, norme
import cotes_gb23 as G
import mouv_gb23_pupitre as MV

K = 1.0 / G.IN; NOIR, JAUNE, PLAST = "gb_noir", "gb_jaune", "plastique_noir"
A0, A1 = G.PUPITRE["a"]; X0, X1 = G.PUPITRE["x"]; HB, HT = G.PUPITRE["h_bas"], G.PUPITRE["h_haut"]; LF, HF = G.L_FACE, G.H_FACE


# ================================================================== outils : contours et solides en millimètres
def xy(C): return [(float(x) * K, float(y) * K) for x, y in C]


def cadre(x0, x1, y0, y1, r=4.0, k=2):
    """rectangle à coins ronds, sens direct, k + 1 points par coin ; r : un rayon ou un par coin (bas gauche, bas droite, haut droite, haut gauche)"""
    r = list(r) if hasattr(r, "__len__") else [r] * 4; C = []
    for i, (cx, cy, sx, sy) in enumerate(((x0, y0, 1, 1), (x1, y0, -1, 1), (x1, y1, -1, -1), (x0, y1, 1, -1))):
        q = r[i]; C += [(cx + sx * q + q * math.cos(math.radians(180 + 90 * (i + j / k))), cy + sy * q + q * math.sin(math.radians(180 + 90 * (i + j / k)))) for j in range(k + 1)] if q else [(cx, cy)]
    return np.array(C, float)


def carre(c, r, k=2): return cadre(-c, c, -c, c, r, k)
def rv(profil, n=32, fin=PLAST, **k): return revolution([(z * K, r * K) for z, r in profil], n, fin, **k)
def bl(C, z0, z1, c=1.0, fin=NOIR, bas=0.0, trous=(), fin_haut=None): return bloc(xy(C), z0 * K, z1 * K, c * K, fin, bas * K, [xy(t) for t in trous], fin_haut)
def bo(x, y, z, fin=NOIR): return boite([v * K for v in x], [v * K for v in y], [v * K for v in z], fin)
def dep(x=0.0, y=0.0, z=0.0): return tra(x * K, y * K, z * K)
def niveau(C, z): return np.c_[np.asarray(C, float), np.full(len(C), float(z))]


def loft(L, fin=NOIR, fins=None, bouts=True, lg=26.0):
    """coque sur une suite de contours (k, 3) en mm, fermée aux deux bouts ; UV en pouces, îlots de lg au plus"""
    L = [np.asarray(c, float) * K for c in L]; k, n = len(L[0]), len(L); F, UV, M = [], [], []; e = np.max([np.linalg.norm(np.roll(c, -1, 0) - c, axis=1) for c in L], axis=0); arc, ilot = np.zeros(k), np.zeros(k, int); s = b = 0
    for i in range(k):
        if s + e[i] > lg and s > 0: s = 0; b += 1
        arc[i], ilot[i] = s, b; s += e[i]
    h = 0.0
    for a in range(n - 1):
        l = max(float(np.linalg.norm(L[a + 1] - L[a], axis=1).mean()), 1e-4)
        for i in range(k): j = (i + 1) % k; x = 60.0 * ilot[i] + arc[i]; F.append((a * k + i, a * k + j, (a + 1) * k + j, (a + 1) * k + i)); UV.append([(x, h), (x + e[i], h), (x + e[i], h + l), (x, h + l)]); M.append(fins[a] if fins else fin)
        h += l
    for a, g in ((0, -1), (n - 1, 1)) if bouts else ():
        c = L[a] - L[a].mean(0); u = norme(c[0]); w = norme(np.cross(np.cross(c[0], c[k // 4]), u)); f = tuple(a * k + i for i in range(k))[::g]; F.append(f); UV.append([(-3000.0 * g + float(c[i - a * k] @ u), float(c[i - a * k] @ w)) for i in f]); M.append((fins[0] if a == 0 else fins[-1]) if fins else fin)
    return Piece().ajoute(np.concatenate(L), F, UV, M)


_TOUR = [(math.cos(math.radians(30 * i)), math.sin(math.radians(30 * i))) for i in range(12)]; _SIX = [(c * q, e * q) for i, (c, e) in enumerate(_TOUR) for q in ((1.0, math.cos(math.radians(30)))[i % 2],)]      # cercle et six pans de douze points


def vis(r=3.5, h=2.2, fin="visserie"):
    """vis à tête bombée à six pans creux ; ouverte dessous"""
    c = lambda C, q, z: niveau(np.array(C) * q, z); L = [c(_TOUR, r, -.5), c(_TOUR, r, .20 * h), c(_TOUR, .80 * r, .73 * h), c(_SIX, .43 * r, h), c(_SIX, .43 * r, .25 * h)]; p = loft(L, fins=[fin] * 3 + ["fond_vis"])
    g = [i for i, q in enumerate(p.f) if not (len(q) == 12 and max(q) < 12)]; p.f, p.uv, p.m = [p.f[i] for i in g], [p.uv[i] for i in g], [p.m[i] for i in g]; return p


def dome(r=3.0, h=1.7, n=8, fin="visserie"): return rv([(-.6, r), (.45 * h, r), (h, .5 * r), (h, 0)], n, fin, seuil=60)      # petite tête lisse, ouverte dessous
def pan(l, h, z, fin): return Piece().ajoute(np.array([(-l, -h, z), (l, -h, z), (l, h, z), (-l, h, z)]) * K, [(0, 1, 2, 3)], [[(-l * K, -h * K), (l * K, -h * K), (l * K, h * K), (-l * K, h * K)]], fin)      # un seul carreau tourné vers +Z, demi-côtés l et h
def seme(p, M, pts): return somme([p.T(M @ dep(*q)) for q in pts])


# ================================================================== repères
F = repere(G.face(0, 0), G.N_FACE, G.U_FACE); B = repere(G.pt(G.FACE_BAS[0], 0, 0), (-1, 0, 0), (0, 0, 1)); H = repere(G.pt(0, HT, 0), (0, 1, 0), (0, 0, 1)); S = repere((0, 0, 0), (0, 0, 1), (1, 0, 0)); DOS = repere(G.pt(X1, 0, 0), (1, 0, 0), (0, 0, -1))      # dos : (-a, h, d)
def pl(v, d=0.0): return np.array([G.FACE_BAS[0], G.FACE_BAS[1]]) + v * G.V_FACE[:2] + d * G.N_FACE[:2]      # profil de la face : (x, h) en mm
def a_x(x, d): return pl((x - pl(0, d)[0]) / G.V_FACE[0], d)                     # point de la pente (décalée de d) à l'abscisse x
def a_h(h, d): return pl((h - pl(0, d)[1]) / G.V_FACE[1], d)


# ================================================================== tôlerie
RET = 1.6                                                                         # les joues noires et le dessus débordent du corps jaune de cette épaisseur de tôle
RET_AV = 7.0                                                                      # flanc avant du corps jaune (a 63) : il laisse 3 mm au tube de l'arceau avant (a 66 à 96) ; sur le plan, ce flanc est vers a 64
X_DESSUS = G.FACE_HAUT[0] + 4.5                                                   # bord avant du dessus jaune


def caisson():
    """corps jaune fermé : flancs, dos, dessous ; persienne de cinq lames au dos"""
    b = a_x(X0 + 4, -6.0); C = adouci([(X0 + 4, HB + .8), (X1 - RET, HB + .8), (X1 - RET, HT - 3), tuple(a_h(HT - 3, -6.0)), tuple(b)], [3, 5, 3, 0, 3], 45); p = bl(C, A0 + RET, A1 - RET_AV, 1.0, JAUNE, 1.0).T(S)
    t = [(-1.0, -5.5), (4.6, -5.5), (5.2, -4.6), (-1.0, 6.0)]; lame = extrusion(xy(t), -45 * K, 45 * K, (), JAUNE).T(rot("Y", -90))      # lame : profil (d, h), extrudé le long de a
    return p + seme(lame, DOS, [(85, h, -RET) for h in (556, 572, 588, 604, 620)])


def dessus():
    """couvercle jaune du caisson, à retours pliés de 18 mm sur les flancs et le dos"""
    C = cadre(A0, A1, X_DESSUS, X1, (3.2, 3.2, 6, 6)); return loft([niveau(C, -18), niveau(C, -2.6), niveau(rentre(C, .8), -.8), niveau(rentre(C, 2.6), 0)], JAUNE).T(H)


def encadrement():
    """tôle noire pliée qui entoure la face : joues de 22 mm sur les flancs, pli vertical du bandeau, pied fermé"""
    x = X_DESSUS - 1.0; bas, y = HB - .4, a_x(-268.0, -24.0); C = [(X0 + 2, bas), (-222, bas), (-222, HB + 36), (-268, HB + 36), tuple(y), tuple(a_x(x, -24.0)), tuple(a_x(x, -2.2)), tuple(a_x(X0 + 2, -2.2))]
    return bl(adouci(C, [3, 2.5, 2.5, 4, 4, 0, 2, 4], 45), A0, A1, 1.3, NOIR, 1.3).T(S)


def presse_etoupes():
    """deux presse-étoupes sous le caisson pour les gaines du moteur ; ouverture de 25 mm, écrou à dôme"""
    p = Piece(); six = [(17.3 * math.cos(math.radians(60 * i)), 17.3 * math.sin(math.radians(60 * i))) for i in range(6)]
    for x, a in ((-150, -120), (0, -60)): M = repere(G.pt(x, HB, a), (0, -1, 0), (0, 0, 1)); p = p + bl(six, -1.4, 7, 1.2, PLAST).T(M) + rv([(6.4, 0), (6.4, 15.0), (19, 15.0), (22, 13.8), (22, 12.7), (11, 12.7), (11, 0)], 14, PLAST).T(M)
    return p


# ================================================================== cadrans
def cadran(nom):
    """boîtier carré noir, fond blanc creusé de 4 mm"""
    c, f, h = MV.COTE / 2, MV.D_FOND, MV.D_CADRE; M = F @ dep(*MV.CADRANS[nom]["c"]); q = lambda e, r, z: niveau(carre(c - e, r), z)
    return (loft([q(0, 3, -.6), q(0, 3, h - .9), q(.9, 2.4, h), q(2.5, 1.6, h), q(3.1, 1.3, f - .6)], PLAST) + bo((-c + 2.6, c - 2.6), (-c + 2.6, c - 2.6), (f - 1.1, f), "gb_cadran")).T(M)


def glaces():
    """glaces des quatre cadrans et du compteur d'heures : une seule surface chacune, les bords sont pris dans le cadre"""
    c = MV.COTE / 2 - 2.0; z = MV.D_CADRE - .55; return seme(pan(c, c, z, "glace_claire"), F, [q["c"] for q in MV.CADRANS.values()]) + pan(15.0, 5.1, 5.6, "glace_claire").T(B @ dep(G.HORAMETRE["a"], G.HORAMETRE["h"]))


def aiguille(nom):
    """aiguille fine à contrepoids sur son moyeu, posée sur le début de l'échelle"""
    z = MV.D_FOND; C = [(-1.35, -8.8), (1.35, -8.8), (1.35, -5.4), (.6, -4.4), (.55, 2), (.16, 22.6), (-.16, 22.6), (-.55, 2), (-.6, -4.4), (-1.35, -5.4)]
    p = extrusion(xy(C), (z + 1.0) * K, (z + 1.45) * K, (), "gb_sombre") + rv([(z + .6, 0), (z + .6, 3.1), (z + 1.8, 3.1), (z + 1.9, 1.6), (z + 2.2, 1.4), (z + 2.2, 0)], 14, fins=["gb_sombre"] * 3 + ["visserie"] * 2)
    return p.T(F @ dep(*MV.pivot(nom)) @ rot("Z", MV.DEMI))


def zeros():
    """vis de réglage du zéro, sous chaque pivot, au travers de la glace"""
    z = MV.D_CADRE; v = rv([(z - .9, 0), (z - .9, 2.3), (z + .5, 2.3), (z + .8, 1.9), (z + .8, 0)], 10, PLAST) + bo((-1.6, 1.6), (-.3, .3), (z + .5, z + .86), "fond_vis"); return seme(v, F, [(q["c"][0], q["c"][1] - 21.5) for q in MV.CADRANS.values()])


# ================================================================== boutons, voyants
R_BOUTON = 16.4                                                                   # capuchon des deux gros boutons ; G donne 34 mm avec le jeu
BD, BA, BR = G.BOUTON_DC, G.BOUTON_AC, G.BOUTON_RESET


def collerettes():
    """bagues chromées des deux gros boutons, de RESET et des trois voyants ; pied noir des deux gros boutons"""
    r = BD["d"] / 2 + .3; g = rv([(-.7, r + 3.2), (2.4, r + 3.2), (2.4, r + 2.2), (5.0, r + 2.2), (6.2, r + 1.0), (6.2, r), (1.4, r)], 32, fins=[PLAST] * 2 + ["chrome"] * 4); t = BR["d"] / 2; s = rv([(-.7, t + 1), (3.0, t + 1), (4.4, t - .3), (4.4, t - 1.8), (.7, t - 1.8)], 20, "chrome"); v = rv([(-.7, 4.2), (1.5, 4.2), (2.3, 3.5), (2.3, 2.95), (.4, 2.95)], 12, "chrome")
    return seme(g, F, [(q["u"], q["v"]) for q in (BD, BA)]) + s.T(F @ dep(BR["u"], BR["v"])) + seme(v, F, [(MV.VOYANTS_P["u"], q) for q in MV.VOYANTS_P["v"]])


def capuchon(q, fin): r = R_BOUTON; return rv([(3.4, 0), (3.4, r), (10.8, r), (12.4, r - 1.0), (13.2, r - 3.2), (13.6, 0)], 32, fin, seuil=50).T(F @ dep(q["u"], q["v"]))
def allume(q, fin): r, e = R_BOUTON, .17; return rv([(4.6, r + e), (10.8 + .07, r + e), (12.4 + .12, r - 1.0 + .12), (13.2 + .15, r - 3.2 + .07), (13.6 + e, 0)], 32, fin, seuil=50).T(F @ dep(q["u"], q["v"]))      # même capuchon, .006 in plus grand ; ouvert dans la bague
def reset(): r = BR["d"] / 2 - 2.4; return rv([(2.9, 0), (2.9, r), (8.4, r), (9.5, r - 1.0), (9.9, 0)], 20, "gb_rouge", seuil=50).T(F @ dep(BR["u"], BR["v"]))


def lentilles():
    """voyants éteints : VOLTAGE et FREQUENCY verts, OVERLOAD rouge"""
    return somme([rv([(.2, 0), (.2, 2.75), (2.5, 2.75), (3.9, 1.7), (4.4, 0)], 12, f, seuil=60).T(F @ dep(MV.VOYANTS_P["u"], v)) for v, f in zip(MV.VOYANTS_P["v"], ("gb_vert", "gb_vert", "gb_rouge"))])


def voyant(i, fin): return rv([(1.8, 2.9), (2.55, 2.9), (4.02, 1.82), (4.56, 0)], 12, fin, seuil=60).T(F @ dep(MV.VOYANTS_P["u"], MV.VOYANTS_P["v"][i]))


# ================================================================== bandeau : clé, prise, compteur, disjoncteur
M_CLE = B @ dep(G.CLE["a"], G.CLE["h"])


Z_OEILLET, R_OEILLET = 26.4, 3.8                                                  # œillet de la clé, sur l'axe de rotation : distance au bandeau, rayon


def barillet():
    """bague chromée ; anneau brisé qui pend dans l'œillet de la clé : l'œillet est sur l'axe de rotation, l'anneau reste donc vertical quand la clé tourne"""
    return (rv([(-.7, 0), (-.7, 13.8), (2.4, 13.8), (3.8, 12.4), (3.8, 10.4), (3.0, 9.8), (3.0, 0)], 28, "chrome") + tore(0, 12.0 * K, .8 * K, 22, 5, "inox_poli").T(dep(0, -12.0, Z_OEILLET))).T(M_CLE)


def cle():
    """rotor fendu et clé à tête de plastique noir ; au repos elle pointe vers OFF"""
    p = rv([(3.3, 0), (3.3, 9.0), (4.6, 9.0), (5.1, 8.5), (5.1, 0)], 20, "acier_usine") + bo((-1.1, 1.1), (-4.0, 4.0), (4.6, 13.0), "acier_usine") + bo((-.45, .45), (4.6, 7.6), (4.8, 5.3), "fond_vis")
    C = adouci([(-5, 0), (5, 0), (11, 6), (11, 15), (6, 20.5), (-6, 20.5), (-11, 15), (-11, 6)], [1, 1, 3, 3, 3, 3, 3, 3], 45); t = [(R_OEILLET * math.cos(math.radians(45 * i)), Z_OEILLET - 11.5 + R_OEILLET * math.sin(math.radians(45 * i))) for i in range(8)]
    tete = bl(C, -1.5, 1.5, .6, PLAST, .6, [t]).T(repere((0, 0, 11.5 * K), (1, 0, 0), (0, 1, 0)))      # plaque dans le plan de la fente : largeur suivant Y, hauteur suivant Z
    return (p + tete).T(M_CLE @ rot("Z", 45))


def prise_aux():
    """prise auxiliaire 28 V : bride carrée, couvercle rond gris à charnière"""
    c = MV.PRISE_AUX["c"] / 2; return (bl(carre(c, 5), -.7, 3.0, .9, PLAST) + rv([(2.4, 0), (2.4, 15.4), (9.4, 15.4), (11.0, 13.8), (11.0, 11.0), (10.2, 10.4), (10.2, 0)], 24, "gb_gris") + rv([(-9, 0), (-9, 3.0), (9, 3.0), (9, 0)], 8, "gb_gris").T(dep(0, 15.6, 6.4) @ rot("Y", 90)) + bl(cadre(-6, 6, -19.0, -13.0, 1.5, 1), 5.0, 9.0, .8, "gb_gris")).T(B @ dep(MV.PRISE_AUX["a"], MV.PRISE_AUX["h"]))


def horametre():
    """compteur d'heures : bride noire, fenêtre en creux, face des six tambours"""
    q = lambda l, h, r, z: niveau(cadre(-l, l, -h, h, r, 1), z); C = [(-4.6, 1.7), (-1.95, 3.6), (1.95, 3.6), (4.6, 1.7)]
    return (bl(cadre(-27, 27, -15, 15, 3), -.7, 3.0, .8, PLAST) + loft([q(19, 9, 2, 2.2), q(19, 9, 2, 5.6), q(18.2, 8.2, 1.6, 6.4), q(15.4, 5.4, .8, 6.4), q(14.4, 4.4, .5, 1.6)], PLAST) + extrusion(xy(C), -13.9 * K, 13.9 * K, (), "gb_sombre").T(rot("Y", 90) @ rot("Z", 90))).T(B @ dep(G.HORAMETRE["a"], G.HORAMETRE["h"]))


def disjoncteur():
    """disjoncteur bipolaire modulaire : corps noir, deux manettes blanches liées par une barre"""
    q = MV.DISJONCTEUR; l, h = q["l"] / 2, q["hh"] / 2; p = bl(cadre(-l, l, -h, h, 1.5, 1), -.7, 4.6, .8, PLAST) + bl(cadre(-l, l, -11.5, 11.5, 1.2, 1), 4.0, 11.0, 1.0, PLAST) + bo((-.35, .35), (-11.8, 11.8), (9.0, 11.25), "fond_vis")
    t = [(9.5, -5.0), (12.5, -7.6), (17.5, -8.0), (17.5, -4.0), (12.5, -1.0), (9.5, -1.0)]; m = extrusion([(y * K, -z * K) for z, y in t], -4.2 * K, 4.2 * K, (), "plastique_blanc").T(rot("Y", 90) @ rot("Z", 90))
    return (p + seme(m, np.eye(4), [(-9, 0), (9, 0)]) + bo((-14.5, 14.5), (-7.4, -4.6), (14.4, 16.6), "plastique_blanc")).T(B @ dep(q["a"], q["h"]))


# ================================================================== arrêt d'urgence
M_ARRET = repere(MV.P_ARRET, (0, 1, 0), (0, 0, 1)); R_SOCLE, R_TETE = G.ARRET["d_socle"] / 2, G.ARRET["d"] / 2


def arret_socle(): r = R_SOCLE; return rv([(-.8, 0), (-.8, r), (4.4, r), (5.4, r - 1.0), (5.4, 17), (1.0, 17), (1.0, 0)], 36, fins=[PLAST] * 3 + ["jaune_vif"] + [PLAST] * 2).T(M_ARRET)
def arret_col(): return rv([(4.6, 23.4), (10.0, 23.4), (11.0, 22.4), (11.0, 16.8), (4.6, 16.8)], 28, PLAST).T(M_ARRET)


def arret_tete():
    """champignon rouge à dix crans, sur son poussoir ; dessus plat pour les flèches"""
    n, r = 10, R_TETE; c = lambda r, creux, z: niveau([((r - e * creux) * math.cos(math.radians(36.0 * i + t)), (r - e * creux) * math.sin(math.radians(36.0 * i + t))) for i in range(n) for t, e in ((-12, 0), (-6, 1), (6, 1), (12, 0))], z)
    return (loft([c(r - 4.0, .8, 17.8), c(r, 1.7, 19.6), c(r, 1.7, 29.6), c(r - 2.6, 1.0, 32.6), c(r - 9.2, 0, 34.0)], "gb_rouge") + rv([(8.0, 0), (8.0, 15.4), (18.4, 15.4), (18.4, 0)], 20, "gb_rouge")).T(M_ARRET)


# ================================================================== couvercle transparent
D_VITRE, EP_VITRE = G.COUVERCLE["d"] - 2.0, 4.0; V_BAS, V_PLI = G.COUVERCLE["v"][0], G.COUVERCLE["v"][1] + 2.0; V_BARRES = (V_BAS + 3.0, V_PLI - 9.5)
X_PATTE = (-80.0, -56.0); TROU = (BR["u"], BR["v"] + 8.0, 19.5)                   # semelle vissée sur le dessus (x) ; découpe devant RESET (u, v, rayon) : elle entoure le bouton et son nom, au-dessus de la barre


def trajet(P, R, n=4):
    """ligne brisée (x, h) aux coins arrondis : points, normales à gauche... rend (Q, N, s, abscisses des lignes de pli)"""
    P = [np.asarray(q, float) for q in P]; Q, Nn, plis = [P[0]], [], []; t = [norme(b - a) for a, b in zip(P[:-1], P[1:])]; nn = lambda d: np.array([-d[1], d[0]]); Nn.append(nn(t[0]))
    for i in range(1, len(P) - 1):
        u, w = t[i - 1], t[i]; th = math.atan2(u[0] * w[1] - u[1] * w[0], u @ w); r = R[i - 1]; l = r * math.tan(abs(th) / 2); s = 1 if th > 0 else -1; o = P[i] - l * u + s * r * nn(u)
        for j in range(n + 1): c, d = math.cos(th * j / n), math.sin(th * j / n); d_ = np.array([u[0] * c - u[1] * d, u[0] * d + u[1] * c]); plis.append(len(Q)); Q.append(o - s * r * nn(d_)); Nn.append(nn(d_))
    Q.append(P[-1]); Nn.append(nn(t[-1])); Q, Nn = np.array(Q), np.array(Nn); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]; return Q, Nn, s, [s[i] for i in plis]


def couvercle():
    """plaque de méthacrylate de 4 mm pliée à chaud : parallèle à la face sur sa moitié haute, retombée, semelle posée sur le dessus ; trou rond devant RESET. Le pan percé et la bande pliée ont une arête commune, soudée au maillage"""
    z, V = HT + .3, "glace_claire"; Q, Nn, s, plis = trajet([pl(V_BAS, D_VITRE), pl(V_PLI, D_VITRE), (X_PATTE[0], z), (X_PATTE[1], z)], (7.0, 5.0)); v1 = V_BAS + s[1]; u0, u1 = .5, LF - .5
    C = cadre(u0, u1, V_BAS, v1, (6, 6, 0, 0), 3); t = [(TROU[0] + TROU[2] * math.cos(math.radians(11.25 * i)), TROU[1] + TROU[2] * math.sin(math.radians(11.25 * i))) for i in range(32)]; e = extrusion(xy(C), D_VITRE * K, (D_VITRE + EP_VITRE) * K, [xy(t)], V)
    g = [i for i, a in enumerate(e.f) if not all(abs(e.v[j][1] - v1 * K) < 1e-7 for j in a)]; e.f, e.uv, e.m = [e.f[i] for i in g], [e.uv[i] for i in g], [e.m[i] for i in g]      # le pan, sans le chant qui touche la bande
    k = len(Q) - 1; W = np.concatenate([[G.pt(*(Q[i] + d * Nn[i]), a + G.FACE_A[0]) for a, d in ((u0, 0), (u1, 0), (u1, EP_VITRE), (u0, EP_VITRE))] for i in range(1, k + 1)]); f, uv = [], []
    for i in range(k - 1):
        for j, l in zip(range(4), (u1 - u0, EP_VITRE, u1 - u0, EP_VITRE)): m = (j + 1) % 4; f.append((4 * i + j, 4 * i + m, 4 * i + 4 + m, 4 * i + 4 + j)); uv.append([(1000 * j, s[i + 1] * K), (1000 * j + l * K, s[i + 1] * K), (1000 * j + l * K, s[i + 2] * K), (1000 * j, s[i + 2] * K)])
    b = 4 * (k - 1); f.append((b, b + 1, b + 2, b + 3)); uv.append([(5000, 0), (5000 + (u1 - u0) * K, 0), (5000 + (u1 - u0) * K, EP_VITRE * K), (5000, EP_VITRE * K)]); return e.T(F) + Piece().ajoute(W, f, uv, V)


def bordure():
    """fin jonc noir collé autour de la découpe de RESET, sur la face avant de la plaque"""
    r, z = TROU[2], D_VITRE + EP_VITRE; return rv([(z - .6, r + 1.2), (z + .7, r + 1.2), (z + .7, r - .1), (z - .6, r - .1)], 32, "caoutchouc_noir", seuil=60).T(F @ dep(*TROU[:2]))


U_PIEDS = (8.0, LF - 8.0); D_BARRE = D_VITRE + EP_VITRE


def barres(): return somme([bl(cadre(-2.0, LF + 2.0, v - 4.75, v + 4.75, 1.2, 1), D_BARRE - .6, D_BARRE + 4.0, .8, "gb_gris").T(F) for v in V_BARRES])


def entretoises():
    """quatre colonnettes à six pans entre la face et la plaque"""
    six = [(4.6 * math.cos(math.radians(60 * i)), 4.6 * math.sin(math.radians(60 * i))) for i in range(6)]; return seme(extrusion(xy(six), -.6 * K, (D_VITRE + .6) * K, (), "cadmium_jaune"), F, [(u, v) for u in U_PIEDS for v in V_BARRES])


# ================================================================== visserie
def vis_face():
    """douze vis à tête bombée au pourtour de la face"""
    u = (9.4, LF - 9.4); return seme(vis(3.6, 2.3), F, [(x, v) for x in u for v in (8.6, 62.0, 170.0, 224.0)] + [(x, v) for x in (97.0, 194.0) for v in (8.3, HF - 6.4)])


def vis_cadrans():
    """quatre petites vis fendues par fond de cadran"""
    c = MV.COTE / 2 - 6.6; z = MV.D_FOND; p = rv([(z - .4, 1.9), (z + .8, 1.9), (z + 1.3, 1.1), (z + 1.3, 0)], 7, "visserie", seuil=60) + pan(1.5, .27, z + 1.42, "fond_vis").T(rot("Z", 35)); return seme(p, F, [(q["c"][0] + i * c, q["c"][1] + j * c) for q in MV.CADRANS.values() for i in (-1, 1) for j in (-1, 1)])


def vis_couvercle():
    """boulons des barres sur les colonnettes et vis de la semelle"""
    six = [(4.0 * math.cos(math.radians(60 * i)), 4.0 * math.sin(math.radians(60 * i))) for i in range(6)]; b = bl(six, -.5, 3.4, .7, "visserie"); return seme(b, F, [(u, v, D_BARRE + 4.0) for u in U_PIEDS for v in V_BARRES]) + seme(vis(3.8, 2.4), H, [(a, sum(X_PATTE) / 2 + 1, EP_VITRE + .3) for a in (-212, -128, -43, 41)])


def vis_caisson():
    """vis des retours du dessus, des joues, du bandeau, de la prise et du compteur ; rivets de la plaque"""
    d, g = dome(3.2, 1.9, 6), dome(3.0, 1.8); AV, AR = repere(G.pt(0, 0, A1), (0, 0, 1), (1, 0, 0)), repere(G.pt(0, 0, A0), (0, 0, -1), (-1, 0, 0)); p = Piece()
    for M, s in ((AV, 1), (AR, -1)): p = p + seme(d, M, [(s * x, HT - 9.5) for x in (-66, 8, 82)] + [(s * q[0], q[1]) for q in (pl(28, -13), pl(118, -13), pl(212, -13))] + [(s * -240, HB + 18)])
    p = p + seme(d, DOS, [(-a, HT - 9.5) for a in (-222, -85, 52)]); a0, a1 = MV.BANDEAU["a"]; h0, h1 = MV.BANDEAU["h"]; p = p + seme(g, B, [(a, h) for a in (a0 + 6.0, a1 - 6.0) for h in (h0 + 6.0, h1 - 6.0)])
    c = MV.PRISE_AUX["c"] / 2 - 4.4; e = dome(2.0, 1.2, 6); q = MV.PRISE_AUX; o = G.HORAMETRE; return p + seme(e, B, [(q["a"] + i * c, q["h"] + j * c, 3.0) for i in (-1, 1) for j in (-1, 1)] + [(o["a"] + i * 23, o["h"], 3.0) for i in (-1, 1)]) + rivets()


# ================================================================== plaque du dessus
def _plaque(): (x0, x1), (a0, a1) = G.PLAQUE_DESSUS["x"], G.PLAQUE_DESSUS["a"]; return a0, a1, x0, x1


def plaque(): return bl(cadre(*_plaque(), 3.0), -.6, 1.0, .3, "plaque_alu").T(H)
def rivets(): a0, a1, x0, x1 = _plaque(); return seme(dome(1.5, 1.0, 6, "visserie"), H, [(a, x, 1.0) for a in (a0 + 1.9, a1 - 1.9) for x in (x0 + 1.9, x1 - 1.9)])


# ================================================================== silentblocs et pattes vers les arceaux
X_BLOCS = (-76.0, 76.0); H_BLOCS = 611.0                                          # axe des plots : 14 mm au-dessus du tube avant (dessus à h 597) ; à G.SILENTBLOCS (h 597) ils seraient à moitié dans le tube ; x : 5 mm à côté des charnières du capot
PIED_AV, PIED_AR = 590.0, 583.0                                                   # bas des pattes, noyé de 6 mm dans le tube de chaque arceau : c'est là qu'elles sont soudées


def silentblocs():
    """quatre plots de caoutchouc entre le flanc du caisson et l'arceau"""
    h = H_BLOCS; p = Piece()
    for (a0, a1), s in zip(G.SILENTBLOCS["a"], (-1, 1)):
        f, g = (A0 + RET, a0) if s < 0 else (A1 - RET_AV, a1); l = abs(g - f) - 3.0; c = rv([(-.8, 0), (-.8, 11), (.3 * l, 9.4), (.7 * l, 9.4), (l, 11), (l, 0)], 10, "caoutchouc_noir")
        for x in X_BLOCS: p = p + c.T(repere(G.pt(x, h, f), (0, 0, s), (1, 0, 0)))
    return p


def pattes():
    """quatre pattes d'acier debout : soudées sur le tube de l'arceau, le pied descend dans le tube ; une vis à six pans tient chaque plot"""
    h = H_BLOCS; p = Piece(); tete = bl([(5.8 * math.cos(math.radians(60 * i)), 5.8 * math.sin(math.radians(60 * i))) for i in range(6)], -.4, 4.6, .8, "visserie")
    for (a0, a1), pied in zip(G.SILENTBLOCS["a"], (PIED_AR, PIED_AV)):
        z = (a0, a0 + 3.0) if pied is PIED_AR else (a1 - 3.0, a1); C = adouci([(-13, pied), (13, pied), (13, h + 14), (-13, h + 14)], [0, 0, 6, 6], 45); p = p + somme([bl(C, *z, .6, NOIR).T(repere(G.pt(x, 0, 0), (0, 0, 1), (1, 0, 0))) for x in X_BLOCS])
        for x in X_BLOCS: p = p + tete.T(repere(G.pt(x, h, a0), (0, 0, -1), (-1, 0, 0)) if pied is PIED_AR else repere(G.pt(x, h, a1), (0, 0, 1), (1, 0, 0)))
    return p


# ================================================================== assemblage
_rect = lambda n: dict(l=MV.TAILLES[n][0] * K, h=MV.TAILLES[n][1] * K, image=n); _n = lambda v: tuple(float(q) for q in v)
DECORS = [dict(nom="gb23_face", sur="PUP_FACE", o=_n(G.face(LF / 2, HF / 2)), n=_n(G.N_FACE), x=(0, 0, 1), **_rect("gb23_face"), libelle="Sérigraphie de la face des commandes", ref="[M] GB23_ALBD, redessinée ; OUTPUT, CONTACTOR et RESET calés sur les boutons de G ; bandes 28 VDC et 400 Hz descendues de 3 mm, WARNING remonté de 1,5 mm [E]"),
          dict(nom="gb23_pup_bandeau", sur="PUP_BANDEAU", o=_n(G.pt(G.FACE_BAS[0], sum(MV.BANDEAU["h"]) / 2, sum(MV.BANDEAU["a"]) / 2)), n=(-1, 0, 0), x=(0, 0, 1), **_rect("gb23_pup_bandeau"), libelle="Légendes du bandeau : clé, prise auxiliaire, compteur, disjoncteur", ref="[E] sauf OFF, ON, START"),
          dict(nom="gb23_horametre", sur="PUP_HORAMETRE", o=_n(G.pt(G.FACE_BAS[0] - 3.6, G.HORAMETRE["h"], G.HORAMETRE["a"])), n=(-1, 0, 0), x=(0, 0, 1), **_rect("gb23_horametre"), libelle="Six tambours du compteur d'heures", ref="[E] valeur affichée"),
          dict(nom="gb23_pup_arret", sur="PUP_ARRET_SOCLE", o=_n(MV.P_ARRET), n=(0, 1, 0), x=(0, 0, 1), forme="disque", plat="haut", **_rect("gb23_pup_arret"), libelle="Anneau EMERGENCY STOP", ref="[E] texte de la norme"),
          dict(nom="gb23_pup_fleches", sur="PUP_ARRET_TETE", o=_n(MV.P_ARRET + np.array([0, 34.0 * K, 0])), n=(0, 1, 0), x=(0, 0, 1), **_rect("gb23_pup_fleches"), libelle="Flèches de déverrouillage de l'arrêt d'urgence", ref="[E]"),
          dict(nom="gb23_pup_plaque", sur="PUP_PLAQUE", o=_n(G.pt(sum(G.PLAQUE_DESSUS["x"]) / 2, HT + 1.0, sum(G.PLAQUE_DESSUS["a"]) / 2)), n=(0, 1, 0), x=(0, 0, 1), **_rect("gb23_pup_plaque"), libelle="Mode d'emploi en six lignes", ref="[P] plaque de texte de la photo ; texte [E]")]
DECORS += [dict(nom="gb23_cadran_" + k.lower(), sur="PUP_CADRAN_" + k, o=_n(G.face(*q["c"], MV.D_FOND)), n=_n(G.N_FACE), x=(0, 0, 1), **_rect("gb23_cadran_" + k.lower()), libelle="Échelle du cadran " + q["legende"], ref="[M] GB23_ALBD, redessinée ; zone verte de la fiche") for k, q in MV.CADRANS.items()]


# angle sous lequel une arête est lissée (35° sinon) : têtes et capuchons ronds à peu de pans
LISSES = {**{"PUP_" + n: a for n, a in (("VIS_CAISSON", 62), ("VIS_CADRANS", 55), ("ZEROS", 40), ("SILENTBLOCS", 40), ("ARRET_TETE", 45), ("BOUTON_RESET", 48), ("LENTILLES", 42))}, **{"PUP_%s_%s" % (n, k): 45 for n in ("BOUTON", "VOYANT") for k in ("DC", "AC")}, **{"PUP_VOYANT_" + n: 42 for n in ("TENSION", "FREQUENCE", "SURCHARGE")}}


def pieces():
    L = []; n = G.N_FACE

    def a(nom, p, libelle, ecl=(0, 0, 0), os_="CHARIOT", ref="[M] [E]", **k):
        L.append(dict(p=lisse(p, LISSES.get(nom, 35.0)), nom=nom, os_=os_, libelle=libelle, ref=ref, eclate=tuple(float(q) for q in ecl), **{**dict(atlas="P"), **k}))
    pp = lambda z: tuple(float(v) * z for v in n); av = lambda z: (-z, 0, 0); ha = lambda z: (0, z, 0)
    a("PUP_CAISSON", caisson(), "Corps du caisson en tôle pliée, fermé dessous ; persienne au dos", (0, 0, 0), ref="[M] G.PUPITRE ; flanc avant reculé à a 63 pour laisser passer l'arceau (plan : vers 64) ; persienne [E]", densite=.8)
    a("PUP_DESSUS", dessus(), "Dessus du caisson, couvercle jaune à retours vissés", ha(4), ref="[M] G.PUPITRE ; retours de 18 mm [E]", densite=.9)
    a("PUP_ENCADREMENT", encadrement(), "Tôle noire pliée autour de la face, joues de 22 mm sur les flancs", pp(4), ref="[M] modèle fourni ; joue de 22 mm mesurée sur ses pièces")
    a("PUP_FACE", face_plaque(), "Face des commandes, plaque noire satinée à coins arrondis", pp(8), ref="[M] G.FACE ; épaisseur, rayon 6 mm [E]", densite=1.2)
    a("PUP_BANDEAU", bandeau_plaque(), "Bandeau vertical : clé, prise auxiliaire, compteur d'heures, disjoncteur", av(6), ref="[M] fiche ; coins [E]", densite=1.1)
    a("PUP_PRESSE_ETOUPES", presse_etoupes(), "Presse-étoupes des deux gaines du moteur, sous le caisson", ha(-4), ref="[F] places de la fiche ; tailles [E]", densite=.8)
    a("PUP_SILENTBLOCS", silentblocs(), "Plots de caoutchouc qui isolent le caisson des vibrations", (0, 2, 0), ref="[M] G.SILENTBLOCS, plan ; h 611 au lieu de 597, au-dessus du tube posé par le châssis ; x et diamètre [E]", densite=.8)
    a("PUP_PATTES", pattes(), "Pattes des silentblocs, soudées sur les arceaux, et leurs vis", (0, 3, 0), ref="[M] a de G.SILENTBLOCS ; forme et hauteur [E]", densite=.8)
    # cadrans
    for k, q in MV.CADRANS.items(): a("PUP_CADRAN_" + k, cadran(k), "Boîtier et fond du cadran " + q["legende"], pp(11), ref="[M] disposition du modèle fourni ; carré de 56 mm [E]", densite=1.3)
    for k, q in MV.CADRANS.items(): a("PUP_AIGUILLE_" + k, aiguille(k), "Aiguille à contrepoids du cadran " + q["legende"], pp(13), "AIGUILLE_" + k, ref="[E] forme", densite=1.5)
    a("PUP_GLACES", glaces(), "Glaces des quatre cadrans et du compteur d'heures", pp(15), atlas="V", ref="[E]", ouvert=1); a("PUP_ZEROS", zeros(), "Vis de réglage du zéro des cadrans", pp(15.5), ref="[E]", densite=1.3)
    # boutons et voyants
    a("PUP_COLLERETTES", collerettes(), "Bagues chromées des boutons et des voyants", pp(11), ref="[M] G.BOUTON_* ; hauteurs [E]", densite=1.3, ouvert=1)
    a("PUP_BOUTON_DC", capuchon(BD, "gb_vert"), "Bouton vert du contacteur 28 VDC : s'enfonce de 3 mm", pp(14), "BOUTON_DC", ref="[M] G.BOUTON_DC ; hauteur [E]", densite=1.3); a("PUP_BOUTON_AC", capuchon(BA, "gb_canard"), "Bouton bleu canard du contacteur 400 Hz : s'enfonce de 3 mm", pp(14), "BOUTON_AC", ref="[M] G.BOUTON_AC ; hauteur [E]", densite=1.3)
    a("PUP_BOUTON_RESET", reset(), "Bouton rouge RESET de la protection", pp(14), "BOUTON_RESET", ref="[M] G.BOUTON_RESET ; hauteur [E]", densite=1.3); a("PUP_LENTILLES", lentilles(), "Trois voyants de protection éteints", pp(13), ref="[M] places du modèle fourni ; diamètre [E]", densite=1.3)
    for g, p, m in (("VOYANT_DC", allume(BD, "lumiere_verte"), "Bouton 28 VDC allumé"), ("VOYANT_AC", allume(BA, "lumiere_bleue"), "Bouton 400 Hz allumé"), ("VOYANT_TENSION", voyant(0, "lumiere_verte"), "Voyant VOLTAGE allumé"), ("VOYANT_FREQUENCE", voyant(1, "lumiere_verte"), "Voyant FREQUENCY allumé"), ("VOYANT_SURCHARGE", voyant(2, "lumiere_rouge"), "Voyant OVERLOAD allumé")): a("PUP_" + g, p, m, pp(16), g, atlas="L", ref="[M]", ouvert=1)
    # bandeau
    a("PUP_BARILLET", barillet(), "Bague chromée du contacteur à clé et anneau de la clé, qui pend toujours à la verticale", av(9), ref="[E] G.CLE", densite=1.3); a("PUP_CLE", cle(), "Clé du démarreur : OFF, ON à 45°, START à 90°", av(13), "CLE", ref="[E] G.CLE", densite=1.4); a("PUP_PRISE_AUX", prise_aux(), "Prise auxiliaire 28 V, couvercle rond à charnière", av(9), ref="[P] disque rond de la photo ; fonction [E]", densite=1.1)
    a("PUP_HORAMETRE", horametre(), "Compteur d'heures à six tambours", av(9), ref="[E] G.HORAMETRE", densite=1.3); a("PUP_DISJONCTEUR", disjoncteur(), "Disjoncteur bipolaire de la prise auxiliaire", av(9), ref="[E]", densite=1.1)
    # arrêt d'urgence
    a("PUP_ARRET_SOCLE", arret_socle(), "Socle noir et disque jaune de l'arrêt d'urgence", ha(8), ref="[M] G.ARRET ; hauteur [E]", densite=1.1); a("PUP_ARRET_COL", arret_col(), "Col de l'arrêt d'urgence", ha(9.5), ref="[M] col de 48 mm du modèle fourni ; hauteur [E]", ouvert=1); a("PUP_ARRET_TETE", arret_tete(), "Tête d'arrêt d'urgence : s'enfonce de 6 mm, se déverrouille en tournant de 25°", ha(13), "ARRET_URGENCE", ref="[M] G.ARRET ; crans, hauteur [E]", densite=1.2)
    # couvercle
    a("PUP_COUVERCLE", couvercle(), "Couvercle transparent plié, devant la moitié haute de la face", pp(20), atlas="V", ref="[P] photo, G.COUVERCLE ; retombée, semelle et découpe de 39 mm devant RESET [E]"); a("PUP_COUVERCLE_BORDURE", bordure(), "Jonc noir de la découpe devant RESET", pp(21), ref="[E]", ouvert=1); a("PUP_BARRES", barres(), "Deux barres de protection le long des bords du couvercle", pp(22), ref="[M] modèle fourni ; barre haute à v 242,5 au lieu de 248, pour laisser passer le pli [E]"); a("PUP_ENTRETOISES", entretoises(), "Colonnettes du couvercle", pp(17), ref="[M] pattes du modèle fourni ; six pans de 8 mm [E]")
    a("PUP_PLAQUE", plaque(), "Plaque du mode d'emploi, sur le dessus", ha(6), ref="[M] G.PLAQUE_DESSUS")
    # visserie
    a("PUP_VIS_FACE", vis_face(), "Douze vis à tête bombée de la face", pp(10), ref="[P] nombre [E]", niv=1, ouvert=1); a("PUP_VIS_CADRANS", vis_cadrans(), "Petites vis des fonds de cadran", pp(12), ref="[M]", niv=1, ouvert=1); a("PUP_VIS_COUVERCLE", vis_couvercle(), "Boulons des barres et vis de la semelle du couvercle", pp(24), ref="[E]", niv=1, ouvert=1)
    a("PUP_VIS_CAISSON", vis_caisson(), "Vis des flancs, du dessus et du bandeau, rivets de la plaque", (0, 5, 0), ref="[P] nombre [E]", niv=1, ouvert=1)
    return L


def face_plaque(): return bl(cadre(0, LF, 0, HF, 6.0, 3), -2.7, 0, .7, NOIR).T(F)
def bandeau_plaque(): (a0, a1), (h0, h1) = MV.BANDEAU["a"], MV.BANDEAU["h"]; return bl(cadre(a0, a1, h0, h1, 4.0), -2.6, 0, .6, NOIR).T(B)
