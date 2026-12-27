# -*- coding: utf-8 -*-
"""
Cotes communes de l'helice du TBM 960 : Hartzell 5D31-NK366B1 / 86DB01B.

Unites : pouces et degres (1 in = 25,4 mm).
Repere helice : a = axe de rotation, positif vers le nez, 0 = plan des axes de pale ;
                R = rayon depuis l'axe de rotation ; theta antihoraire vu de face,
                90 deg = vers le haut (pale 1).
Repere pale   : z = envergure (= R le long de l'axe de pale), x = vers le bord d'attaque,
                y = vers l'extrados (face avant). Le calage vaut 0 dans ce repere a 30 in.

Origine de chaque cote :  [O] document officiel   [P] mesuree sur une planche Hartzell
                          [V] mesuree sur la video TBM 960   [E] estimee
"""
import json, math, os
import numpy as np

ICI = os.path.dirname(os.path.abspath(__file__))
IN = 0.0254                      # metres par pouce

# ------------------------------------------------------------------ helice
N_PALES = 5
R_HELICE = 45.5                  # [O] diametre balaye 91 in = 2,311 m (EASA IM.P.136, PIM TBM 960)
THETA_PALES = [90.0 + 72.0 * k for k in range(N_PALES)]
THETA_PLATS = [126.0 + 72.0 * k for k in range(N_PALES)]      # milieu entre deux pales
R_CALAGE = 30.0                  # [O] station de reference du calage
BETA_DRAPEAU = 86.1              # [O] PIM TBM 960
BETA_PETIT_PAS = 19.5            # [O]
BETA_REVERSE = -9.3              # [O]
TR_MIN_MAX = 1925                # [O]

# ------------------------------------------------------------------ cinematique du pas
R_TOURILLON = 1.48               # [E] bras du tourillon de pale
BETA_MILIEU = 0.5 * (BETA_DRAPEAU + BETA_REVERSE)    # 38,4 deg : fourche au milieu de sa course
PHI_TOURILLON = 180.0 - BETA_MILIEU                  # position du tourillon dans le repere pale
MARGE_BETA = 1.0                 # [E] la plaque 510 touche les manchons 1 deg avant le petit pas


def borne(b):
    return min(BETA_DRAPEAU, max(BETA_REVERSE, b))


def course_fourche(beta):
    """Deplacement axial de la fourche, du piston et de la tige (0 au calage milieu)."""
    return R_TOURILLON * math.sin(math.radians(BETA_MILIEU - borne(beta)))


X_CONTACT = R_TOURILLON * math.sin(math.radians(BETA_MILIEU - (BETA_PETIT_PAS + MARGE_BETA)))


def course_beta(beta):
    """Deplacement axial de l'anneau beta : seulement sous le petit pas."""
    return max(0.0, course_fourche(beta) - X_CONTACT)


# ------------------------------------------------------------------ pale
D_STATION = 2.5                  # [P] station 0 a 2,5 in de l'axe
_p = json.load(open(os.path.join(ICI, "pale_86DB01B.json"), encoding="utf-8"))
PALE_BA = np.array(_p["bord_attaque"])
PALE_BF = np.array(_p["bord_fuite"])
VRILLAGE_POINTE = -12.6
# le dessin est mis a l'echelle pour que le point le plus eloigne de l'axe (coin de fuite de la pointe) balaie 91 in
_loin = np.maximum(np.abs(PALE_BA), np.abs(PALE_BF)) / math.cos(math.radians(VRILLAGE_POINTE))
_K = float(np.min((np.sqrt(R_HELICE ** 2 - _loin ** 2) - D_STATION) / np.array(_p["station"])))
PALE_R = D_STATION + _K * np.array(_p["station"])
R_POINTE = float(PALE_R[-1])     # bout de la pale, mesure le long de son axe
BOUCLIER_R = D_STATION + _K * np.array(_p["bouclier_station"])
BOUCLIER_X = np.array(_p["bouclier_bord"])           # intrados, planche Hartzell


