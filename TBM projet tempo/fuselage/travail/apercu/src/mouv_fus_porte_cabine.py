# -*- coding: utf-8 -*-
"""Mouvements du module porte_cabine (la porte elle-meme est dans cotes_fuselage.etat).
  poignee (0 a 1) : le levier exterieur sort de sa cuvette (on pousse son bout avant, marque PUSH), puis tourne de 90 deg vers le haut ; le levier interieur, tire puis tourne, suit ; le bouton de
                    deverrouillage est enfonce pendant ce temps ; les deux penes rentrent dans les chants, les trois crochets lachent les gaches, les reperes des dix voyants passent du vert au rouge.
  porte   (0 a 1) : la porte monte de 102,5 deg ; les deux verins s'allongent ; les deux cables du moteur de fermeture restent tendus entre le montant et le chant de la porte.
numpy seul. Points et directions releves sur la peau (repere H, porte fermee) ; pieces_fus_porte_cabine.py les reprend d'ici."""
import numpy as np
import cotes_fuselage as F

# leviers : pivot, x = direction du bout, n = normale vers l'exterieur
LEV_EXT = dict(p=(25.8917, 3.7000, -210.2500), x=(-.03942, -.02436, -.99893), n=(.99922, .00054, -.03945)); EXT_TOUR, EXT_BASCULE, EXT_FOND = 90.0, 8.0, .17
LEV_INT = dict(p=(22.7570, 10.7800, -218.3000), x=(.03456, 0.0, .99940), n=(.99614, .08070, -.03445)); INT_TOUR, INT_BASCULE = -90.0, 5.0
DEVERROU = dict(p=(21.0409, 7.5500, -227.4500), n=(.99723, -.07167, -.01971)); COURSE_DEV = .09            # bouton de deverrouillage interieur, sur la bosse
# penes : centre au ras du chant, direction de sortie, course
PENES = {"PC_PENE_AV": ((24.5385, 10.4557, -197.2181), (.00301, .03772, .99928), .78), "PC_PENE_AR": ((22.7294, 1.4927, -237.0350), (-.08594, -.10879, -.99034), .78)}
PIV_CR = ((22.35, -16.42, -207.7), (19.05, -16.42, -232.8)); ANG_CR = 28.0                                 # axe commun des trois crochets
MONTE_REPERE = .177                                                                                        # les bandes vertes et rouges glissent d'un demi-pas derriere la grille blanche
# (point du cadre, point de la porte fermee)
VERINS = {"VERIN_CAB_AV": ((18.90, 27.23, -197.55), (23.30, 14.40, -197.00)), "VERIN_CAB_AR": ((21.97, 9.85, -238.58), (16.59, 24.48, -240.13))}
CABLES = {"CABLE_CAB_AV": ((24.25, 11.20, -196.60), (24.00, 12.40, -196.95)), "CABLE_CAB_AR": ((22.1139, 8.0345, -238.4934), (22.2176, 6.4800, -237.8833))}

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


def levier(D, bascule, tour, fond=0.0):
    """le bout s'ecarte de la paroi (bascule autour de l'axe transversal, a la profondeur fond), puis le levier tourne autour de sa normale."""
    p, x, n = (np.array(D[k], float) for k in "pxn"); y = np.cross(n, x); q = p + fond * n; return F.matrice(p, p + n, tour) @ F.matrice(q, q + y, bascule)


def pose(M, e):
    c = F.chrono("cabine", e["cabine"]); k = c["poignee"]; P = M["PORTE_CABINE"]; b, t = part(k, 0, .35), part(k, .30, 1.0); R = {}
    R["PC_LEVIER_EXT"] = P @ levier(LEV_EXT, -EXT_BASCULE * b, EXT_TOUR * t, -EXT_FOND)
    R["PC_LEVIER_INT"] = P @ levier(LEV_INT, -INT_BASCULE * b, INT_TOUR * t, -.30)
    R["PC_BOUTON_INT"] = P @ glisse(np.array(DEVERROU["n"]) * COURSE_DEV * (part(k, 0, .2) - part(k, .8, 1.0)))
    for n, (p, d, l) in PENES.items(): R[n] = P @ glisse(-np.array(d) * l * t)
    R["PC_REPERES"] = P @ glisse((0, MONTE_REPERE * t, 0)); R["PC_CROCHETS"] = P @ F.matrice(*PIV_CR, -ANG_CR * t)
    (A, B), (C, D) = VERINS["VERIN_CAB_AV"], VERINS["VERIN_CAB_AR"]; B1, D1 = F.applique(P, np.array([B, D]))
    R["VERIN_CAB_AV_CORPS"], R["VERIN_CAB_AV_TIGE"] = F.vise(A, B, A, B1), F.vise(B, A, B1, A); R["VERIN_CAB_AR_CORPS"], R["VERIN_CAB_AR_TIGE"] = F.vise(D, C, D1, C), F.vise(C, D, C, D1)
    for n, (A, B) in CABLES.items(): R[n] = F.etire(A, B, A, F.applique(P, np.array([B]))[0])
    return R
