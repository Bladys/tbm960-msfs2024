# -*- coding: utf-8 -*-
"""Cotes communes du fuselage du TBM 960 (= F). Repere H, pouces : x > 0 = GAUCHE de l'avion, y haut, a vers le nez, origine = axe de calage des pales.
bras officiel (m) = (43,25 - a) x 0,0254. Rien ici ne depend de Blender.

  contour(nom, d=0)      -> (carte, C) : contour ferme (u, a) d'une ouverture ou d'un panneau, decale de d vers l'exterieur du contour (d > 0 agrandit)
  dans(carte, nom, d)    -> le contour d'une ouverture dans la carte d'une autre piece
  trou(nom), panneau(nom)-> le meme, avec la demi-largeur de joint JEU : trou dans la peau, bord du panneau
  AXES                   -> charnieres des ouvrants : deux points et l'angle d'ouverture (degres, signe pour rot())
  rot(P, A, B, deg)      -> rotation de points autour de l'axe A -> B ; matrice(A, B, deg) : la meme en 4x4 (repere H)
  chrono(nom, t)         -> avancement 0..1 de chaque etape d'un ouvrant quand son animation est a t (0..1)
  etat(**kw)             -> matrices 4x4 des groupes communs, par rapport a l'etat FERME (identite quand tout est ferme et releve)
Provenance : [M] mesure par moi sur les photos calees (pointage/), [R] rapport de recherche, [O] manuel officiel, [E] estimation."""
import math
import numpy as np
import surface_fuselage as S
import tolerie as T
IN = .0254; PI = math.pi
arm = lambda a: (43.25 - np.asarray(a, float)) * IN
a_de = lambda b: 43.25 - np.asarray(b, float) / IN
JEU = .035                                        # demi-largeur des joints entre panneaux : fente visible de .07 in (1,8 mm)
EP_PEAU = .05                                     # epaisseur des toles de peau (1,2 mm)
GARNI = 2.6                                       # face interieure de la garniture de cabine : 2,6 in a l'interieur de la peau (d = -2.6) [R]
PLANCHER = -15.6                                  # hauteur du plancher de cabine (y) : tranche du plancher nu a y -16,0 sur la photo d'usine, moquette par-dessus ; plafond 34,3 - 48,1 = -13,8 donnait 1,222 m au-dessus de la structure [M]
A_JOINT = -73.15                                  # joint capot / fuselage : la peau du fuselage commence la
A_QUEUE = -363.6                                  # fin de la peau metallique : le cone de queue (module empennage) commence la


# ------------------------------------------------------------------ passage des rapports de recherche au repere H (mes propres releves priment)
def de_portes(b, g, Z):
    """rapport portes, trappes : (bras P, metres a gauche, Z sous la ligne de toit) -> x, y, a [verifie sur photo]."""
    a = -159.75 - (b - 4.977) * 39.567; return np.array([g / IN, 20.83 + .0289 * (a + 159.75) + (Z + .355) * 39.37, a])


def de_antennes(b, p):
    """rapport antennes : (bras, profondeur sous la ligne de toit, metres) -> y, a."""
    a = 43.25 - b / IN; return np.array([37.75 + .0232 * (a + 85) - p / IN, a])


def de_empennage(b, z):
    """rapport empennage : (bras, hauteur sur le sol du plan, metres) -> y, a (eqm .8 et 1,7 po : s'en servir pour des ecarts relatifs)."""
    return np.array([39.8203 * z - .9306 * b - 58.68, -39.8203 * b - .9306 * z + 47.80])


def de_videos(b, z):
    """rapport videos : (bras, metres au-dessus de l'axe d'helice) -> y, a."""
    return np.array([(z - .01833 * (b - .54)) / IN, 43.25 - b / IN])


