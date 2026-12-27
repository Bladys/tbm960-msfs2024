# -*- coding: utf-8 -*-
"""
Cotes et cinematique du train avant du TBM 960 (modele courant, 2024 et suivants, jambe a phare a diodes). Unites : pouces et degres.

Deux reperes, main droite dans l'ordre (gauche de l'avion, haut, avant) :
  H = (x, y, a) : repere du nez, commun avec l'helice, le moteur et le capot. x > 0 = cote GAUCHE de l'avion, y vers le haut, a vers le nez,
                  0 = axe de l'helice, plan des axes de pales. s = -3,85 - a. Bras officiel : a = 43,25 - bras.
  T = (X, Y, Z) : repere de la jambe, train sorti, avion pose (etat statique = etat modelise). Y le long de l'axe de la jambe, vers le haut ;
                  Z vers l'avant ; X vers la gauche de l'avion ; origine sur l'axe de la jambe, a hauteur de l'essieu.
Origine de chaque cote : [O] document officiel (PIM TBM 960, manuels de l'atterrisseur et des roues)  [P] mesuree sur photo calee (TBM 960 de 2024 vu de face,
  N961PG cote droit, F-HAHF cote gauche, photo officielle "Warranties" de trois quarts avant gauche, photo officielle en vol train rentre, sept images de la video)
  [V] reconstruite en trois dimensions sur des videos (TBM 900 : interieur du puits ; TBM 850 : relevage sur verins)  [C] piece reelle de TBM 700 photographiee  [D] dessin officiel  [E] estimee
"""
import math
import numpy as np

INCL = 14.6                                       # [P] inclinaison de la jambe vers l'arriere (le haut est en arriere du bas)
_c, _s = math.cos(math.radians(INCL)), math.sin(math.radians(INCL))
AXE = (0.0, 0.0, .286)                            # essieu dans T : il est un peu en avant de l'axe de la jambe [P]
ESSIEU = (0.0, -47.60, -46.30)                    # essieu dans H, avion pose : bras officiel 2,275 m [O], hauteur [P]
ORIGINE = np.array([0.0, ESSIEU[1] - AXE[2] * _s, ESSIEU[2] - AXE[2] * _c])
T2H = np.eye(4); T2H[:3, :3] = [[1, 0, 0], [0, _c, _s], [0, -_s, _c]]; T2H[:3, 3] = ORIGINE
H2T = np.linalg.inv(T2H)
R_LIBRE, R_CHARGE = 6.94, 6.40                    # rayon du pneu 5.00-5 : libre [O] 13,65 a 14,20 in de diametre ; ecrase [P]
SOL = ESSIEU[1] - R_CHARGE                        # plan du sol, avion pose : -54,0


def t(X, Y, Z):
    """Point du repere de la jambe -> repere du nez."""
    return tuple(float(v) for v in (T2H @ np.array([X, Y, Z, 1.0]))[:3])


def dt(X, Y, Z):
    """Direction du repere de la jambe -> repere du nez."""
    return tuple(float(v) for v in T2H[:3, :3] @ np.array([X, Y, Z], float))


def h(x, y, a):
    """Point du repere du nez -> repere de la jambe."""
    return tuple(float(v) for v in (H2T @ np.array([x, y, a, 1.0]))[:3])


# ------------------------------------------------------------------ amortisseur
DETENTE = 5.00                                    # de la position statique a la detente complete, 127 mm : [V] 122 mm sur un TBM 960 de 2024, [P] 130 +-12 mm
ECRASEMENT = 2.30                                 # de la position statique a la compression complete [O] 57 a 63 mm
R_TIGE = .925                                     # tube chrome [P] 47 mm de diametre

# ------------------------------------------------------------------ corps fixe (repere T)
PIVOT_T = (0.0, 27.75, 2.10)                      # axe des tourillons, parallele a X. Hauteur : 5,7 in au-dessus de l'axe chrome et 3,1 au-dessus du pave a numeros sur la fonderie [C] ; bords de l'ame et bras caches par le bord du puits sur la photo de face [P]. Avance : [D] 42 mm, [V] 33 a 49 mm, [C] 49 +-8 mm
X_TOURILLON = 5.95                                # bout des bras [C] [D] 297 a 330 mm d'un bout a l'autre ; diametre du bout 2,2 in
R_TOURILLON = 1.10
Y_SOMMET = 29.15                                  # dessus du corps moule, rayon 2,10 [C] [D] ; la bague de tete et la came de direction, tournantes, sont posees dessus
Y_BAGUES = (24.0, 19.4)                           # deux bagues creme qui encadrent le manchon a oreille [P]
R_CORPS = 1.82                                    # tube du corps [D] 87 mm, [C] 87 a 99 mm, [P] 87 a 90 mm
Y_JUPE = 14.20                                    # bord inferieur de la jupe fixe (devant ; il remonte derriere) [P] [C]
R_JUPE = 2.28                                     # partie ronde de la jupe ; avec la facette et les oreilles : 2,45 a gauche, 2,35 a droite [P]
AXE_VERIN_T = (-3.80, 21.95, 2.55)                # oeil de la tige du verin, sur l'axe chrome avant ; centre de l'oeil dore [P] [C]
Y_AXE_AVANT, Z_AXE_AVANT = 21.95, 2.55            # axe chrome transversal (parallele a X), diametre 25 mm, devant le corps [P]
GALET_T = (2.0, 14.32, -4.93)                     # galet noir au bout du bras arriere gauche [P]
BRAS_GALET_T = ((.52, 17.95, -2.55), (.52, 16.45, -2.55))   # ses deux boulons noirs transversaux (paralleles a X), dans le bossage arriere du corps ; entraxe 38 mm [P]
PHARE_T = (1.82, 19.23, 4.62)                     # centre de la glace du phare [P] ; normale inclinee de PHARE_INCL dans le plan YZ
PHARE_INCL = 12.6                                 # la normale du phare est a 12,6 deg au-dessous de Z (donc 2 deg au-dessus de l'horizontale) [P]
PHARE_R = (2.17, 2.40)                            # rayon de la glace, rayon exterieur du collier

