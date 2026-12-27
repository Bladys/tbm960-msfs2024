# -*- coding: utf-8 -*-
"""Mouvements de la porte pilote (la porte elle-meme est dans cotes_fuselage.etat).
  poignee (0 a 1) : le bouton interieur s'enfonce ; le levier exterieur sort de sa cuvette (il bascule sur son axe, pousse par l'avant) puis tourne de 104 deg vers le bas ;
                    le levier interieur monte de 90 deg ; les quatre penes rentrent dans la porte.
  porte   (0 a 1) : la porte s'ouvre de 119 deg vers l'avant ; le cordon de retenue s'allonge entre l'equerre du montant et le chant de la porte.
numpy seul. Les origines et directions des penes sont prises aussi par pieces_fus_porte_pilote.py."""
import math
import numpy as np
import cotes_fuselage as F

# levier exterieur : pivot dans la cuvette (la peau est a x = 26,12 ; normale presque horizontale) [M] planche 087 du manuel
EXT = np.array([25.92, 5.90, -132.64]); EXT_N = np.array([1.0, .012, 0.0]); EXT_TOUR, EXT_BASCULE = -104.0, -22.0
# levier interieur : axe perpendiculaire a la porte [M]
INT = np.array([23.40, 5.90, -132.30]); INT_TOUR = -90.0
BOUTON = np.array([23.50, 6.00, -124.45]); BOUTON_COURSE = .16
# penes : (point du chant de la porte, direction de sortie, course) ; directions calculees sur le contour de la porte
PENES = {"PP_PENE_AR": ((21.273, 23.153, -145.32), (.002, -.001, -1.0), .95),
         "PP_PENE_HAUT": ((20.895, 24.482, -129.966), (-.500, .620, .604), .95),
         "PP_PENE_AV": ((23.223, 17.108, -119.082), (-.320, .716, .621), .95),
         "PP_PENE_BAS": ((24.749, -5.246, -136.076), (-.046, -.880, -.472), .80)}
# cordon de retenue : de l'equerre du montant avant (fixe) au chant noir de la porte ; droit et court porte fermee, il s'allonge en s'ouvrant [M] photo n330kt_ml_pil
CORDON = (np.array([25.05, 1.75, -116.55]), np.array([25.12, 1.80, -117.45]))

GROUPES = {"PP_LEVIER_EXT": dict(anim="pilote", parent="PORTE_PILOTE", origine=tuple(EXT)), "PP_LEVIER_INT": dict(anim="pilote", parent="PORTE_PILOTE", origine=tuple(INT)),
           "PP_BOUTON": dict(anim="pilote", parent="PORTE_PILOTE", origine=tuple(BOUTON)), "PP_CORDON": dict(anim="pilote", parent="FUSELAGE", origine=tuple(CORDON[0]))}
GROUPES.update({n: dict(anim="pilote", parent="PORTE_PILOTE", origine=o) for n, (o, d, c) in PENES.items()})


def glisse(v):
    M = np.eye(4); M[:3, 3] = v; return M


def part(k, a, b):
    """avancement propre d'une phase entre a et b de l'etape."""
    return min(max((k - a) / (b - a), 0.0), 1.0)


def pose(M, e):
    c = F.chrono("pilote", e["pilote"]); k = c["poignee"]; P = M["PORTE_PILOTE"]; R = {}
    b, t = F.doux(part(k, .05, .45)), F.doux(part(k, .40, 1.0))                                       # d'abord la bascule, ensuite le tour
    R["PP_LEVIER_EXT"] = P @ F.matrice(EXT, EXT + EXT_N, EXT_TOUR * t) @ F.matrice(EXT, EXT + (0, 1, 0), EXT_BASCULE * b)
    R["PP_LEVIER_INT"] = P @ F.matrice(INT, INT + (1, 0, 0), INT_TOUR * t)
    R["PP_BOUTON"] = P @ glisse(np.array([1.0, 0, 0]) * BOUTON_COURSE * (F.doux(part(k, 0, .15)) - F.doux(part(k, .85, 1.0))))
    for n, (o, d, l) in PENES.items():
        d = np.array(d) / np.linalg.norm(d); R[n] = P @ glisse(-d * l * F.doux(part(k, .35, 1.0)))
    A, B = CORDON; R["PP_CORDON"] = F.etire(A, B, A, F.applique(P, B[None])[0]) if c["porte"] > 0 else np.eye(4)
    return R
