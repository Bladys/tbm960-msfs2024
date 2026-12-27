# -*- coding: utf-8 -*-
"""Mouvements du module porte_cabine (la porte elle-meme est dans cotes_fuselage.etat).
  poignee (0 a 1) : le levier exterieur sort de sa cuvette (on pousse son bout avant, marque PUSH), puis tourne de 90 deg vers le haut ; le levier interieur, tire puis tourne, suit ; le bouton de
                    deverrouillage est enfonce pendant ce temps ; les deux penes rentrent dans les chants, les trois crochets lachent les gaches, les reperes des dix voyants passent du vert au rouge.
  porte   (0 a 1) : la porte monte de 102,5 deg ; les deux verins s'allongent ; les deux cables du moteur de fermeture restent tendus entre le montant et le chant de la porte.
numpy seul. Points et directions releves sur la peau (repere H, porte fermee) ; pieces_fus_porte_cabine.py les reprend d'ici."""
import numpy as np
import cotes_fuselage as F

# leviers : pivot, x = direction du bout, n = normale vers l'exterieur
LEV_EXT = dict(p=(25.8917, 3.7000, -210.2500), x=(-.03942, -.02436, -.99893), n=(.99922, .00054, -.03945)); EXT_TOUR, EXT_BASCULE, EXT_FOND = 90.0, 22.0, .10
LEV_INT = dict(p=(22.7301, 10.6400, -219.1000), x=(0.04673, 0.01818, 0.99874), n=(0.99576, 0.07853, -0.04802)); INT_TOUR, INT_BASCULE, INT_SORT = -90.0, 7.0, .12
DEVERROU = dict(p=(21.5745, 7.0500, -228.0000), n=(0.95963, 0.27904, -0.03526)); COURSE_DEV = .18            # bouton de deverrouillage interieur, sur la bosse


def _suit(p, a0):
    """point pose sur le chant arriere : il suit le bord arriere du contour commun, qui etait a la station a0 a cette hauteur quand la cote a ete lue."""
    k, C = F.contour("cabine"); P = k.point(C); P = P[(P[:, 2] < -230) & (P[:, 1] > -13) & (P[:, 1] < 26)]; P = P[np.argsort(P[:, 1])]; d = round(float(np.interp(p[1], P[:, 1], P[:, 2])) - a0, 2)
    return p if not d else (p[0] + float(np.atleast_2d(F.S.flanc(p[1], a0 + d, 1))[0, 0] - np.atleast_2d(F.S.flanc(p[1], a0, 1))[0, 0]), p[1], p[2] + d)


# penes : centre au ras du chant, direction de sortie, course
PENES = {"PC_PENE_AV": ((24.4983, 1.0108, -197.0350), (.00413, .01873, .99982), .78), "PC_PENE_AR": (_suit((22.7991, 1.4910, -237.0409), -238.1826), (-.08595, -.10888, -.99033), .78)}
PIV_CR = ((21.80, -16.90, -207.7), (18.45, -17.15, -232.8)); ANG_CR = 18.0                                 # axe commun des trois crochets ; deverrouilles, ils se relevent vers la bande noire du bas de la porte [M] inclinaison lue sur les deux photos porte ouverte
MONTE_REPERE = .177                                                                                        # les bandes vertes et rouges glissent d'un demi-pas derriere la grille blanche
# (point du cadre, point de la porte fermee)
VERINS = {"VERIN_CAB_AV": ((18.90, 27.23, -197.55), (23.72, 15.23, -196.98)), "VERIN_CAB_AR": ((22.33, 10.47, -238.61), (17.27, 25.58, -239.10))}      # [M] axes releves sur les deux photos porte ouverte
CABLES = {"CABLE_CAB_AV": ((23.5000, 10.0500, -196.5500), (23.6464, 10.2510, -196.9763)), "CABLE_CAB_AR": (_suit((22.0573, 6.2528, -238.4478), -238.7520), _suit((22.0497, 7.5627, -237.9552), -238.9086))}

# tole de seuil : une seule plaque polie, sans contremarche, inclinee vers l'exterieur, du bord du plancher au profil noir. (x, y) de son bord exterieur (a .68 du bord de l'ouverture, 1,5 sous la peau)
# et de son bord interieur (sous la moquette) selon a [P] N2PD et N330KT, hauteurs relevees sur le fuselage nu de l'usine (tole de y -16,1 a -18,2) ; pente de 30 a 45 deg [D]
SEUIL_A = (-239.5, -236.4, -232.8, -227.0, -221.7, -218.6, -215.0, -211.0, -207.7, -205.0, -201.0, -199.0, -196.5)
SEUIL_EXT = ((15.02, 15.80, 16.65, 17.90, 18.88, 19.38, 19.89, 20.39, 20.74, 20.99, 21.31, 21.45, 21.60), (-18.20, -18.30, -18.36, -18.34, -18.24, -18.16, -18.03, -17.88, -17.73, -17.61, -17.41, -17.31, -17.18))
SEUIL_INT = ((14.40, 14.80, 15.26, 15.89, 16.46, 16.80, 17.19, 17.83, 18.37, 18.64, 18.64, 18.64, 18.64), (-17.00, -17.00, -16.95, -16.72, -16.47, -16.30, -16.13, -15.99, -15.88, -15.83, -15.74, -15.71, -15.70))