# ------------------------------------------------------------------ partie tournante et coulissante (repere T, position statique)
COMPAS_HAUT_T = (0.0, 13.45, 2.15)                # pivot du compas superieur sur le collier tournant, axe X, bouts a X = +-1,86 [P]
COMPAS_BAS_T = (0.0, 8.875, 2.47)                 # pivot du compas inferieur sur la tete de fourche, bouts a X = +-1,88 [P]
COMPAS_GENOU_T = (0.0, 11.55, 7.16)               # boulon commun, de X = +1,28 a X = -0,86 [P]
Y_COLLIER = (12.50, 14.25)                        # collier tournant : bas et haut [P] 44 a 46 mm de haut ; 2,4 in de tube chrome visible dessous, avion pose
FOURCHE = dict(tete_y=(7.8, 9.95), coude=((1.7, 8.0, 0.0), (3.3, 8.3, .05)), bras_x=3.75, bras_d=1.83, bout_x=4.95)   # demi-fourche a gauche [P] : bras X 2,84 a 4,67 de Y 5,2 a 1,3
JANTE = dict(r_rebord=3.25, demi_largeur=2.18, r_siege=2.50)    # [O] 5 in au siege, 3,50 in entre rebords
PNEU = dict(r=R_LIBRE, demi_largeur=2.46, r_epaule=6.2, x_epaule=2.1, rainures=(-.83, .83))   # [O] [P] trois nervures, deux rainures

# ------------------------------------------------------------------ soute, trappes et ventre (repere H)
A_AVANT, A_ARRIERE = -45.05, -87.30               # bords avant et arriere des trappes [P] [V]
A_PUITS_AR = -93.00                               # bord arriere de l'ouverture, dans le ventre : [V] -91,2 et -92,0 sur deux images d'un TBM 900 ; la fente derriere les trappes laisse passer le pneu
A_JOINT_PORTE = -80.70                            # pli des trappes : au-dela, le panneau est plie vers l'exterieur [P]
PLI_PORTE = 12.7                                  # angle du pli : 1,46 in de descente au bord de fuite, trappes fermees ; laisse la place au bas du pneu et sert de sortie d'air [P] trois photos concordantes
FENTE_PORTE = 1.10                                # largeur de la bande de charniere, qui n'est pas pliee ; une fente la separe du volet [P]
EP_PORTE = 1.0                                    # epaisseur des trappes [P]
OUVERT_G, OUVERT_D = 87.0, 82.0                   # ouverture : la gauche est presque verticale, la droite penche de 8 deg vers l'interieur [P]
DEMI_SOUTE = 7.40                                 # demi-largeur interieure de la soute
A_CAISSON = -75.2                                 # derriere la cloison pare-feu, le puits est un caisson ferme, creme ; devant, il est ouvert sur le compartiment moteur [V]
CAISSON = [(-75.2, -8.9), (-90.4, -8.9), (-93.3, -10.4), (-93.15, -25.6)]      # profil (a, y) du caisson : plafond puis paroi arriere [E] ; joints horizontaux de la paroi a y = -9,7 et -19,3 [P]


def x_charniere(a):
    """Demi-ecartement des lignes de charniere, donc largeur de chaque trappe : 5,95 a l'avant, 6,35 a l'arriere [P] (6,0 a 6,4 mesure sur trois avions)."""
    return 5.95 + .40 * (A_AVANT - a) / (A_AVANT - A_ARRIERE)


_VENTRE = [(-77.35, 0.0), (-80, .03), (-85, .11), (-88, .16), (-91, .21), (-94, .275), (-98, .36), (-103, .47), (-109, .60), (-115, .75), (-121, .91)]        # descente du ventre derriere le capot [M] silhouettes de cinq avions, la meme table que le fuselage


