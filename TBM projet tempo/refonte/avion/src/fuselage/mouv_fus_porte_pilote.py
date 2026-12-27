# -*- coding: utf-8 -*-
"""Mouvements de la porte pilote (la porte elle-meme est dans cotes_fuselage.etat).
  poignee (0 a 1) : le bouton interieur s'enfonce ; le levier exterieur sort de sa cuvette (il bascule sur son axe, pousse par l'avant) puis tourne de 104 deg vers le bas ;
                    le levier interieur est tire puis monte de 90 deg ; les quatre penes basculent dans leurs fentes.
  porte   (0 a 1) : la porte s'ouvre de 119 deg vers l'avant ; le cordon de retenue s'allonge entre l'habillage du montant et le chant de la porte, et sa boucle passe devant l'arete de la baie.
numpy seul. Les origines et directions des penes sont prises aussi par pieces_fus_porte_pilote.py."""
import math
import numpy as np
import cotes_fuselage as F

# levier exterieur : pivot dans la cuvette (la peau est a x = 26,12 ; normale presque horizontale) [M] planche 087 du manuel
EXT = np.array([25.92, 5.90, -132.64]); EXT_N = np.array([1.0, .012, 0.0]); EXT_TOUR, EXT_BASCULE = -104.0, -27.0
# levier interieur : axe perpendiculaire a la porte [M]
INT = np.array([22.85, 5.93, -132.72]); INT_REPOS, INT_TOUR, INT_TIRE = 3.5, -87.5, .12          # INT_TIRE : on le tire d'abord vers soi (PULL & TURN), course [E]
BOUTON = np.array([23.50, 6.11, -124.83]); BOUTON_COURSE = .14
# penes : doigts basculants, un par fente [E].  p : point du chant de la garniture, n : normale sortante (vers l'encadrement), x : sens du contour ; dans ce repere, decale de y vers l'exterieur, (x, z) du pivot, du coude et du bout ; angle : bascule qui rentre le doigt ; axe : demi-longueur de son axe
PENES = {"PP_PENE_AR": dict(p=(21.4442, 23.2088, -145.0130), n=(-.2985, -.2116, -.9307), x=(-.4124, .9080, -.0742), y=-.12, pivot=(-.85, -.22), coude=(0.0, -.17), bout=(0.0, .74), angle=40.5, axe=.10),
         "PP_PENE_HAUT": dict(p=(19.5851, 24.1426, -129.8425), n=(-.4506, .6976, .5570), x=(.2161, -.5201, .8263), y=0.0, pivot=(-.77, -.30), coude=(0.0, -.25), bout=(0.0, .40), angle=27.5, axe=.125),
         "PP_PENE_AV": dict(p=(21.5571, 17.4640, -119.8342), n=(-.3270, .7595, .5623), x=(.1730, -.5368, .8258), y=0.0, pivot=(-.77, -.30), coude=(.08, -.25), bout=(.10, .50), angle=29.6, axe=.125),
         "PP_PENE_BAS": dict(p=(24.7275, -5.6509, -135.5486), n=(-.0038, -.8850, -.4656), x=(.0258, .4654, -.8847), y=0.0, pivot=(-.63, -.25), coude=(0.0, -.20), bout=(0.0, .44), angle=34.4, axe=.125)}
PENES["PP_PENE_AR"].update(y=-.34, angle=24.0, coude=(0.0, -.03))          # refonte : rentre de 40,5 degres, le doigt sortait de .19 in par la garniture du montant ; il s'arrete maintenant .14 in sous le bord de sa fente [E]

# penes du pan oblique, 25/12 : gaches raccourcies pour ne plus croiser la levre moulee de la garniture ; les doigts sortent plus pres de la peau (9 mm en haut, 17 mm en bas) et entrent dans leurs gaches comme avant
PENES["PP_PENE_HAUT"].update(p=(19.8875, 24.3186, -129.8073), bout=(0.0, .435), angle=30.0)
PENES["PP_PENE_AV"].update(p=(22.2087, 17.6390, -119.8522), bout=(.10, .630), angle=38.0)


# 26/12 : tranche neuve (refonte/porte6, mecanisme_valeurs_mouv.txt)
for _k, _v in {
    "PP_PENE_AR": dict(p=(22.2928, 23.5481, -145.6974), n=(0.029, -0.0129, -0.9995), x=(-0.3936, 0.919, -0.0233), y=0.0, pivot=(-2.0472, -0.748), coude=(0.0, -0.3), bout=(0.0, 0.9843), angle=24.0, axe=0.2),
    "PP_PENE_HAUT": dict(p=(20.1024, 24.8052, -129.491), n=(-0.3081, 0.783, 0.5404), x=(0.1778, -0.5106, 0.8412), y=0.0, pivot=(-2.126, -0.9449), coude=(0.0, -0.3), bout=(0.0, 1.1417), angle=30.0, axe=0.2),
    "PP_PENE_AV": dict(p=(22.4719, 18.0502, -119.4375), n=(-0.109, 0.7998, 0.5902), x=(0.1628, -0.5714, 0.8044), y=0.0, pivot=(-1.811, -0.8661), coude=(0.0, -0.3), bout=(0.0, 1.1417), angle=38.0, axe=0.2),
    "PP_PENE_BAS": dict(p=(23.1337, -5.6896, -135.3877), n=(-0.0458, -0.9036, -0.426), x=(0.02, 0.4255, -0.9047), y=0.0, pivot=(-1.811, -0.7874), coude=(0.0, -0.3), bout=(0.0, 1.0236), angle=34.4, axe=0.2),
}.items(): PENES[_k].update(_v)