# ------------------------------------------------------------------ ouvertures et panneaux de la peau
_HUBLOT = [(5.35, 6.25), (-5.35, 6.25), (-5.35, -6.35), (5.35, -6.35)]; _RH = [2.6, 2.6, 3.2, 3.2]      # forme commune des hublots (da, dy) ; les cotes horizontaux descendent de 1,2 deg vers l'arriere [M]
_HG = {"F1": (-159.75, 20.85), "F2": (-184.05, 20.10), "F3": (-214.45, 19.25)}                          # centres (a, y) a gauche ; F3 est dans la porte de cabine [M]
_HD = {"R1": (-158.95, 20.75), "R2": (-182.95, 20.05), "R3": (-207.80, 19.70), "R4": (-232.10, 19.05)}  # a droite ; R2 est dans l'issue de secours [M]
#   nom : (cote, theta0 de la carte, sommets (a, y), rayons)
_PAN = {
    "soute": (1, 95, [(-75.85, 8.03), (-91.40, 7.70), (-90.95, -14.06), (-75.50, -13.63)], [2.4, 2.2, 2.7, 2.7]),                       # porte du coffre avant [M]
    "panneau_droit": (-1, -95, [(-76.05, 7.04), (-92.39, 6.80), (-91.62, -12.89), (-75.35, -12.09)], [3.5, 3.3, 3.9, 3.4]),              # panneau fixe, 32 vis [M]
    "issue": (-1, -75, [(-173.26, 31.77), (-192.20, 31.37), (-191.63, 6.98), (-172.83, 7.44)], [3.0, 2.5, 3.6, 4.1]),                    # issue de secours [M]
    "pilote": (1, 85, [(-114.07, 15.36), (-133.47, 28.75), (-146.42, 28.37), (-146.41, 12.09), (-140.77, -3.86), (-126.97, -11.10), (-116.46, -10.85)], [3.5, 7.2, 4.0, 3.9, 7.7, 4.1, 3.2]),   # [M]
    "vitre_pilote": (1, 70, [(-116.79, 13.01), (-135.27, 26.26), (-143.42, 25.87), (-142.62, 14.38), (-119.30, 10.23)], [1.6, 4.8, 1.7, 1.5, 1.7]),    # glace laterale gauche, dans la porte pilote [M]
    "vitre_droite": (-1, -70, [(-114.57, 14.77), (-132.18, 27.80), (-144.44, 27.28), (-144.37, 14.41), (-116.92, 9.67)], [1.8, 4.8, 2.1, 2.2, 2.2]),  # glace laterale droite, cadre visse [M]
}
# porte de cabine : le haut suit la charniere, presque au toit. Points (genre, valeur, a) : "x" = abscisse sur le toit, "y" = hauteur sur le flanc gauche [M] joints releves ; bas [R]
_CABINE = [("x", 12.45, -197.2, 2.0), ("x", 12.02, -240.85, 3.3), ("y", 20., -239.85, 0), ("y", 10., -239.15, 0), ("y", .8, -239.0, 0), ("y", -8., -239.1, 0), ("y", -19.80, -239.3, 3.3), ("y", -18.42, -195.75, 3.1), ("y", -7., -195.9, 0), ("y", 10., -196.2, 0), ("y", 22., -196.75, 0)]
# pare-brise gauche : contour de la glace (x, y, a), plane ; le droit est son miroir [M]
PARE_BRISE = [(1.55, 19.74, -96.65), (4.0, 19.59, -96.7), (6.0, 19.33, -96.8), (8.0, 18.97, -97.0), (10.0, 18.57, -97.3), (12.0, 18.19, -97.7), (14.0, 17.79, -98.2), (16.0, 17.33, -98.7), (18.0, 16.88, -99.4), (20.0, 16.39, -100.3), (21.0, 16.16, -101.0), (22.0, 15.83, -101.8), (23.0, 15.55, -103.0), (23.9, 15.32, -104.6), (24.5, 15.2, -106.1), (24.85, 15.15, -107.4), (24.95, 15.35, -108.8), (24.8, 15.8, -110.2),
              (24.2, 17.2, -112.75), (23.5, 18.8, -115.1), (22.8, 20.4, -117.45), (22.2, 21.9, -119.65), (21.7, 23.0, -121.3), (21.1, 24.2, -123.05), (20.5, 25.6, -125.1), (19.8, 26.9, -127.05), (19.4, 27.8, -128.2), (18.75, 28.7, -128.85), (18.2, 29.2, -128.85), (17.4, 29.7, -128.4), (16.5, 30.1, -127.6), (15.2, 30.6, -126.6),
              (13.6, 31.0, -125.3), (11.8, 31.4, -124.2), (9.8, 31.7, -123.2), (7.6, 31.9, -122.4), (5.5, 32.1, -122.0), (3.6, 32.2, -121.9), (1.40, 32.25, -121.85)]