def y_ventre(a):
    """Hauteur de la peau au milieu du ventre ; derriere le capot (a < -77,35) elle descend un peu plus vite [P]."""
    from cotes_moteur import creux, leve
    return float(leve(-3.85 - a)) - float(creux(-3.85 - a)) if a >= -77.35 else -float(creux(73.5)) - float(np.interp(-a, [-q[0] for q in _VENTRE], [q[1] for q in _VENTRE]))


# ouvertures du ventre, relevees sur la photo de face puis recalees sur le bord avant des trappes [P] ; toutes symetriques sauf la goulotte
OUIES = [dict(a0=-49.9, a1=-52.3, x0=7.7, x1=11.9), dict(a0=-54.5, a1=-57.0, x0=7.7, x1=12.1), dict(a0=-59.1, a1=-61.7, x0=7.7, x1=12.3)]    # trois ouies par cote, mesurees par l'atelier capot : bord avant, levre arriere, bouts ; ouverture vers l'arriere
OVALE = dict(x=11.4, a=-68.35, r=2.42)             # un trou rond affleurant par cote : sortie du separateur ("two apertures located under engine cowling" [O])
GOULOTTE = dict(x=(-11.59, -9.15), a=(-46.03, -48.47), r=1.22)      # goulotte d'evacuation, cote DROIT seulement
JOINT_AV_VENTRE = [(0, 35.35), (5.1, 35.08), (10, 34.32), (12, 33.93), (15.5, 33.1)]       # joint avant du capot inferieur sous le ventre : (|x|, s) [P]
JOINT_LONG = [(-39.0, 12.3), (-45.0, 12.75), (-52.6, 13.2), (-60.0, 13.7), (-68.4, 14.1), (-77.3, 14.25)]                               # joints longitudinaux du panneau de ventre : (a, |x|) ; vis quart de tour a l'exterieur, a = -46,9, -54,7, -62,7, -71,0 [P]

# ------------------------------------------------------------------ relevage : pivot, verin, arbre des trappes, direction
PIVOT = t(*PIVOT_T)                               # axe des tourillons dans H
RENTREE = 106.25                                  # angle de relevage, vers l'arriere ; [P] 109 +-4 par une autre mesure ; [E] seule plage ou la jambe passe sous l'arbre des trappes et ou le phare et le pneu restent au-dessus des trappes fermees
AXE_VERIN = t(*AXE_VERIN_T)                       # oeil de tige, train sorti
VERIN_AR = (-4.30, -16.30, -77.80)                # articulation arriere du corps : oeil releve en (684,142) sur l'image 6:50 d'un TBM 900 (z1ljcq), a l'endroit ou le rapport des longueurs sorti / rentre est celui du fabricant, 1,422 [V] [O] ; train sorti, pente de 18,6 deg : le corps reste cache derriere l'oreille de la jambe, comme sur la photo de face du 960 (28kemb) [P]
R_VERIN = 1.422                                   # corps de 72 mm : les longueurs 20,90 et 29,72 in donnent 7,35 D et 10,45 D, les proportions de l'image du fabricant, pour D = 2,844 in [O] ; mesure directe 75 mm [P] ; tige 0,45 D
ARBRE = (0.0, -15.20, -69.80)                     # arbre de commande des trappes, parallele a x [V] -16,1 +-0,9 et -71,8 +-1,3 ; avance pour que le galet travaille dans un bras de came court et presque droit, comme la piece reelle [C]
R_ARBRE = .40                                     # tube blanc [V] 20 mm ; manchons d'extremite 0,48
ARBRE_X = (-3.90, 3.90)                           # milieu des paliers de l'arbre, dans la bande noire de la photo du 960 (28kemb) [F] ; droite par symetrie [E]
MANIVELLE_R = 3.50                                # leviers doubles triangulaires, pendants quand les trappes sont ouvertes [V]
MANIVELLE_X = {1: 2.75, -1: -1.40}                # plans des deux leviers [V] 2,5 et -1,2 +-0,3
ENGAGE = 89.85                                    # angle de jambe ou le galet touche le bras de came, garde tel qu'il etait [V] 92 +-3 : les trappes restent ouvertes jusque-la
BIELLE_PORTE = {1: dict(u=2.4, v=1.25), -1: dict(u=2.15, v=1.05)}            # point d'accroche sur la trappe : a u de la charniere, v au-dessus de la face exterieure [V] ; a droite, u ramene de 2,5 a 2,15 : l'image 6:50 d'un TBM 900 (z1ljcq) demande 0,3 in de moins et la photo de face du 960 (3l95vt) plus de 1 in [V] [P]
# direction : pieces reelles T700A3250... de TBM 700 [C], reconnues en place dans le puits d'un TBM 900 [V] et sur la photo officielle [P]
DIR_ARBRE = dict(x=7.20, z=-.75, y=(25.05, 31.45), r=.31)      # T : deux arbres canneles paralleles a la jambe, derriere les rotules, un par attache ; bouts canneles 1,28 in
DIR_DOUILLE = dict(y=(26.42, 30.28), r=.77)                    # T : douille soudee sur l'attache, deux cages a aiguilles
DIR_GALET = dict(x=3.56, z=-.58, r=.34, y=(29.93, 30.42))      # T : galet d'acier au bout de chaque levier a galet, il pousse le bord arriere de la came ; levier de 3,65 in, y 30,55 a 31,35 ; long manchon blanc au-dessus, r 0,375, jusqu'a y 33,2 ; ainsi place, le galet qui ne pousse pas reste a moins de 0,03 in de la came de -28 a +28 deg
DIR_CAME = dict(y=(29.97, 30.22), r=2.12, r_int=1.38, z_ar=-.24, z_av=.93, x_oreille=4.90, y_boulon=29.40)       # T : came en fer a cheval, sommet vers l'arriere, ouverte devant ; deux bras lateraux, bord arriere droit a z_ar ; oreilles tournees vers le BAS avec boulon de butee, tete vers l'arriere
DIR_BAGUE = dict(y=(29.17, 29.97), r=2.12, r_int=1.34)         # T : bague de tete, goupillee sur le tube tournant, elle porte la came
DIR_LIAISON = dict(y=25.55, bras=4.50)                         # T : la bielle de liaison relie les bouts des leviers bas (levier en V a droite, levier droit a gauche), qui pointent vers l'AVANT ; barre horizontale vue devant le haut de la jambe [P]
DIR_V2 = dict(bras=4.35, angle=120.0, y=26.51)                 # T : deuxieme bras du levier en V, vers l'exterieur et l'arriere : il recoit la bielle qui vient du levier-relais ; bout releve de 0,06 in : la bielle passe a plus de 0,1 in de la peau du capot a tous les braquages [E]
RELAIS = dict(pivot=(-8.10, -23.20, -73.00), a=(-2.96, -23.20, -73.00), b=(-4.12, -23.20, -72.20))                # H : levier-relais plat, axe vertical, devant la cloison ; a = tige du tube a ressort, b = bielle de direction [V] [C]
RESSORT = dict(r=.58, collier=-78.0, r_collier=.86, r_tige=.33, trou=(-4.40, -24.00, -92.0))                    # H : bielle a ressort, long tube blanc qui sort de la paroi arriere par un passe-cloison noir ; collier blanc puis tige chromee et chape [P] ; axe, diametre et collier releves sur trois images de la video d'un TBM 900, cameras calees [V][V] [C]
Y_BRIDE = 28.85                                     # T : face de la bride du corps qui porte l'amortisseur de shimmy
AMORT = dict(fixe=(1.77, 30.36, 1.94), mobile=(-1.25, 31.01, .26))        # T : amortisseur de shimmy, entre l'axe fixe visse sur la bride avant gauche du corps et le doigt fixe sur le pied avant droit de la came [C] ; corps [E]