def r_station(st):
    return D_STATION + _K * st


def _pchip(x, y):
    """Interpolation cubique monotone (Fritsch-Carlson), sans dependance."""
    x = np.asarray(x, float); y = np.asarray(y, float)
    h = np.diff(x); d = np.diff(y) / h
    m = np.zeros(len(x)); m[0] = d[0]; m[-1] = d[-1]
    for i in range(1, len(x) - 1):
        if d[i - 1] * d[i] > 0:
            w1 = 2 * h[i] + h[i - 1]; w2 = h[i] + 2 * h[i - 1]
            m[i] = (w1 + w2) / (w1 / d[i - 1] + w2 / d[i])

    def f(q):
        q = np.clip(np.asarray(q, float), x[0], x[-1])
        i = np.clip(np.searchsorted(x, q, side="right") - 1, 0, len(x) - 2)
        t = (q - x[i]) / h[i]
        return ((2 * t**3 - 3 * t**2 + 1) * y[i] + (t**3 - 2 * t**2 + t) * h[i] * m[i]
                + (-2 * t**3 + 3 * t**2) * y[i + 1] + (t**3 - t**2) * h[i] * m[i + 1])
    return f


# vrillage par rapport a la station 30 in : [V] 8,0 deg / 10 in vers le bout ; [V] mesure de nouveau sur les deux vues de la video,
# a 0,7 deg pres de R 14 a R 20 et 1,2 deg pres a R 12 ; [E] sous R 11, cache par le cone
vrillage = _pchip([5.0, 7.5, 9.0, 10.0, 10.5, 11.0, 11.5, 12.0, 12.5, 13.0, 13.5, 14.0, 14.5, 15.0, 16.0, 17.0, 20.0, 25.0, 30.0, 35.0, 40.0, 45.5],
                  [27.0, 27.0, 26.9, 26.1, 25.3, 24.3, 23.1, 21.75, 20.25, 18.75, 17.35, 16.1, 15.1, 14.42, 13.40, 12.38, 9.3, 4.5, 0.0, -4.1, -8.2, VRILLAGE_POINTE])
# epaisseur relative [E], rond au pied
epaisseur = _pchip([7.0, 7.6, 8.5, 9.5, 10.5, 11.5, 12.5, 14.5, 16.5, 19.5, 22.5, 26.5, 30.5, 34.5, 38.5, 42.5, 45.5],
                   [1.0, 1.0, .885, .675, .492, .356, .270, .192, .152, .116, .094, .0745, .062, .054, .048, .044, .041])
# passage du rond au profil [E] : 0 = ellipse, 1 = NACA serie 16
melange = _pchip([7.4, 8.0, 10.0, 12.0, 14.0, 16.0, 45.5], [0.0, 0.02, 0.30, 0.68, 0.93, 1.0, 1.0])
# coefficient de portance de cambrure [E]
cambrure = _pchip([7.4, 9.0, 12.0, 16.0, 22.0, 30.0, 38.0, 45.5], [0.0, 0.03, 0.22, 0.42, 0.52, 0.50, 0.42, 0.30])
R_DEBUT_COMPOSITE = 7.42


def bords(r):
    """Abscisses projetees du bord d'attaque et du bord de fuite (planche Hartzell)."""
    return np.interp(r, PALE_R, PALE_BA), np.interp(r, PALE_R, PALE_BF)


def forme16(x):
    """Demi-epaisseur NACA serie 16 pour une epaisseur relative de 1."""
    x = np.asarray(x, float); u = 1 - x
    av = 0.989665 * np.sqrt(np.maximum(x, 0)) - 0.239250 * x - 0.041000 * x**2 - 0.559400 * x**3
    ar = 0.010000 + 2.325000 * u - 3.420000 * u**2 + 1.460000 * u**3
    return np.where(x <= 0.5, av, ar)


