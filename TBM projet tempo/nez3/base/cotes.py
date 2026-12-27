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


# vrillage par rapport a la station 30 in : [V] 8,0 deg / 10 in vers le bout, [E] vers le pied
vrillage = _pchip([5.0, 7.5, 9.0, 12.0, 15.0, 20.0, 25.0, 30.0, 35.0, 40.0, 45.5],
                  [19.6, 19.5, 19.0, 17.2, 14.4, 9.3, 4.5, 0.0, -4.1, -8.2, VRILLAGE_POINTE])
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


def section(r, n):
    """Section de pale au rayon r, calage 0 a 30 in.
    Renvoie deux tableaux (n+1, 2) : extrados et intrados, du bord d'attaque au bord de fuite."""
    xa, xf = bords(r)
    d = math.radians(float(vrillage(r)))
    w = float(melange(r))
    k = 1 + w * (1 / math.cos(d) - 1)                 # le dessin est une projection ; le pied rond n'en depend pas
    xa, xf = xa * k, xf * k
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
TEINTE_CONE_NOIR = (2170, 10, 230, 176)              # pastilles pour la version haute vitesse
TEINTE_CONE_POLI = (2740, 10, 230, 176)

# pied metallique (rayon le long de la pale, rayon autour de son axe) [P]
PIED = [(3.635, 0.0), (3.635, 2.10), (3.70, 2.23), (4.29, 2.29), (4.31, 2.415), (4.46, 2.415),
        (4.52, 2.18), (4.62, 1.96), (4.78, 1.80), (4.95, 1.735), (5.20, 1.71), (7.36, 1.71),
        (7.42, 1.65), (7.42, 1.50)]
BOSSE_Z = (6.46, 7.29)           # [P] bossage de contrepoids, cote extrados
BOSSE_X = (-1.60, 0.95)
BOSSE_Y = 1.95
BOSSE_VIS_X = (-0.84, 0.16)
BOSSE_VIS_Z = 6.90

# contrepoids [E]
CP_X = (-1.45, 0.80)
CP_Z = (6.25, 7.50)
CP_Y = (1.95, 4.30)

# equerre de tourillon 950 et galet 970 [P] pour la forme, [E] pour la taille
Z_TALON = 3.635
Z_TOURILLON = (1.80, 2.50)       # galet : centre des gorges de la fourche a -31,7 deg de la pale
R_GALET = 0.50
R_AXE_GALET = 0.30

# billes 1080 [P] : 33 billes de 3/8 in
N_BILLES, D_BILLE = 33, 0.375
R_BILLES, Z_BILLES = 2.06, 4.72

# ------------------------------------------------------------------ marquages de pale [V]
# fraction de corde depuis le bord d'attaque ; stations du dessin
BANDE_ARGENT = [(40.6, 0.10), (41.8, 0.51), (42.8, 1.0)]      # argent / noir
BANDE_NOIRE = [(39.75, 0.09), (40.7, 0.48), (41.46, 1.0)]     # noir / blanc
BANDE_BLANCHE = [(38.8, 0.09), (39.37, 0.45), (39.8, 1.0)]    # blanc / noir
BOUCLIER_FIN = 21.3
BOUCLIER_EXTRADOS = [(21.3, .098), (21.8, .100), (23.5, .091), (26.0, .080), (29.4, .080), (32.9, .070),
                     (35.1, .075), (37.2, .084), (41.5, .092), (43.6, .11), (44.0, .13)]
DEGIVREUR = [(5.0, .50), (12.0, .47), (16.4, .436), (18.15, .385), (20.3, .345), (21.7, .325)]
DEGIVREUR_FIN = 21.95
AUTOCOLLANT = dict(station=25.7, fraction=0.545, demi_long=2.10, demi_large=1.25)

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

# ------------------------------------------------------------------ cone [V]
R_CONE = 10.05
L_CONE = 25.80
A_CONE_AR = -3.85                # bord arriere du cone
A_CONE_AV = A_CONE_AR + L_CONE
E_CONE = 0.071
_s = [0, .002, .005, .01, .02, .04, .07, .1, .15, .2, .25, .3, .4, .5, .6, .7, .8, .9, 1]
_r = [0, .0283, .0449, .0638, .0905, .1314, .1827, .2306, .3053, .3766, .4428, .5041, .6157, .7159, .7981, .8639,
      .9146, .9594, 1.0]
_fc = _pchip(np.sqrt(_s), _r)
VIS_CONE = [-20.17, -6.10, 6.10, 20.17]      # deg autour du plat
A_VIS_CONE = A_CONE_AR + 0.68
R_DECOUPE = 2.20                 # demi-cercle centre sur l'axe de pale
L_DECOUPE = 2.14                 # demi-largeur des flancs


def rayon_cone(a):
    """Rayon exterieur du cone a l'abscisse a."""
    s = np.clip((A_CONE_AV - np.asarray(a, float)) / L_CONE, 0, 1)
    return R_CONE * _fc(np.sqrt(s))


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