def rx(deg, p):
    """Rotation autour de l'axe x passant par p (repere H). Angle positif = la jambe se releve : le bas part vers l'arriere puis vers le haut."""
    q = math.radians(deg); c, s = math.cos(q), math.sin(q); M = np.eye(4); M[1:3, 1:3] = [[c, -s], [s, c]]; p = np.asarray(p, float); M[:3, 3] = p - M[:3, :3] @ p; return M


def raxe(deg, p, d):
    """Rotation autour d'une droite quelconque (point p, direction d), regle de la main droite dans (x, y, a)."""
    d = np.asarray(d, float) / np.linalg.norm(d); q = math.radians(deg); K = np.array([[0, -d[2], d[1]], [d[2], 0, -d[0]], [-d[1], d[0], 0]]); R = np.eye(3) + math.sin(q) * K + (1 - math.cos(q)) * K @ K
    M = np.eye(4); M[:3, :3] = R; p = np.asarray(p, float); M[:3, 3] = p - R @ p; return M


def _tr(v): M = np.eye(4); M[:3, 3] = v; return M


def _pt(M, p): return (M @ np.r_[np.asarray(p, float), 1.0])[:3]


def _vers(p, d0, d1, q=None):
    """Isometrie qui amene le point p en q et la direction d0 sur d1 par le plus court chemin."""
    q = p if q is None else q; d0, d1 = (np.asarray(d, float) / np.linalg.norm(d) for d in (d0, d1)); v = np.cross(d0, d1); n = np.linalg.norm(v)
    M = np.eye(4) if n < 1e-9 else raxe(math.degrees(math.atan2(n, d0 @ d1)), (0, 0, 0), v); M[:3, 3] = np.asarray(q, float) - M[:3, :3] @ np.asarray(p, float); return M


def longueur_verin(phi): return float(np.linalg.norm(_pt(rx(phi, PIVOT), AXE_VERIN) - np.array(VERIN_AR)))


L_SORTI, L_RENTRE = longueur_verin(0), longueur_verin(RENTREE)