def axe_pene(v):
    """pivot d'un pene et direction de son axe"""
    p, n, x = (np.array(v[k], float) for k in "pnx"); z = n / np.linalg.norm(n); x = x - (x @ z) * z; x /= np.linalg.norm(x); y = np.cross(z, x); return p + v["y"] * y + v["pivot"][0] * x + v["pivot"][1] * z, y


# cordon de retenue : d'une echancrure de l'habillage du montant avant (fixe) [P] n330kt_XF a l'aile du caisson de la porte [M] n330kt_ml_pil ; porte fermee il pend en boucle entre les deux, porte ouverte il contourne l'arete de la baie par le dehors
CORDON = (np.array([23.731, 1.444, -115.284]), np.array([24.15, 1.86, -116.36])); CORDON_TOUR = 70.4          # CORDON_TOUR : la boucle tourne de cet angle autour de la ligne des deux attaches pendant l'ouverture [D]

# tige de retenue basse [M] n330kt_ml_pil : de la chape de l'encadrement (fixe) a une fente du chant avant de la porte ; porte fermee, elle est rentree dans la porte. Le mouvement est une deduction [E] : tige qui coulisse dans la fente, montree comme un element qui s'allonge
TIGE = (np.array([23.7648, -4.0224, -116.7674]), np.array([23.7643, -4.0036, -117.4099]))          # 26/12 ; avant : (23.60, -4.03, -116.66), (23.45, -4.00, -117.43)

GROUPES = {"PP_LEVIER_EXT": dict(anim="pilote", parent="PORTE_PILOTE", origine=tuple(EXT)), "PP_LEVIER_INT": dict(anim="pilote", parent="PORTE_PILOTE", origine=tuple(INT)),
           "PP_BOUTON": dict(anim="pilote", parent="PORTE_PILOTE", origine=tuple(BOUTON)), "PP_CORDON": dict(anim="pilote", parent="FUSELAGE", origine=tuple(CORDON[0])), "PP_CORDON_BAS": dict(anim="pilote", parent="FUSELAGE", origine=tuple(TIGE[0]))}
# reperes de verrouillage : les quatre disques verts reculent ensemble de 3 mm derriere les disques rouges rayes de blanc, fixes, des que le levier interieur commence a tourner [E]
REPERES_GLISSE = (.110, .035, .004); GROUPES["PP_REPERES"] = dict(anim="pilote", parent="PORTE_PILOTE", origine=(20.0, 20.0, -134.0))
GROUPES.update({n: dict(anim="pilote", parent="PORTE_PILOTE", origine=tuple(axe_pene(v)[0])) for n, v in PENES.items()})


def glisse(v):
    M = np.eye(4); M[:3, 3] = v; return M


def part(k, a, b):
    """avancement propre d'une phase entre a et b de l'etape."""
    return min(max((k - a) / (b - a), 0.0), 1.0)


def pose_cordon(P, t):
    """cordon : une attache reste sur le montant, l'autre suit la porte (matrice P) ; t : avancement de la porte, de 0 a 1"""
    A, B = CORDON; return F.etire(A, B, A, F.applique(P, B[None])[0]) @ F.matrice(A, B, CORDON_TOUR * t)


def pose_tige(P):
    """tige basse : l'axe de la chape reste sur l'encadrement, l'autre bout suit la porte (matrice P)"""
    A, B = TIGE; return F.etire(A, B, A, F.applique(P, B[None])[0])


def pose(M, e):
    c = F.chrono("pilote", e["pilote"]); k = c["poignee"]; P = M["PORTE_PILOTE"]; R = {}
    b, t = F.doux(part(k, .05, .45)), F.doux(part(k, .40, 1.0))                                       # d'abord la bascule, ensuite le tour
    R["PP_LEVIER_EXT"] = P @ F.matrice(EXT, EXT + EXT_N, EXT_TOUR * t) @ F.matrice(EXT, EXT + (0, 1, 0), EXT_BASCULE * b)
    R["PP_LEVIER_INT"] = P @ glisse(np.array([-1.0, 0, 0]) * INT_TIRE * F.doux(part(k, .15, .38))) @ F.matrice(INT, INT + (1, 0, 0), INT_TOUR * t)
    R["PP_BOUTON"] = P @ glisse(np.array([1.0, 0, 0]) * BOUTON_COURSE * (F.doux(part(k, 0, .15)) - F.doux(part(k, .85, 1.0))))
    for n, v in PENES.items(): o, y = axe_pene(v); R[n] = P @ F.matrice(o, o + y, v["angle"] * F.doux(part(k, .35, 1.0)))
    R["PP_REPERES"] = P @ glisse(np.array(REPERES_GLISSE) * F.doux(part(k, .40, .50)))
    R["PP_CORDON"] = pose_cordon(P, c["porte"]) if c["porte"] > 0 else np.eye(4)
    R["PP_CORDON_BAS"] = pose_tige(P) if c["porte"] > 0 else np.eye(4)
    return R