# joints longitudinaux inferieurs (a, y) entre flancs et ventre : troncon avant et arriere [M] ; troncon central, cache par le carenage d'aile et sous la porte, [E]
JOINT_BAS = {"AV": [(-73.15, -14.93), (-76.9, -15.0), (-112.9, -15.96), (-124.0, -15.9), (-146.0, -15.2), (-170.5, -14.8)],
             "MI": [(-170.5, -14.8), (-180.0, -17.6), (-190.0, -20.8), (-200.0, -22.2), (-225.0, -22.0), (-241.0, -21.3), (-258.0, -16.8), (-274.1, -12.2)],
             "AR": [(-274.1, -2.2), (-275.6, -1.96), (-284.4, -.85), (-306.0, 3.18), (-314.8, 4.89), (-323.6, 6.69), (-332.5, 8.18), (-341.4, 9.88), (-350.2, 11.65), (-360.4, 13.49), (-363.6, 14.1)]}
STATIONS = dict(AV=(-73.15, -170.5), MI=(-170.5, -274.1), AR=(-274.1, -363.6))       # troncons de la peau : ce sont des joints transversaux reels [R]
JOINTS_TRANSVERSAUX = ((-146.1, -147.35), (-170.5, -170.5))                            # joints transversaux visibles, (a gauche, a droite) (bras 4,81 5,43) [R] ; a droite le premier passe juste derriere le panneau visse de la glace, comme sur N961PG, et suit la place retenue pour ce panneau [M]. Rien a -94,9 ni -106,4 (N330KT, F-HAHF, N961PG, tole nue d'usine) ; -274,1 et -344,9 sont mastiques et peints : invisibles sur F-HAHF, N330KT, N960DH et N961PG [M]
JOINT_HAUT_X = 13.2                                                                  # joint longitudinal sur chaque epaule du toit, de a = -146 a -262 [R]
# ouverture du puits du train avant dans le ventre : (|x|, a) du joint du capot vers l'arriere ; memes valeurs que le train (cotes_train.paroi_puits, A_PUITS_AR)
PUITS_X = lambda a: 5.95 + .40 * (-45.05 - max(a, -87.30)) / 42.25 + .06
A_PUITS_AR, R_PUITS = -93.00, .8
NOMS = list(_PAN) + ["cabine", "pare_brise_g", "pare_brise_d"] + list(_HG) + list(_HD)
_MEMO = {}


def _incline(c, P):
    """decalages (da, dy) autour du centre c (a, y), cotes horizontaux inclines de 1,2 deg."""
    k = math.tan(math.radians(1.2)); return np.array([(c[0] + p, c[1] + q + k * p) for p, q in P])


def cote(nom):
    """+1 a gauche, -1 a droite."""
    return _PAN[nom][0] if nom in _PAN else (-1 if nom in _HD or nom == "pare_brise_d" else 1)


def contour(nom, d=0.0):
    """(carte, C) : contour ferme et direct (u, a), en pouces, decale de d vers l'exterieur."""
    if nom not in _MEMO:
        if nom in _PAN:
            c, t0, V, R = _PAN[nom]; k = T.Carte(t0); C = k.flanc(T.arrondi(V, R, .3), c)
        elif nom in _HG or nom in _HD:
            c = cote(nom); k = T.Carte(68 * c); C = k.flanc(T.arrondi(_incline((_HG if c > 0 else _HD)[nom], _HUBLOT), _RH, .3), c)
        elif nom == "cabine":
            k = T.Carte(75); V = np.array([(float(k.u(S.theta_x(v, a), a)) if g == "x" else float(k.u(S.theta_y(v, a, 1), a)), a) for g, v, a, _ in _CABINE]); C = T.arrondi(V, [r for *_, r in _CABINE], .3)
        else:
            c = cote(nom); k = T.Carte(35 * c); P = np.array(PARE_BRISE) * (c, 1, 1); C = T.direct(T.adoucit(k.de_points(P), .55, .7))
        _MEMO[nom] = (k, T.propre(T.direct(C)))
    k, C = _MEMO[nom]; return k, (T.decale(C, d) if d else C.copy())