def ligne_moyenne(x):
    """Ligne moyenne a = 1 pour cl = 1."""
    x = np.clip(np.asarray(x, float), 1e-9, 1 - 1e-9)
    return -(1 / (4 * math.pi)) * ((1 - x) * np.log(1 - x) + x * np.log(x))


_CORDES = {}


def section(r, n, cordes=None):
    """Section de pale au rayon r, calage 0 a 30 in.
    Renvoie deux tableaux (n+1, 2) : extrados et intrados, du bord d'attaque au bord de fuite."""
    xa, xf = bords(r)
    d = math.radians(float(vrillage(r)))
    w = float(melange(r))
    if cordes is None:                                # corde vraie : le contour vu de profil reste celui de la planche, malgre le vrillage
        cle = round(float(r), 6)
        if cle not in _CORDES:
            k = 1 + w * (1 / math.cos(d) - 1); q = (xa * k, xf * k)
            for _ in range(5):
                P = np.vstack(section(r, 64, q)); q = (q[0] + xa - P[:, 0].max(), q[1] + xf - P[:, 0].min())
            _CORDES[cle] = q
        cordes = _CORDES[cle]
    xa, xf = cordes
    c = xa - xf
    phi = np.linspace(0, math.pi, n + 1)
    x = (1 - np.cos(phi)) / 2
    t = float(epaisseur(r)); cl = float(cambrure(r))
    demi = t * ((1 - w) * 0.5 * np.sin(phi) + w * forme16(x)) * c + 0.022 * x * w
    moy = cl * ligne_moyenne(x) * c
    x0 = np.clip(xa / c, 0, 1)                        # position de l'axe de pale sur la corde
    moy = moy - cl * float(ligne_moyenne(x0)) * c * 0.85
    X = xa - x * c
    out = []
    for y in (moy + demi, moy - demi):
        out.append(np.stack([X * math.cos(d) - y * math.sin(d), X * math.sin(d) + y * math.cos(d)], 1))
    return out


def developpe(r, n=96):
    """Abscisse curviligne depuis le bord d'attaque : (fraction de corde, s extrados, s intrados)."""
    ex, inn = section(r, n)
    phi = np.linspace(0, math.pi, n + 1); x = (1 - np.cos(phi)) / 2
    f = lambda q: np.concatenate([[0], np.cumsum(np.hypot(*np.diff(q, axis=0).T))])
    return x, f(ex), f(inn)


# place de la pale dans l'atlas : 100 pixels par pouce, bord d'attaque a U0, pied a V0 (depuis le bas)
TAILLE_ATLAS, PX_PALE, U0_PALE, V0_PALE = 4096, 100.0, 1072.0, 140.0
ETIQUETTE_PX = (2420, 8, 300, 180)                   # x, y depuis le bas, largeur, hauteur
TEINTE_CONE = (2170, 10, 230, 176)                   # pastille du cone pour la version haute vitesse : polie, ou noire dans la variante
CONE_POLI, CONE_NOIR = ((.86, .865, .875), .08, 1), ((.0135, .0135, .0145), .31, 0)      # couleur lineaire, rugosite, metal

# pied metallique (rayon le long de la pale, rayon autour de son axe) [P]
PIED = [(3.635, 0.0), (3.635, 2.10), (3.70, 2.23), (4.29, 2.29), (4.31, 2.415), (4.46, 2.415),
        (4.52, 2.18), (4.62, 1.96), (4.78, 1.80), (4.95, 1.735), (5.20, 1.71), (7.36, 1.71),
        (7.42, 1.65), (7.42, 1.50)]
BOSSE_Z = (6.46, 7.29)           # [P] bossage de contrepoids, cote extrados
BOSSE_X = (-1.60, 0.95)
BOSSE_Y = 1.95
BOSSE_VIS_X = (-0.84, 0.16)
BOSSE_VIS_Z = 6.90