def angle_jambe(k):
    """k = 0 : train rentre, 1 : train sorti. La tige du verin avance a vitesse constante [V]."""
    L = L_RENTRE + (L_SORTI - L_RENTRE) * float(np.clip(k, 0, 1)); a, b = 0.0, RENTREE
    for _ in range(60):
        m = (a + b) / 2
        a, b = (m, b) if longueur_verin(m) > L else (a, m)
    return (a + b) / 2


JEU_ARRIERE = .10


def detente_en_l_air(phi):
    """Compression de l'amortisseur train en l'air, pour l'angle phi : detente complete, puis raccourci par l'appui du pneu sur le bord et la paroi arriere du puits [E]."""
    J = rx(phi, PIVOT); ax = np.array(dt(0, 1, 0)); bord = np.array([y_ventre(A_PUITS_AR), A_PUITS_AR])

    def jeu(c):
        e = _pt(J, np.array(t(*AXE)) + ax * c)
        return (float(np.hypot(*(e[1:] - bord))) if e[1] < bord[0] else float(e[2] - bord[1]) if e[2] > bord[1] else -9.0) - R_LIBRE - JEU_ARRIERE
    if phi < 60 or jeu(-DETENTE) >= 0:
        return -DETENTE
    a, b = -DETENTE, ECRASEMENT
    for _ in range(50):
        m = (a + b) / 2
        a, b = (a, m) if jeu(m) >= 0 else (m, b)
    return (a + b) / 2


# ------------------------------------------------------------------ trappes : arbre, leviers, bielles
def _charniere(c):
    """Axe de charniere de la trappe du cote c (+1 gauche, -1 droite) : point et direction (vers l'avant), sur la peau exterieure."""
    p, q = (np.array([c * x_charniere(a), y_ventre(a), a]) for a in (A_AVANT, A_JOINT_PORTE)); d = p - q; return q, d / np.linalg.norm(d)


def m_porte(c, deg):
    """Trappe du cote c ouverte de deg, a partir de la position fermee."""
    p, d = _charniere(c); return raxe(c * deg, p, d)


def ouverture(c): return OUVERT_G if c > 0 else OUVERT_D


def accroche(c): p, d = _charniere(c); k = (ARBRE[2] - p[2]) / d[2]; q = p + k * d; b = BIELLE_PORTE[c]; return q + np.array([-c * b["u"], b["v"], 0])          # axe de la chape, trappe fermee


def _bout(c, sigma): q = math.radians(_REPOS[c] + sigma); return np.array([MANIVELLE_X[c], ARBRE[1] - MANIVELLE_R * math.cos(q), ARBRE[2] + MANIVELLE_R * math.sin(q)])


_REPOS = {c: math.degrees(math.atan2(*(lambda D: (D[2] - ARBRE[2], ARBRE[1] - D[1]))(_pt(m_porte(c, ouverture(c)), accroche(c))))) for c in (1, -1)}      # trappes ouvertes, levier et bielle sont alignes : point mort
L_BIELLE = {c: float(np.linalg.norm(_bout(c, 0) - _pt(m_porte(c, ouverture(c)), accroche(c)))) for c in (1, -1)}
bout_manivelle = _bout                            # (cote, rotation de l'arbre) -> axe du bout du levier


def _fermeture(c):
    """Rotation de l'arbre qui ferme la trappe c."""
    A = accroche(c); f = lambda s: float(np.linalg.norm(_bout(c, s) - A)) - L_BIELLE[c]; a, b = 0.0, 150.0
    for _ in range(60):
        m = (a + b) / 2
        a, b = (m, b) if f(m) < 0 else (a, m)
    return (a + b) / 2


COURSE = {c: _fermeture(c) for c in (1, -1)}
COURSE_ARBRE = max(COURSE.values())


def angle_porte(c, sigma):
    """Ouverture de la trappe pour une rotation sigma de l'arbre : longueur de bielle constante."""
    P, L, A = _bout(c, sigma), L_BIELLE[c], accroche(c); o = ouverture(c)
    if sigma <= 0: return o
    f = lambda d: float(np.linalg.norm(_pt(m_porte(c, d), A) - P)) - L; a, b = 0.0, o - 1e-6                   # la distance croit avec l'ouverture
    if f(a) >= 0: return 0.0
    for _ in range(50):
        m = (a + b) / 2
        a, b = (m, b) if f(m) < 0 else (a, m)
    return (a + b) / 2


CAME = [(ENGAGE, 0.0), (92.0, .074), (94.0, .180), (96.5, .347), (99.0, .512), (101.5, .665), (104.0, .827), (105.3, .922), (RENTREE, 1.0)]      # loi du bras de came : (angle de jambe, part de la course de l'arbre) ; la fermeture suit la remontee du pneu [E]