def dans(carte, nom, d=0.0):
    """contour d'une ouverture dans la carte d'une autre piece : F.dans(k, "F3", F.JEU) = trou du hublot F3 dans la tole de la porte de cabine."""
    q, C = contour(nom, d); return carte.de_theta(np.stack([T.tour(q.theta(C[:, 0], C[:, 1])), C[:, 1]], 1))


def trou(nom): return contour(nom, JEU)
def panneau(nom): return contour(nom, -JEU)


# ------------------------------------------------------------------ rotations
def matrice(A, B, deg):
    """4x4 : rotation de deg autour de l'axe A -> B (regle de la main droite dans H, repere direct x, y, a)."""
    A = np.asarray(A, float); u = np.asarray(B, float) - A; u /= np.linalg.norm(u); t = math.radians(deg); K = np.array([[0, -u[2], u[1]], [u[2], 0, -u[0]], [-u[1], u[0], 0]]); R = np.eye(3) + math.sin(t) * K + (1 - math.cos(t)) * K @ K
    M = np.eye(4); M[:3, :3] = R; M[:3, 3] = A - R @ A; return M


def applique(M, P): P = np.asarray(P, float); return P @ M[:3, :3].T + M[:3, 3]
def rot(P, A, B, deg): return applique(matrice(A, B, deg), P)


def vise(A0, B0, A1, B1):
    """4x4 qui amene le segment A0-B0 sur la droite A1-B1, A0 en A1, sans vrille superflue (verins, biellettes)."""
    A0, B0, A1, B1 = (np.asarray(q, float) for q in (A0, B0, A1, B1)); u = (B0 - A0) / np.linalg.norm(B0 - A0); v = (B1 - A1) / np.linalg.norm(B1 - A1); w = np.cross(u, v); c = float(u @ v); K = np.array([[0, -w[2], w[1]], [w[2], 0, -w[0]], [-w[1], w[0], 0]]); R = np.eye(3) + K + K @ K / (1 + c)
    M = np.eye(4); M[:3, :3] = R; M[:3, 3] = A1 - R @ A0; return M


def etire(A0, B0, A1, B1):
    """4x4 (affine) qui amene A0-B0 sur A1-B1 en l'allongeant dans sa seule longueur : cables et tiges souples. Exporte plus tard en peau a deux os."""
    A0, B0, A1, B1 = (np.asarray(q, float) for q in (A0, B0, A1, B1)); L0, L1 = np.linalg.norm(B0 - A0), np.linalg.norm(B1 - A1); u = (B0 - A0) / L0; M = vise(A0, B0, A1, B1); E = np.eye(4); E[:3, :3] += (L1 / L0 - 1) * np.outer(u, u); E[:3, 3] = A0 - E[:3, :3] @ A0; return M @ E


# ------------------------------------------------------------------ interieur : limites communes a plusieurs modules (voir CONTRAT, section 7)
BORD_GARNI = .8                                   # la garniture de cabine s'arrete a .8 in autour de chaque ouverture ; l'encadrement de l'ouverture la recouvre d'une collerette
COLLERETTE = (-2.61, -2.75, 1.15)                 # collerette d'encadrement : face contre garniture, face vue (d), debord au-dela du contour (in)
A_PAREFEU = -75.8                                 # face arriere de la cloison pare-feu, avant du coffre
A_CLOISON_AV = -94.4                              # cloison etanche avant, arriere du coffre (cadre C2, bras 3,51 a 3,55) [R]
A_CLOISON_AR = -273.4                             # cloison etanche arriere (cadre C17, bras 8,05) [R]
A_FILET = -246.3                                  # cadre C14 (bras 7,354) : filet et marche du plancher arriere [O]
Y_TABLETTE, X_TABLETTE, X_BAS = 11.6, 19.7, 18.9  # tablette laterale : dessus, bord interieur (|x|) ; garniture basse au-dessous (|x|) [R]
Y_PLAFOND = 34.3                                  # plafond au milieu, au droit de la porte (1,222 m au-dessus du plancher) [R]
X_PLANCHER = lambda a: np.interp(a, [-240.0, -233.0, -215.0, -206.0], [14.30, 15.20, 17.15, 18.60])                                 # le plancher de cabine s'arrete la devant la porte de cabine (a de -196 a -241) ; le seuil est au module porte_cabine
_XE = [(-17.6, 22.0), (-14., 22.2), (-8., 22.4), (0., 22.8), (5., 23.3), (8.2, 23.3)]