def seuil(a):
    """coupe de la tole de seuil aux stations a : bord exterieur, direction qui monte vers la cabine, normale vers le haut, largeur ; (n, 2) chacun."""
    a = np.atleast_1d(np.asarray(a, float)); E, I = (np.stack([np.interp(a, SEUIL_A, v) for v in w], 1) for w in (SEUIL_EXT, SEUIL_INT)); t = I - E; l = np.linalg.norm(t, axis=1); t = t / l[:, None]; return E, t, np.stack([t[:, 1], -t[:, 0]], 1), l


GROUPES = {"PC_LEVIER_EXT": dict(anim="cabine", parent="PORTE_CABINE", origine=LEV_EXT["p"]), "PC_LEVIER_INT": dict(anim="cabine", parent="PORTE_CABINE", origine=LEV_INT["p"]),
           "PC_BOUTON_INT": dict(anim="cabine", parent="PORTE_CABINE", origine=DEVERROU["p"]), "PC_CROCHETS": dict(anim="cabine", parent="PORTE_CABINE", origine=PIV_CR[0]),
           "PC_REPERES": dict(anim="cabine", parent="PORTE_CABINE", origine=(24.9, 3.0, -218.0))}
GROUPES.update({n: dict(anim="cabine", parent="PORTE_CABINE", origine=p) for n, (p, d, c) in PENES.items()})
GROUPES.update({"VERIN_CAB_AV_CORPS": dict(anim="cabine", parent="FUSELAGE", origine=VERINS["VERIN_CAB_AV"][0]), "VERIN_CAB_AV_TIGE": dict(anim="cabine", parent="PORTE_CABINE", origine=VERINS["VERIN_CAB_AV"][1]),
                "VERIN_CAB_AR_CORPS": dict(anim="cabine", parent="PORTE_CABINE", origine=VERINS["VERIN_CAB_AR"][1]), "VERIN_CAB_AR_TIGE": dict(anim="cabine", parent="FUSELAGE", origine=VERINS["VERIN_CAB_AR"][0])})
GROUPES.update({n: dict(anim="cabine", parent="FUSELAGE", origine=A) for n, (A, B) in CABLES.items()})


def glisse(v):
    M = np.eye(4); M[:3, 3] = v; return M


def part(k, a, b):
    """avancement adouci d'une phase entre a et b de l'etape."""
    return F.doux((k - a) / (b - a))


def levier(D, bascule, tour, fond=0.0, sort=0.0):
    """le bout s'ecarte de la paroi (bascule autour de l'axe transversal, a la profondeur fond), sort de la longueur sort suivant la normale, puis tourne autour d'elle."""
    p, x, n = (np.array(D[k], float) for k in "pxn"); y = np.cross(n, x); q = p + fond * n; return F.matrice(p, p + n, tour) @ glisse(sort * n) @ F.matrice(q, q + y, bascule)


def pose(M, e):
    c = F.chrono("cabine", e["cabine"]); k = c["poignee"]; P = M["PORTE_CABINE"]; b, t = part(k, 0, .35), part(k, .30, 1.0); R = {}
    R["PC_LEVIER_EXT"] = P @ levier(LEV_EXT, -EXT_BASCULE * b, EXT_TOUR * t, -EXT_FOND)
    R["PC_LEVIER_INT"] = P @ levier(LEV_INT, INT_BASCULE * b, INT_TOUR * t, -.30, -INT_SORT * b)
    R["PC_BOUTON_INT"] = P @ glisse(np.array(DEVERROU["n"]) * COURSE_DEV * (part(k, 0, .2) - part(k, .8, 1.0)))
    for n, (p, d, l) in PENES.items(): R[n] = P @ glisse(-np.array(d) * l * t)
    R["PC_REPERES"] = P @ glisse((0, MONTE_REPERE * t, 0)); R["PC_CROCHETS"] = P @ F.matrice(*PIV_CR, ANG_CR * t)
    (A, B), (C, D) = VERINS["VERIN_CAB_AV"], VERINS["VERIN_CAB_AR"]; B1, D1 = F.applique(P, np.array([B, D]))
    R["VERIN_CAB_AV_CORPS"], R["VERIN_CAB_AV_TIGE"] = F.vise(A, B, A, B1), F.vise(B, A, B1, A); R["VERIN_CAB_AR_CORPS"], R["VERIN_CAB_AR_TIGE"] = F.vise(D, C, D1, C), F.vise(C, D, C, D1)
    for n, (A, B) in CABLES.items(): R[n] = F.etire(A, B, A, F.applique(P, np.array([B]))[0])
    return R