# contrepoids : forme [P] figures 6-1 et 6-4 du manuel Hartzell 486 (helices de la meme famille), taille [E]
CP_X = (-1.45, 0.80)
CP_PROFIL = [(1.95, 7.90), (1.95, 6.34), (2.75, 6.32), (3.65, 5.22), (4.05, 5.28), (4.42, 5.85), (2.50, 7.90)]      # section (y, z) : bloc incline vers l'avant et vers l'axe
CP_PUITS = (0.45, 2.42)          # puits des deux vis : rayon, y du fond
CP_TROU = (-0.325, 6.07, 0.15)   # trou traversant pres du bout : x, z, rayon

# equerre de tourillon 950 et galet 970 [P] pour la forme, [E] pour la taille
Z_TALON = 3.635
Z_TOURILLON = (1.80, 2.50)       # galet : centre des gorges de la fourche a -31,7 deg de la pale
R_GALET = 0.50
R_AXE_GALET = 0.30

# billes 1080 [P] : 33 billes de 3/8 in
N_BILLES, D_BILLE = 33, 0.375
R_BILLES, Z_BILLES = 2.06, 4.72

# ------------------------------------------------------------------ marquages de pale [F]
# mesures sur les photos calees de N330KT, N961PG, N960DH et F-HAHF (a 0,1-0,2 in pres) ; pouces, rayons depuis l'axe de rotation
# deux bandes blanches a bords droits : (rayon au bord d'attaque, rayon au bord de fuite) de chaque bord
BANDE_ARGENT = (41.75, 44.26)    # bord interieur de la bande du bout
BANDE_NOIRE = (40.95, 42.92)     # bord exterieur de la seconde bande
BANDE_BLANCHE = (40.03, 41.27)   # bord interieur de la seconde bande
BOUCLIER_DEBUT = 23.8            # bout du filet de metal du bord d'attaque : R 23,6 a 24,0 sur les photos ; il touche le degivreur sur l'avion de la video
BOUCLIER_LARGE = 0.52            # largeur visible du filet, face avant, constante (0,45 a 0,65 in selon l'avion)
BOUCLIER_DOS = 0.05              # retour sur la face arriere, qui est peinte en noir jusqu'au bord
# degivreur : largeurs developpees depuis le bord d'attaque (face avant, face arriere), a 0,15 in pres
DEGIVREUR = (1.95, 2.50)         # caoutchouc ; sous R 17 face avant : [E], une main le cache sur la video
DEGIVREUR_FILM = (2.95, 3.25)    # film mat qui deborde du caoutchouc
DEGIVREUR_TAPIS = (1.35, 1.60)   # tapis chauffant plus epais
DEGIVREUR_FIN = (23.20, 23.40)   # bout du caoutchouc : rayon au bord d'attaque, rayon au coin exterieur
DEGIVREUR_FIN_FILM, DEGIVREUR_FIN_TAPIS = 23.75, 22.20
DEGIVREUR_PLIS = [21.55, 20.1, 19.55, 19.1, 18.0, 17.05, 16.55, 15.3, 14.4]      # nervures en travers les plus marquees (N330KT) ; les fines [V], places [E]
AUTOCOLLANT = dict(station=25.4, fraction=0.49, demi_long=2.17, demi_large=1.32)      # R 27,05 ; 26,65 a 27,9 selon l'avion
REPERE_JAUNE = dict(r=30.0, fraction=0.53, long=2.0, large=0.18)        # face arriere, station de mesure du calage ; R 29,5 a 30,5 selon l'avion