def x_escalier(y, a=-203.2):
    """limite exterieure (x) de l'escalier releve ; la porte de cabine reste au-dela de + .15. Valable pour a de -200.4 a -219.6 (axe de biais de 8 deg)."""
    return np.interp(y, [q[0] for q in _XE], [q[1] for q in _XE]) - .1405 * (-203.2 - np.asarray(a, float))


# ------------------------------------------------------------------ charnieres : A, B et angle a l'ouverture complete (signe de rot)
AXES = {
    "PORTE_CABINE": ((12.71, 33.19, -196.0), (12.67, 31.18, -240.0), -102.5),      # charniere a piano au toit ; angle ajuste sur F-HAHF, 107 +-3 dans le rapport portes [M]
    "PORTE_PILOTE": ((25.30, -4.10, -114.40), (25.60, 7.80, -113.20), -119.0),     # deux cols de cygne ; axe penche vers l'avant en haut, le bord arriere descend en s'ouvrant [M]
    "PORTE_SOUTE": ((24.679, 8.045, -79.0), (25.370, 7.833, -90.6), -112.0),           # charniere a piano en haut : l'axe est celui de la broche (mouv_fus_coffre.NOEUD) [M] ; ouverture 108 a 124 deg selon les photos [R]
    "ESCALIER": ((21.10, -16.30, -203.2), (18.95, -16.30, -218.5), 135.0),         # de releve dans la porte (0) a deploye ; axe de biais de 8 deg [R]
    "RAMPE": ((23.10, 9.40, -197.3), (23.10, 9.40, -196.3), 70.0),                 # main courante, de repliee le long du montant avant (0) a sortie, 35 deg sous l'horizontale [M] [R]
}
# verins et bielles des portes : (point fixe, point mobile porte FERMEE)
VERINS = {
    "VERIN_CAB_AV": (de_portes(5.923, .480, -.165), de_portes(5.917, .563, -.490)),       # corps noir cote cadre [R]
    "VERIN_CAB_AR": (de_portes(6.969, .558, -.576), de_portes(6.956, .422, -.204)),       # corps noir cote PORTE [R]
    "CABLE_CAB_AV": (de_portes(5.925, .587, -.600), de_portes(5.930, .550, -.560)),       # cables d'acier nus : du renvoi fixe au goujon de porte [R]
    "CABLE_CAB_AR": (de_portes(6.965, .600, -.640), de_portes(6.950, .510, -.680)),
}
GOUVERNES = dict(direction=(-26.0, 35.0), profondeur=(-10.0, 30.0), tab_prof=(-15.0, 20.0), tab_dir=(-9.5, 13.5))      # debattements officiels, degres [O] : direction 26 a gauche et 35 a droite ; profondeur 30 a cabrer, 10 a piquer


# ------------------------------------------------------------------ chronologie des ouvrants : chaque etape va de 0 a 1 entre t0 et t1 (t = 0 ferme, t = 1 ouvert)
ETAPES = {
    "cabine": dict(poignee=(0., .10), porte=(.10, .56), escalier=(.56, .92), marches=(.70, .96), rampe=(.56, .80)),      # une seule animation : poignee, porte, escalier et main courante
    "pilote": dict(poignee=(0., .14), porte=(.14, .66), marchepied=(.66, .86), echelle=(.84, 1.)),
    "soute": dict(loquets=(0., .18), porte=(.18, 1.)),
    "gpu": dict(loquet=(0., .15), porte=(.15, 1.)),
    "issue": dict(poignee=(0., .22), bascule=(.22, .42), sortie=(.42, 1.)),
    "oxygene": dict(porte=(0., 1.)),
}