def _monotone(x):
    """Interpolation cubique monotone de CAME (methode de Fritsch et Carlson), sans scipy : absent du Python de Blender."""
    X, Y = np.array(CAME, float).T; h_ = np.diff(X); d = np.diff(Y) / h_; m = np.zeros(len(X)); w1, w2 = 2 * h_[1:] + h_[:-1], h_[1:] + 2 * h_[:-1]; m[1:-1] = (w1 + w2) / (w1 / d[:-1] + w2 / d[1:])

    def bout(h0, h1, d0, d1):
        q = ((2 * h0 + h1) * d0 - h0 * d1) / (h0 + h1); return 0.0 if q * d0 <= 0 else 3 * d0 if d0 * d1 <= 0 and abs(q) > 3 * abs(d0) else q
    m[0], m[-1] = bout(h_[0], h_[1], d[0], d[1]), bout(h_[-1], h_[-2], d[-1], d[-2]); i = int(np.clip(np.searchsorted(X, x) - 1, 0, len(h_) - 1)); u = (x - X[i]) / h_[i]
    return Y[i] * (1 + 2 * u) * (1 - u) ** 2 + m[i] * h_[i] * u * (1 - u) ** 2 + Y[i + 1] * u * u * (3 - 2 * u) + m[i + 1] * h_[i] * u * u * (u - 1)


def angle_arbre(phi):
    """Rotation de l'arbre des trappes : 0 = trappes ouvertes (leviers pendants), COURSE_ARBRE = trappes fermees. La forme du bras de came en decoule (voir profil_came)."""
    if phi <= CAME[0][0]: return 0.0
    return COURSE_ARBRE * float(np.clip(_monotone(min(phi, RENTREE)), 0, 1))


def galet(phi): return _pt(rx(phi, PIVOT), t(*GALET_T))


def profil_came(n=41):
    """Lieu du centre du galet dans le repere de l'arbre au repos (trappes ouvertes) : liste (y, a). Le bras de came suit cette courbe."""
    P = []
    for f in np.linspace(CAME[0][0], RENTREE, n): P.append(_pt(rx(angle_arbre(f), ARBRE), galet(f))[1:])        # rotation inverse de celle de l'arbre
    return np.array(P)


# ------------------------------------------------------------------ compas et direction
def _compas(c):
    """Genou des compas pour une compression c : point (Y, Z) dans T, et angles de rotation des deux branches (deg, autour de +X dans T)."""
    U, L0, K0 = (np.array(p[1:]) for p in (COMPAS_HAUT_T, COMPAS_BAS_T, COMPAS_GENOU_T)); r1, r2 = np.linalg.norm(K0 - U), np.linalg.norm(K0 - L0); L = L0 + [c, 0]; D = L - U; d = np.linalg.norm(D); a = (r1 * r1 - r2 * r2 + d * d) / (2 * d)
    e = D / d; n = np.array([-e[1], e[0]]); n = n if n[1] > 0 else -n; K = U + a * e + math.sqrt(max(r1 * r1 - a * a, 0)) * n; g = lambda p, q: math.degrees(math.atan2(q[1] - p[1], q[0] - p[0])); return K, g(U, K) - g(U, K0), g(L, K) - g(L0, K0)


_AX = dt(0, 1, 0)                                                                            # axe de la jambe (et des deux arbres de direction) dans H


def ry(deg, x=0.0, z=0.0):
    """Rotation autour de l'axe de la jambe, ou d'une parallele passant par (X, Z) du repere T. Positif : l'avant va vers la gauche."""
    return raxe(deg, t(x, 0, z), _AX)


LEVIER_L = math.hypot(DIR_ARBRE["x"] - DIR_GALET["x"], DIR_GALET["z"] - DIR_ARBRE["z"])


def angle_leviers(braquage):
    """Rotation commune des deux arbres de direction : le galet qui pousse reste au contact du bord arriere de la came. Signe contraire a celui du braquage."""
    b = min(abs(braquage), 28.0); q = math.radians(b); u, w = DIR_ARBRE["x"] - DIR_GALET["x"], DIR_GALET["z"] - DIR_ARBRE["z"]; zc = DIR_GALET["z"]

    def f(g):                                                                                # levier droit, braquage a gauche
        a = math.radians(-g); X = -DIR_ARBRE["x"] + u * math.cos(a) + w * math.sin(a); Z = DIR_ARBRE["z"] - u * math.sin(a) + w * math.cos(a); return X * math.sin(q) + Z * math.cos(q) - zc
    if b < 1e-6: return 0.0
    lo, hi = 0.0, 60.0
    for _ in range(50):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if f(m) < 0 else (lo, m)
    return -math.copysign((lo + hi) / 2, braquage)


def bout_liaison(c): return np.array(t(c * DIR_ARBRE["x"], DIR_LIAISON["y"], DIR_ARBRE["z"] + DIR_LIAISON["bras"]))         # axe de la bielle de liaison sur le levier du cote c


def bout_v2(): q = math.radians(DIR_V2["angle"]); return np.array(t(-DIR_ARBRE["x"] - DIR_V2["bras"] * math.sin(q), DIR_V2["y"], DIR_ARBRE["z"] + DIR_V2["bras"] * math.cos(q)))