# ------------------------------------------------------------------ moyeu 295 [P]
R_BOULON_MOYEU = 6.025
A_BOULON_MOYEU = 14.24           # deg de part et d'autre du plat
R_BOSSAGE = 0.42
R_FACE_DOUILLE = 5.99
R_CREUX_PLAT = 5.63
E_PLAT = 1.60                    # demi-epaisseur des plats
A_FACE_AV = 3.06
A_FACE_AR = -3.66
R_FACE_AV = 3.60
R_OUVERTURE_AV = 2.705
TROUS_AV = [25.0 + 36.0 * k for k in range(10)]               # vis 90/95 du cylindre
R_TROUS_AV = 3.085
THETA_BETA = [115.3, -28.7, -100.7]                          # tiges beta 550
THETA_GUIDE = [43.3, -172.7]                                 # tiges anti-rotation 250
R_TIGE = 3.19
FUT = [(5.99, 2.38), (5.92, 2.46), (5.60, 2.46), (5.50, 2.56), (5.22, 2.62), (5.08, 2.86), (4.92, 2.98),
       (4.70, 3.06), (0.0, 3.06)]                             # exterieur d'une douille (z, rayon)
ALESAGE = [(6.30, 1.80), (5.55, 1.80), (5.55, 1.89), (5.37, 1.89), (5.37, 1.80), (5.05, 1.80), (5.05, 2.00),
           (4.98, 2.50), (4.70, 2.52), (4.70, 2.60), (3.66, 2.60), (3.60, 2.34), (2.60, 2.34)]
R_CERCLE_FLASQUE = 2.125         # [O] 8 boulons sur cercle de 4,25 in
R_FLASQUE = 2.78

# ------------------------------------------------------------------ cylindre 40 [P]
CYL = dict(bride=(3.06, 3.31), tube=(3.29, 6.10, 2.475), cone=8.01, fut=3.055, bandeau=11.15,
           r_bandeau=3.20, avant=13.34, alesage=2.88, voile=(7.75, 8.30), r_int_tube=2.24)
A_PLAQUE_BUTEE = 13.22           # face avant de la plaque 60
PISTON = (9.605, 10.855)         # au calage milieu
ECROU_PISTON = 0.60
A_ECROUS_AV = 13.24 + R_TOURILLON * math.sin(math.radians(BETA_DRAPEAU - BETA_MILIEU))
TIGE = (-4.75, 15.30, 0.50)      # tige 270 : arriere, avant, rayon
A_COUPELLE = 3.60                # face avant de la coupelle 120 au calage milieu
RESSORT = dict(avant=7.60, r=1.82, fil=0.27, spires=5.0)

# fourche 500 et plaque 510 [P]
FOURCHE_Z = 0.51                 # demi-largeur de gorge
R_FOURCHE = 2.80
NERVURE = (4.3, 13.4)            # deg par rapport a la pale : vis exterieure, vis interieure
R_VIS_510 = (1.80, 1.10)

# systeme beta
A_MANCHON = X_CONTACT + FOURCHE_Z + 0.25     # arriere du manchon 540 au repos
L_MANCHON = 2.92                 # [P]
ANNEAU_630 = (3.36, 4.12, 0.12)  # [P] rayon interieur, exterieur, epaisseur
ANNEAU_620 = dict(avant=-4.06, long=1.20, r=3.51, r_int=3.02, dents=3.80, e_dent=0.13)   # [P]

# ------------------------------------------------------------------ degivrage electrique des pales [E]
# trois pistes : le manuel de vol dit que les zones interieure et exterieure sont chauffees tour a tour (deux circuits et un retour)
PISTES = [(6.82, 7.04), (7.13, 7.35), (7.44, 7.66)]
R_BARRETTE = 7.30                # barrette a bornes sur la face avant de la cloison, une par pale

# ------------------------------------------------------------------ cone [F] N330KT et quatre autres photos calees : 26,95 +-0,25 x 19,8 +-0,2 in
R_CONE = 9.92
L_CONE = 26.95
A_CONE_AR = -4.35                # bord arriere du cone ; l'origine des distances s du capot (A_S = -3,85) n'en depend pas
A_CONE_AV = A_CONE_AR + L_CONE
E_CONE = 0.071
_s = [0, .002, .005, .01, .02, .04, .07, .1, .15, .2, .25, .3, .4, .5, .6, .7, .8, .9, 1]
_r = [0, .0283, .0449, .0638, .0905, .1314, .1827, .2306, .3053, .3766, .4428, .5041, .6157, .7159, .7981, .8639,
      .9146, .9594, 1.0]