def doux(t):
    """depart et arrivee en douceur."""
    t = min(max(t, 0.0), 1.0); return t * t * (3 - 2 * t)


def chrono(nom, t):
    return {k: doux((t - a) / (b - a)) for k, (a, b) in ETAPES[nom].items()}


def etat(cabine=0.0, pilote=0.0, soute=0.0):
    """matrices des groupes communs ; les modules y ajoutent les leurs (poignees, marches, bielles, trappes, gouvernes)."""
    c, p, s = chrono("cabine", cabine), chrono("pilote", pilote), chrono("soute", soute); M = {"FUSELAGE": np.eye(4)}
    for g, k in (("PORTE_CABINE", c["porte"]), ("PORTE_PILOTE", p["porte"]), ("PORTE_SOUTE", s["porte"])): A, B, w = AXES[g]; M[g] = matrice(A, B, w * k)
    for g, k in (("ESCALIER", c["escalier"]), ("RAMPE", c["rampe"])): A, B, w = AXES[g]; M[g] = matrice(A, B, w * k)
    return M


def ferme(groupe, **e):
    """4x4 qui ramene dans l'etat FERME (celui du fichier) une piece du groupe modelisee dans l'etat e, par exemple ferme("ESCALIER", cabine=1) pour l'escalier deploye."""
    return np.linalg.inv(etat(**e)[groupe])


# ------------------------------------------------------------------ carenage de raccord d'aile (karman) : bord superieur sur le flanc, (a, y) [M] a l'avant, [R] ensuite, corrige sur mes points
KARMAN_HAUT = [(-124.05, -20.9), (-123.66, -19.9), (-124.5, -16.7), (-126.1, -14.6), (-128.3, -12.9), (-133.9, -10.6), (-140.5, -9.6), (-149.2, -9.3), (-160.0, -9.45), (-172.0, -9.75), (-184.0, -10.25), (-195.9, -10.95), (-207.0, -12.05), (-218.0, -13.70), (-226.0, -15.50), (-232.0, -17.40), (-234.6, -18.90)]
X_NERVURE = 29.6                                  # plan de la nervure de fermeture de l'emplanture (|x|) : l'aile n'est pas montee [E]
PROFIL_EMPLANTURE = dict(bras_ba=4.325, bras_bf=6.090, corde=69.5, calage=2.0)      # corde 1,765 m a y = 0,650 m, calage 2 deg [O]
LONGERONS = dict(avant=4.772, arriere=5.372)      # bras des attaches de longeron [R]

if __name__ == "__main__":
    for n in NOMS:
        k, C = contour(n); P = k.point(C); print("%-14s u %6.2f..%6.2f  a %8.2f..%8.2f  y %6.2f..%6.2f  x %6.2f..%6.2f  aire %7.1f po2  tour %6.1f po" % (n, C[:, 0].min(), C[:, 0].max(), C[:, 1].min(), C[:, 1].max(), P[:, 1].min(), P[:, 1].max(), P[:, 0].min(), P[:, 0].max(), abs(T.aire(C)), float(np.max(T.longueur(C)))))
    M = etat(1, 1, 1)
    for g, P in (("PORTE_CABINE", [(24.0, -16.5, -217)]), ("PORTE_PILOTE", [(26.0, 9.0, -114.6), (24.0, 14.0, -146.4), (25.4, -11.0, -127.0)]), ("PORTE_SOUTE", [(25.6, -13.8, -83.5)])): print(g, "ouvert :", np.round(applique(M[g], P), 1).tolist())
    print("escalier releve :", np.round(applique(ferme("ESCALIER", cabine=1), [(37.0, -30.5, -205), (35.4, -30.8, -219.2)]), 1).tolist(), " rampe repliee :", np.round(applique(ferme("RAMPE", cabine=1), [(41.1, -2.6, -196.8)]), 1).tolist())
    for n, (A, B) in VERINS.items(): B1 = applique(M["PORTE_CABINE"], B); print("%-13s ferme %.2f ouvert %.2f po" % (n, np.linalg.norm(B - A), np.linalg.norm(B1 - A)), np.round(A, 1), np.round(B, 1), np.round(B1, 1))