BIELLE_DIR_AV, RELAIS_A, RELAIS_B, RELAIS_P = bout_v2(), np.array(RELAIS["a"]), np.array(RELAIS["b"]), np.array(RELAIS["pivot"])
PEDALES_LOIN = RELAIS_A + (np.array(RESSORT["trou"]) - RELAIS_A) * 1.7                          # bout du tube a ressort, dans la cabine


def etat(sortie=1.0, compression=0.0, braquage=0.0, roue=0.0):
    """Matrices 4x4 (repere H) de chaque groupe mobile, a appliquer aux pieces modelisees dans l'etat statique.
    sortie : 1 = sorti, 0 = rentre ; compression en pouces, de -DETENTE (detendu) a +ECRASEMENT, ou None = en l'air ; braquage en degres, positif = roue vers la gauche ; roue en degres, sens de la marche avant."""
    phi = angle_jambe(sortie); compression = detente_en_l_air(phi) if compression is None else compression
    J = rx(phi, PIVOT); ax = dt(0, 1, 0); O = t(0, 0, 0); S = raxe(braquage, O, ax); C = _tr(np.array(ax) * compression); _, b1, b2 = _compas(compression); X = (1.0, 0, 0)
    sg = angle_arbre(phi); M = dict(FIXE=np.eye(4), JAMBE=J, TOURNANT=J @ S, COULISSANT=J @ S @ C)
    M["COMPAS_HAUT"] = J @ S @ raxe(b1, t(*COMPAS_HAUT_T), X); M["COMPAS_BAS"] = J @ S @ C @ raxe(b2, t(*COMPAS_BAS_T), X); M["ROUE"] = J @ S @ C @ raxe(roue, t(*AXE), X)
    p0, p1, o = np.array(AXE_VERIN), _pt(J, AXE_VERIN), np.array(VERIN_AR); V = _vers(o, p0 - o, p1 - o); M["VERIN_CORPS"] = V; M["VERIN_TIGE"] = _tr((p1 - o) / np.linalg.norm(p1 - o) * (np.linalg.norm(p1 - o) - np.linalg.norm(p0 - o))) @ V
    M["ARBRE_PORTES"] = rx(-sg, ARBRE)
    for c, n in ((1, "G"), (-1, "D")):
        d = angle_porte(c, sg); o_ = ouverture(c); M["PORTE_" + n] = m_porte(c, d) @ np.linalg.inv(m_porte(c, o_)); A0, A1 = _pt(m_porte(c, o_), accroche(c)), _pt(m_porte(c, d), accroche(c)); P0, P1 = _bout(c, 0), _bout(c, sg); M["BIELLE_PORTE_" + n] = _vers(P0, A0 - P0, A1 - P1, P1)
    g = angle_leviers(braquage); X_, Z_ = DIR_ARBRE["x"], DIR_ARBRE["z"]
    for c, n in ((1, "G"), (-1, "D")): M["LEVIER_GALET_" + n] = ry(g, c * X_, Z_)                            # fixes a l'avion : ils ne suivent pas la jambe au relevage
    q0 = bout_liaison(-1); M["BIELLE_LIAISON"] = _tr(_pt(M["LEVIER_GALET_D"], q0) - q0)
    v0 = BIELLE_DIR_AV; v1 = _pt(M["LEVIER_GALET_D"], v0); L = np.linalg.norm(v0 - RELAIS_B); f = lambda d: float(np.linalg.norm(_pt(raxe(d, RELAIS_P, (0, 1, 0)), RELAIS_B) - v1)) - L; d0 = 0.0
    if abs(g) > 1e-6:
        a_, b_ = (0.0, 70.0) if f(1.0) * f(0.0) <= 0 or abs(f(8.0)) < abs(f(-8.0)) else (-70.0, 0.0)          # du cote ou la bielle garde sa longueur
        for _ in range(50):
            m = (a_ + b_) / 2
            a_, b_ = (m, b_) if (f(m) > 0) == (f(a_) > 0) else (a_, m)
        d0 = (a_ + b_) / 2
    G = raxe(d0, RELAIS_P, (0, 1, 0)); M["LEVIER_RELAIS"] = G; w1 = _pt(G, RELAIS_B); M["BIELLE_DIRECTION"] = _vers(v0, RELAIS_B - v0, w1 - v1, v1)
    s0, s1 = RELAIS_A, _pt(G, RELAIS_A); z = PEDALES_LOIN; Lp = np.linalg.norm(z - s0); z1 = np.array([z[0], z[1], s1[2] - math.sqrt(Lp ** 2 - (z[0] - s1[0]) ** 2 - (z[1] - s1[1]) ** 2)]); M["BIELLE_RESSORT"] = _vers(s0, z - s0, z1 - s1, s1)
    a0, m0 = (np.array(t(*AMORT[k])) for k in ("fixe", "mobile")); a1, m1 = _pt(J, a0), _pt(J @ S, m0); M["AMORT_CORPS"] = _vers(a0, _pt(J, m0) - a1, m1 - a1, a1) @ _tr(-a0) @ np.eye(4)
    Jr = J.copy(); Jr[:3, 3] = 0; V0 = _pt(J, m0) - a1; V1 = m1 - a1; T_ = _vers((0, 0, 0), V0, V1); M["AMORT_CORPS"] = _tr(a1) @ T_ @ Jr @ _tr(-a0); M["AMORT_TIGE"] = _tr(m1) @ T_ @ Jr @ _tr(-m0)
    return M