_fc = _pchip(np.sqrt(_s), _r)
VIS_CONE = [-20.17, -6.10, 6.10, 20.17]      # deg autour du plat
A_VIS_CONE = A_CONE_AR + 0.60    # [F] ligne de vis vers -3,75
R_DECOUPE = 2.20                 # demi-cercle centre sur l'axe de pale
L_DECOUPE = 2.14                 # demi-largeur des flancs


def rayon_cone(a):
    """Rayon exterieur du cone a l'abscisse a."""
    s = np.clip((A_CONE_AV - np.asarray(a, float)) / L_CONE, 0, 1)
    return R_CONE * _fc(np.sqrt(s))


# Axe de l'helice et du cone : tourne vers la droite de l'avion et un peu vers le bas, mesure sur cinq avions (lacet 2,0 a 4,2 deg, moyenne 3,0 ; pique 0,3 a 2,1) [F] ;
# les vues officielles ne donnent que 1,1 a 1,35 deg [D]. Le moteur du modele reste droit : seul l'ensemble helice, cone, mecanisme est incline, avec le bord avant du capot.
LACET_AXE, PIQUE_AXE, PIVOT_AXE = 3.0, 1.0, (0.0, 0.0, -4.3)


def calage():
    """Matrice 4 x 4, en pouces dans le repere de l'avion (x a gauche, y en haut, z vers le nez), qui incline l'axe de l'helice."""
    a, b = math.radians(-LACET_AXE), math.radians(PIQUE_AXE); ca, sa, cb, sb = math.cos(a), math.sin(a), math.cos(b), math.sin(b)
    R = np.array([[ca, 0, sa], [0, 1, 0], [-sa, 0, ca]]) @ np.array([[1, 0, 0], [0, cb, -sb], [0, sb, cb]]); p = np.array(PIVOT_AXE); M = np.eye(4); M[:3, :3] = R; M[:3, 3] = p - R @ p; return M


def calage_blender():
    """La meme matrice dans le repere de Blender, en metres."""
    V = np.array([[1, 0, 0, 0], [0, 0, -1, 0], [0, 1, 0, 0], [0, 0, 0, 1.0]]) @ np.diag([.0254, .0254, .0254, 1.0]); return V @ calage() @ np.linalg.inv(V)


if __name__ == "__main__":
    print("fourche : drapeau %.3f  petit pas %.3f  reverse %.3f  course %.3f in (%.1f mm)" % (
        course_fourche(86.1), course_fourche(19.5), course_fourche(-9.3),
        course_fourche(-9.3) - course_fourche(86.1), 25.4 * (course_fourche(-9.3) - course_fourche(86.1))))
    print("anneau beta : petit pas %.3f  reverse %.3f in ; contact a x = %.3f" % (course_beta(19.5), course_beta(-9.3), X_CONTACT))
    print("manchons 540 de %.3f a %.3f" % (A_MANCHON, A_MANCHON + L_MANCHON))
    print("cone : bout a %.2f ; rayon a a=0 %.2f, a=2.2 %.2f, a=4.3 %.2f, a=13.3 %.2f, a=16.4 %.2f" % (
        A_CONE_AV, *[float(rayon_cone(a)) for a in (0, 2.2, 4.3, 13.3, 16.4)]))
    for r in (7.5, 8.5, 10, 12, 14.5, 20, 30, 40, 45, 45.5):
        ex, i = section(r, 16); c = np.hypot(*(ex[0] - ex[-1]))
        print("r %5.1f  corde %5.2f  epaisseur %4.2f in  vrillage %6.1f" % (r, c, np.hypot(*(ex - i).T).max(), vrillage(r)))