GROUPES = ("FIXE JAMBE TOURNANT COULISSANT COMPAS_HAUT COMPAS_BAS ROUE VERIN_CORPS VERIN_TIGE ARBRE_PORTES PORTE_G PORTE_D BIELLE_PORTE_G BIELLE_PORTE_D "
           "LEVIER_GALET_G LEVIER_GALET_D BIELLE_LIAISON BIELLE_DIRECTION LEVIER_RELAIS BIELLE_RESSORT AMORT_CORPS AMORT_TIGE").split()

# ------------------------------------------------------------------ interfaces entre modules (repere T sauf indication)
AXE_CHROME = dict(x=(1.62, -4.42), r=.49)         # axe avant du verin, porte par la jambe : bout ouvert dans l'oreille gauche, sort de l'oreille droite
OREILLE_D, OREILLE_G = (-3.10, -1.55), (.42, 1.45)      # joues du double support avant : X mini, X maxi [P]
OEIL_TIGE = dict(x=(-4.31, -3.29), r=1.28, alesage=.50)       # oeil dore de la tige du verin [P] 26 x 62 mm
NERVURE_PHARE = dict(x=(-.21, .21), y=(16.2, 18.75), z=(1.6, 2.92), trous_y=(18.12, 16.52), trous_z=2.70)      # nervure verticale devant le corps : deux boulons transversaux y tiennent le support du phare [P]
ALESAGE_JUPE = dict(r=1.98, y=16.6)               # interieur visible de la jupe, ouvert vers le bas
TUBE_TOURNANT = dict(r=1.33, y=(14.0, 29.70))     # tube tournant dans le corps [C] 67 mm : son bout haut est dans la bague de tete
PISTON_Y = (8.1, 19.3)                            # tube chrome : du fond de la tete de fourche a son bout haut, cache
MOYEU = dict(axe_r=.625, axe_x=(-2.45, 4.95), entretoise_x=(1.90, 2.26))      # essieu fixe : ce qui ne tourne pas est au module bas
# attaches de la jambe : deux trepieds de tubes blancs soudes, T700A3220002002 (gauche) et 003 (droite) [C] ; longueurs des pattes : 18,5 / 24,5 / 15,3 in, conformes aux pieces reelles
PALIER = dict(x=(6.50, 7.30), r=1.45, r_bague=.92, r_bille=.77, alesage=.53)      # |X| : anneau a rotule, centre sur l'axe des tourillons ; l'axe de tourillon (module corps) entre dedans, |X| 5,3 a 7,4, r 0,52
PATTE_A = dict(depart=(7.20, -19.89, -54.59), chape=(5.65, -14.80, -72.10), r=.79)            # H, cote gauche (x change de signe a droite) : grosse patte, de la douille a la chape sur la cloison ; elle porte vers l'interieur la platine grise du palier de l'arbre des trappes, au droit de ARBRE
PATTE_B = dict(depart=(7.20, -20.00, -52.60), bout=(16.10, -11.10, -73.40), r=.56)            # H : longue patte fine, vers la cloison, en dehors
PATTE_C = dict(depart=(7.00, -20.29, -51.54), bout=(9.50, -9.10, -42.30), r=.62)              # H : patte courte, vers l'oreille soudee au noeud bas du bati moteur
PATTE_RECENTRAGE = dict(x=(3.20, 6.70), coude=(-19.37, -49.24), pointe=(-19.11, -47.50))      # H (y, a) : tole pliee soudee sur l'anneau ; train rentre, le bord avant des bras de la came s'y appuie et tient la roue droite [C]
CHARNIERES = ((0.0, .059), (.429, .501), (.880, .952))      # trois charnieres par trappe, en fraction de la longueur de la trappe depuis l'avant [P]
DECOUPE_CLOISON = [(4.5, -8.80), (4.5, -13.0), (6.95, -13.0), (6.95, -25.6), (-8.0, -25.6), (-8.0, -22.6), (-6.75, -22.6), (-6.75, -13.70), (-4.5, -13.70), (-4.5, -8.80)]      # H (x, y) : passage de la jambe rentree, du verin et des trappes a travers la cloison pare-feu
BANDE_VENTRE = dict(a=(-77.35, -97.5), x=14.6)    # morceau de fuselage qui porte l'arriere du puits, derriere le capot


def paroi_puits(a):
    """Demi-largeur de l'ouverture dans le ventre."""
    return x_charniere(max(a, A_ARRIERE)) + .06
