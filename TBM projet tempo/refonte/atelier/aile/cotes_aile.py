# -*- coding: utf-8 -*-
"""Cotes et cinematique communes des ailes du TBM 960 (famille « aile »). numpy seul, dans Blender comme dehors.

Tout est decrit pour l'aile GAUCHE ; la droite est son miroir (x -> -x). Repere H = (x, y, a) en pouces, celui du reste de l'avion : x > 0 = gauche, y vers le haut, a vers le nez
(0 = axe d'helice, plan des pales). Bras officiel : a = 43,25 - bras. Attention, les fiches de recherche donnent souvent les points dans l'ordre (a, x, y) ou (x, a, y) : ici TOUJOURS (x, y, a).

ETAT DE REPOS (celui ou tout est modelise) : volets rentres, ailerons au neutre, compensateur au neutre, train SORTI et verrouille, amortisseur DETENDU (avion en l'air), bouchon ferme.
Provenance : [O] officiel  [M] mesure sur photo ou plan  [C] piece reelle photographiee  [D] dessin officiel  [E] estime. Faits de recherche : TBM projet tempo/ailes/faits/faits_*.txt.

Surface : surface_aile.py (importe ici) : peau(x, a, "h"|"b", d) -> points a la hauteur d hors de la peau (d < 0 : dedans) ; norm ; y_haut, y_bas ; uv, ligne, plat, PEAU (carte a plat)."""
import os, sys, math
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from surface_aile import *            # noqa : PEAU peau norm y_haut y_bas uv ligne plat xa brut BA BF a_ba a_bf corde spline pchip lisse X_RACINE X_DROIT Q_SOMMET
IN = 25.4
P3 = lambda *p: np.array(p, float)
A_ = lambda m: 43.25 - np.asarray(m, float) / .0254      # bras officiel (m) -> a
X_ = lambda m: np.asarray(m, float) / .0254              # distance |y| au plan de symetrie (m) -> x
mm = lambda v: np.asarray(v, float) / IN                 # longueur en mm -> pouces


def droite(A, B):
    """ligne donnee par bras = A + B |y| (metres) -> fonction a(x) en pouces"""
    return lambda x: 43.25 - (A + B * np.asarray(x, float) * .0254) / .0254


# ------------------------------------------------------------------ matrices 4x4 (points en colonnes)
def rot(axe, deg):
    x, y, z = np.asarray(axe, float) / np.linalg.norm(axe); t = math.radians(deg); c, s = math.cos(t), math.sin(t); k = 1 - c; M = np.eye(4)
    M[:3, :3] = [[c + x * x * k, x * y * k - z * s, x * z * k + y * s], [y * x * k + z * s, c + y * y * k, y * z * k - x * s], [z * x * k - y * s, z * y * k + x * s, c + z * z * k]]; return M


def tra(v): M = np.eye(4); M[:3, 3] = v; return M


def matrice(P, Q, deg):
    """rotation de deg degres autour de l'axe P -> Q (regle de la main droite)"""
    P, Q = np.asarray(P, float), np.asarray(Q, float); return tra(P) @ rot(Q - P, deg) @ tra(-P)


def applique(M, P): P = np.asarray(P, float); return P @ np.asarray(M)[:3, :3].T + np.asarray(M)[:3, 3]


def vise(A0, B0, A1, B1):
    """matrice rigide qui porte le segment A0 -> B0 sur la direction A1 -> B1, A0 allant en A1 (corps de verin ; pour la tige : vise(B0, A0, B1, A1))"""
    A0, B0, A1, B1 = (np.asarray(q, float) for q in (A0, B0, A1, B1)); u = (B0 - A0) / np.linalg.norm(B0 - A0); v = (B1 - A1) / np.linalg.norm(B1 - A1); w = np.cross(u, v); s = np.linalg.norm(w); c = float(u @ v)
    R = np.eye(4) if s < 1e-9 else rot(w, math.degrees(math.atan2(s, c))); return tra(A1) @ R @ tra(-A0)


def decale_poly(P, d):
    """polygone ferme (n, 2) decale de d vers l'exterieur (onglets)"""
    P = np.asarray(P, float); aire = .5 * np.sum(P[:, 0] * np.roll(P[:, 1], -1) - np.roll(P[:, 0], -1) * P[:, 1]); s = 1 if aire > 0 else -1; e = np.roll(P, -1, 0) - P; e /= np.linalg.norm(e, axis=1, keepdims=True); n = s * np.stack([e[:, 1], -e[:, 0]], 1); m = np.roll(n, 1, 0); b = n + m; return P + d * b * (2 / np.maximum((b * b).sum(1), .35))[:, None]


# ================================================================== 1. LIGNES DE LA PEAU (fonctions de x -> a) [M] plan d'usine et photos, +-0,5 in
BOUDIN_H, BOUDIN_B = droite(4.4440, .0210), droite(4.366, .0268)                    # bord arriere du boudin de degivrage : extrados, intrados
LEVRE = droite(5.8674, -.06927)                                                     # bord de fuite de la peau fixe d'extrados au-dessus du volet (84,7 % de corde)
_LB1, _LB2 = droite(5.6047, -.0550), droite(5.5930, -.0505)
def LEVRE_B(x): return np.where(np.asarray(x, float) < 112.2, _LB1(x), _LB2(x))     # bord arriere de la peau fixe d'intrados devant le volet (70,5 % de corde)
RETRAIT_NEZ, PIED_NEZ = mm(8.0), mm(14.0)                                           # volet RENTRE : son nez est 8 mm derriere le bord de la peau fixe d'intrados (simple trait sombre sur la photo officielle du TBM 960 en croisiere : 0 a 12 mm ; 70 mm a l'emplanture et 40 au bout a 10 deg : verifie) [M] ; la peau d'intrados du volet commence 14 mm plus loin, apres le petit arrondi du bas du nez
def VOLET_AV(x): return LEVRE_B(x) - RETRAIT_NEZ - PIED_NEZ                         # bord avant de la peau d'intrados du volet, volet rentre
AILERON_H, AILERON_B0, AILERON_B1 = droite(5.5714, -.0468), droite(5.4087, -.0354), droite(5.4425, -.0386)      # joint d'extrados (bord de la peau fixe) ; intrados : bord de la peau fixe, bord avant de l'aileron (fente noire entre les deux)
TAB_H, TAB_B = droite(6.0381, -.08217), droite(5.9855, -.0738)                      # compensateur (aileron GAUCHE seulement) : joint d'extrados = charniere piano, joint d'intrados
SPOILER_AV, SPOILER_AR = droite(5.5229, -.05105), droite(5.5991, -.04963)           # bords avant et arriere du logement du spoiler
def LONGERON_AR(x): return -167.7 + .03995 * (np.asarray(x, float) - 34.47)         # face ARRIERE de l'ame du longeron arriere ; ame de 3 mm, face avant .12 plus en avant
LONGERON_AV = -144.6                                                                # ame du longeron avant (25 % de corde) ; face arriere vers -144.9

# ------------------------------------------------------------------ stations en envergure (x)
# (bouts du volet, de l'aileron et du winglet : ce sont des PLANS, pas des abscisses ; voir PLANS et x_bout plus bas)
X_SPOILER = (148.6, 196.4)
CLOISON = dict(x=(143.8, 145.4), a=(-139.6, -177.4), h=mm(50.0), ep=mm(5.0), avant=[(-139.31, 6), (-139.43, 11), (-139.62, 16), (-139.9, 22), (-140.2, 28), (-140.65, 34), (-141.0, 39), (-141.5, 43.5), (-142.0, 47), (-142.5, 49), (-143.1, 50)], trous=[(-155.4, 21.5), (-174.7, 27.0)], d_trou=mm(9.0))      # [M] x : a l'avant et a l'arriere, la cloison est ouverte de 2,4 deg (pied releve sur DGA 1372, nez sur F-HEGM) ; profil avant : (a, hauteur mm) ; dessus parallele a la peau ; bord arriere droit et vertical ; deux TROUS debouchants (a, hauteur mm) ; cordon de mastic au pied, plaque epaissie en bas
X_JOINT_PEAU = 110.3                                                                # joint de tole d'extrados
NERVURES = [50.0, 66.5, 84.3, 103.1, 124.8, 149.2, 176.0, 200.8]                    # nervures probables [M] : rien de visible dessus : la peau des 900 et 960 est lisse, mastiquee et peinte ; servent aux nervures interieures et aux paliers
BOUDINS = [(29.7, 110.2), (110.2, 171.3), (171.3, 230.65)]                           # troncons du boudin ; le bout interieur touche le joint du karman [M] N961PG ; a GAUCHE le radar interrompt : (110,2 ; 171,2) puis (185,0 ; 230,7)

# vis du boudin : une rangee le long de chacun des deux bords, tetes fraisees cruciformes de 8 mm, chacune dans une coupelle grise de 15 mm qui TOUCHE le bord du boudin [M]
VIS_BOUDIN_H = X_([.797, .891, .99, 1.073, 1.158, 1.244, 1.335, 1.423, 1.507, 1.592, 1.677, 1.766, 1.854, 1.934, 2.011, 2.09, 2.167, 2.244, 2.325, 2.407, 2.488, 2.568, 2.648, 2.73, 2.824, 2.911, 2.998, 3.093, 3.185, 3.281, 3.375, 3.469, 3.564, 3.66, 3.746, 3.835, 3.921, 4.01, 4.099, 4.189, 4.274, 4.357, 4.45, 4.543, 4.639, 4.725, 4.814, 4.902, 4.991, 5.09, 5.188, 5.285, 5.386, 5.485, 5.584, 5.682, 5.80])      # extrados, abscisses x des 57 vis ; a GAUCHE les quatre de 4,357 a 4,639 m n'existent pas (radar)
VIS_BOUDIN_B = np.arange(31.6, 229.5, 3.555)                                        # intrados, pas 90,3 mm ; a GAUCHE rien entre x 170,8 et 185,5
RETRAIT_VIS_BOUDIN = .33                                                            # l'axe des vis est .33 in derriere le bord du boudin (BOUDIN_H ou BOUDIN_B)
VIS_SAUMON = A_([4.733, 4.809, 4.892, 4.975, 5.057, 5.090, 5.126, 5.223])           # a des huit vis sombres a fleur, sur le winglet, le long du joint d'extrados (retrait .35 in)

# ================================================================== 2. VOLET : axe virtuel, plans des rails
# Le volet tourne autour d'une ligne droite situee dans l'air, 24 a 37 cm SOUS l'aile : centre commun des glissieres en arc de cercle des trois rails [D] fig. 7.2.5, [C] rails de N101NX
AXE_I, AXE_E = P3(32.3, -39.26, -181.1), P3(198.8, -14.09, -170.5)
U_VOLET = (AXE_E - AXE_I) / np.linalg.norm(AXE_E - AXE_I)                           # le long de l'axe, vers le bout d'aile (t)
_r = P3(0, 0, -1); _r = _r - (_r @ U_VOLET) * U_VOLET; R_VOLET = _r / np.linalg.norm(_r)      # vers l'ARRIERE (s)
H_VOLET = np.cross(U_VOLET, R_VOLET)                                                # vers le HAUT (h)
BRAQUAGE = dict(rentre=0.0, decollage=10.0, atterrissage=34.0); VOLET_MAX = 34.0    # [O]


def axe_volet(x): return AXE_I + U_VOLET * ((np.asarray(x, float)[..., None] - AXE_I[0]) / U_VOLET[0])


def sht(P):
    """point(s) de H -> (s, h, t) en MILLIMETRES depuis l'axe virtuel : s vers l'arriere, h vers le haut, t le long de l'axe depuis AXE_I"""
    w = np.asarray(P, float) - AXE_I; return np.stack([w @ R_VOLET, w @ H_VOLET, w @ U_VOLET], -1) * IN


def rayon(P): q = sht(P); return np.hypot(q[..., 0], q[..., 1])


class Rail:
    """repere d'un rail : origine sur l'axe virtuel. pt(s, h, t) : millimetres -> H (t = distance au plan du rail, + vers le bout d'aile)."""
    def __init__(self, x, R): self.x, self.R, self.O = x, R, axe_volet(x)
    def pt(self, s, h, t=0.0): s, h, t = np.broadcast_arrays(np.asarray(s, float), np.asarray(h, float), np.asarray(t, float)); return self.O + (s[..., None] * R_VOLET + h[..., None] * H_VOLET + t[..., None] * U_VOLET) / IN
    def sht(self, P): w = np.asarray(P, float) - self.O; return np.stack([w @ R_VOLET, w @ H_VOLET, w @ U_VOLET], -1) * IN
    def mat(self):
        """matrice qui pose une piece dessinee en POUCES dans le repere (X = s, Y = h, Z = -t) du rail (main droite)"""
        M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = R_VOLET, H_VOLET, np.cross(R_VOLET, H_VOLET), self.O; return M


RAIL_I, RAIL_C, RAIL_E = Rail(34.47, 438.0), Rail(113.7, 272.0), Rail(201.2, 270.0)      # abscisse x SUR L'AXE (la plaque, plus haut, est a x 31,9 / 112,2 / 199,8) ; rayon du milieu de la glissiere, mm
RAILS = dict(I=RAIL_I, C=RAIL_C, E=RAIL_E)

# BOUTS : plans perpendiculaires a l'axe du volet, donc paralleles aux plans des rails ; donnes par (rail, t en mm). Releves sur la photo du TBM 940 n. 1372 volets 34 deg (camera calculee, +-6 mm) [M] :
# le volet, en tournant, glisse dans ces plans sans jamais toucher ni l'aileron ni l'emplanture.
PLANS = dict(fixe_i=(RAIL_I, -68.0),                                                 # talon fixe de l'emplanture (peau) : comble l'espace entre le karman (x 29,6) et le bout du volet, du longeron arriere au bord de fuite
             volet_i=(RAIL_I, -67.1), echancrure_i=(RAIL_I, 33.0),                    # bout interieur du volet ; bord interieur de son echancrure (nervure de bout a t = 35)
             echancrure_e=(RAIL_E, -33.0), volet_e=(RAIL_E, 22.0),                    # idem, bout exterieur (nervure a t = -35)
             fixe_e=(RAIL_E, 27.0), aileron_i=(RAIL_E, 33.0),                         # fin du panneau fixe (levre) d'extrados et de la peau d'intrados ; bout interieur de l'aileron
             aileron_e=(RAIL_E, 1011.0), saumon=(RAIL_E, 1016.0))                     # bout exterieur de l'aileron ; joint aile / winglet, extrados et intrados, du bord d'attaque au bord de fuite (8 a 9 vis a fleur de chaque cote)


def x_plan(nom, y, a):
    """abscisse x du point de hauteur y et d'abscisse axiale a dans le plan de bout nomme"""
    rail, t = PLANS[nom] if isinstance(nom, str) else nom; return rail.O[0] + (t / IN - (np.asarray(y, float) - rail.O[1]) * U_VOLET[1] - (np.asarray(a, float) - rail.O[2]) * U_VOLET[2]) / U_VOLET[0]


def x_bout(nom, a, face="h"):
    """abscisse x ou le plan de bout coupe la peau (face "h" extrados ou "b" intrados) a l'abscisse axiale a (nombre ou tableau)"""
    a = np.asarray(a, float); x = np.full(a.shape, 236.0 if nom in ("aileron_e", "saumon") else (31.0 if nom.endswith("_i") and nom != "aileron_i" else 200.0))
    for _ in range(12): x = x_plan(nom, (y_haut if face == "h" else y_bas)(x, a), a)
    return x


def plan_bout(nom):
    """(point, normale unitaire vers le bout d'aile) du plan nomme"""
    rail, t = PLANS[nom]; return rail.pt(0, 0, t), U_VOLET


def bord_plan(nom, face, a0, a1, pas=1.0):
    """trace du plan de bout sur la peau, de a0 a a1 : points a plat (u, v)"""
    a = np.linspace(a0, a1, max(2, int(abs(a1 - a0) / pas) + 1)); return uv(x_bout(nom, a, face), a, face)


def bord_ligne(f, face, x0, x1, pas=3.0):
    """trace d'une ligne a = f(x) sur la peau, de x0 a x1 : points a plat (u, v)"""
    x = np.linspace(x0, x1, max(2, int(abs(x1 - x0) / pas) + 1)); return uv(x, f(x), face)


# LIMITE entre l'aile (module peau, cote fuselage) et le bout d'aile (module saumon : piece peinte du bord d'attaque, glace, winglet). Ligne a plat (u, v), du bord de fuite haut au bord de fuite bas en passant par le bord d'attaque :
# joint du winglet, biais, puis bout du boudin (x 230,7) autour du bord d'attaque. Fente de 1,5 mm : chacun s'arrete a .03 in de la ligne (decalee en u), fond noir pose par saumon.
X_BOUDIN_FIN, A_COIN_SAUMON, A_JOINT_AV = 230.7, -140.3, -143.8
def _limite_saumon():
    H = bord_plan("saumon", "h", float(a_bf(239.86)) + .01, A_JOINT_AV); B = bord_plan("saumon", "b", A_JOINT_AV, float(a_bf(239.91)) + .01); c = uv(np.full(2, X_BOUDIN_FIN), np.full(2, A_COIN_SAUMON), "h")[:1], uv(np.full(2, X_BOUDIN_FIN), np.full(2, A_COIN_SAUMON), "b")[:1]
    v = np.linspace(float(c[0][0, 1]), float(c[1][0, 1]), 41); return np.concatenate([H, np.linspace(H[-1], c[0][0], 6)[1:-1], np.stack([np.full(41, -X_BOUDIN_FIN), v], 1), np.linspace(c[1][0], B[0], 6)[1:-1], B])


LIMITE_SAUMON = _limite_saumon()
EP_RAIL, L_GLISSIERE, D_GALET = 14.0, 24.0, 25.0                                    # mm : epaisseur des plaques, largeur de la glissiere, diametre des galets (joues de 42)


def tourne_volet(deg): return matrice(AXE_E, AXE_I, deg)                            # sortie du volet : le bord de fuite recule et descend
def tourne_sh(s, h, deg): t = np.radians(deg); s, h = np.asarray(s, float), np.asarray(h, float); return s * np.cos(t) + h * np.sin(t), h * np.cos(t) - s * np.sin(t)      # la meme rotation en (s, h)


# contours des pieces reelles, dans le plan du rail, mm [C] gabarits : ailes/recherche/volets_documents/rail_interne_axes_avion_UP_TO_LDG.png et rail_externe_reel_axes_avion_UP_TO_LDG.png
RAIL_INTERNE = dict(
    oreilles=[(-309, 552, 11), (-296, 399, 11)],                                    # (s, h, rayon du trou) : attaches au longeron arriere (haute, basse) ; la haute dessinee a 558 est abaissee pour passer sous la peau
    dessus=[(-318, 562), (-200, 531), (-60, 494), (100, 456)], rayon_dessus=471.0,  # arete superieure, puis arc concentrique
    coin_bas_av=(-224, 352), coin_bas_ar=(199, 283), pointe_ar=(323, 317),
    glissiere=(-11.5, 41.5),                                                        # angles (deg depuis la verticale, + vers l'arriere) des bouts de la glissiere
    galets=[[(-73, 431), (49, 435)], [(3, 437), (124, 420)], [(180, 399), (284, 333)]],      # centres des deux galets : rentre, 10 deg, 34 deg
    verin=dict(pivot=(-249, 409), arbre=(-215, 425), R=370.0, psi=-8.4, t=17.5, boitier=(8.0, 70.0)),      # pivot du corps (sur la ligne de la vis), axe de l'arbre d'entree (30 mm derriere le pivot et 23 mm AU-DESSUS de la vis : roue et vis sans fin [D]), cercle de l'ecrou, angle de l'ecrou volet rentre, plan de la vis (+ = vers le bout d'aile), encombrement du boitier en t
    chariot=[(-126, 400), (-97, 452), (-80, 459), (78, 464), (81, 455), (74, 443), (74, 407), (82, 393), (73, 387), (30, 386), (0, 370), (-31, 341), (-73, 340)])      # plaque du chariot, volet rentre ; elle est du cote du bout d'aile, sa face volet a 27 mm du rail
RAIL_CENTRAL = dict(rayon_ext=285.0, rayon_int=220.0, glissiere=(-14.0, 33.5), galets=[-3.5, 6.5, 30.5],      # rail mince PENDU sous la peau, cache dans son carenage ; un seul galet : angle rentre, 10, 34 deg
    pastille=dict(a=-164.1, d=95.0), chape=dict(s=(-52.0, 43.0), l=88.0, joues=21.0, ep=5.0, axe_sous_peau=44.0))      # pastille octogonale jaune-vert (point de levage), chape du volet
RAIL_EXTERNE = dict(
    oreilles=[(-209, 336, 9), (-208, 216, 9)], palier_aileron=(-78, 252),           # le roulement interieur de l'AILERON est dans cette plaque (bague 30 / 19 / 9,5 mm)
    trous=[(-18, 217, 24), (52, 207, 24), (69, 177, 6), (106, 217, 7.5), (128, 204, 7.5), (86, 184, 7.5), (108, 172, 7.5), (-187, 244, 4), (-155, 234, 4), (-192, 229, 4), (-160, 219, 4)],
    coin_bas_ar=(134, 154), pointe_ar=(219, 189), glissiere=(-14.0, 42.0),
    galets=[[(-39, 267), (38, 267)], [(8, 270), (83, 257)], [(117, 243), (181, 201)]],
    verin=dict(pivot=(-173, 231), arbre=(-142, 252), R=222.0, psi=-4.4, t=-17.5, boitier=(-70.0, -8.0)))      # verin et chariot du cote du FUSELAGE (t < 0) ; face lisse vers l'aileron


def ecrou(rail, deg):
    """centre de l'ecrou du verin (H) pour un braquage donne"""
    v = (RAIL_INTERNE if rail is RAIL_I else RAIL_EXTERNE)["verin"]; p = math.radians(v["psi"] + deg); return rail.pt(v["R"] * math.sin(p), v["R"] * math.cos(p), v["t"])


def pivot(rail): v = (RAIL_INTERNE if rail is RAIL_I else RAIL_EXTERNE)["verin"]; return rail.pt(*v["pivot"], v["t"])
def arbre(rail): v = (RAIL_INTERNE if rail is RAIL_I else RAIL_EXTERNE)["verin"]; return rail.pt(*v["arbre"], v["t"])      # milieu du boitier sur l'arbre d'entree
PAS_VIS = dict(I=5.0, E=3.03)                                                       # mm par tour [E] : les deux verins tournent ensemble, l'ecrou interieur va 1,65 fois plus vite


def tours(deg):
    """tours de l'arbre de commande depuis volet rentre (les bielles, les arbres et les vis tournent ensemble, 43 tours en tout [E])"""
    L = lambda d: float(np.linalg.norm(ecrou(RAIL_I, d) - pivot(RAIL_I))) * IN; return (L(deg) - L(0.0)) / PAS_VIS["I"]


# ------------------------------------------------------------------ transmission : moteur sous le plancher, bielles tournantes derriere le longeron arriere
_c = arbre(RAIL_I); _d = arbre(RAIL_E)
def ligne_bielles(x, leve=0.0): f = (np.asarray(x, float) - _c[0]) / (_d[0] - _c[0]); return _c + np.asarray(f)[..., None] * (_d - _c) + np.asarray(leve)[..., None] * P3(0, 1, 0)
FERRURES_LOGEMENT = [73.8, 113.0, 148.2, 172.3]                                     # quatre petites nervures blanches dans des encoches trapezoidales du panneau du logement, chacune avec une plaquette et deux vis six pans ; les trois premieres portent les paliers (moyenne entre photos de N101NX et longueurs officielles des bielles) [M]
PALIERS = [ligne_bielles(x) for x in FERRURES_LOGEMENT[:3]]                          # paliers AVIAC, sur la droite qui joint les deux boitiers (longueurs officielles des bielles : 969, 958, 857, 1209 mm ; figure 7.2.4) [D]
SORTIE_FUSELAGE = ligne_bielles(28.9)                                               # boitier rond a bride sur la nervure du fuselage, d'ou sort la premiere bielle
MOTEUR_VOLET = P3(0.0, -23.4, -173.3)                                               # moteur AVIAC 6157-1 sous le plancher de cabine, sur l'axe de l'avion [O] bras 5,500 : cache, montre seulement dans la visionneuse
R_BIELLE = .42                                                                      # rayon des tubes (in)
BIELLES = [(MOTEUR_VOLET + P3(3.6, 0, 0), _c), (_c, PALIERS[0]), (PALIERS[0], PALIERS[1]), (PALIERS[1], PALIERS[2]), (PALIERS[2], _d)]      # axes des troncons (longueurs sans les accouplements, manuel : 726, 969, 958, 857, 1209 mm [D]) ; la premiere va du moteur au boitier interieur en traversant SORTIE_FUSELAGE

# ================================================================== 3. SECTIONS DU VOLET ET DE SON LOGEMENT
EP_LEVRE, JEU_LEVRE = mm(3.0), mm(1.6)                                              # epaisseur de la peau fixe a la levre ; jeu sous elle
# le nez du volet est RETRAIT_NEZ derriere le bord de la peau fixe d'intrados
def a_nez(x): return LEVRE_B(x) - RETRAIT_NEZ                                       # bras du point le plus avance du volet
_AV0 = VOLET_AV                                                                     # debut de l'arrondi du bas du nez


def rayon_levre(x):
    """distance (in) de l'axe virtuel a la face interieure de la levre : aucun point du volet en avant de la levre ne doit la depasser moins JEU_LEVRE"""
    x = float(x); a = float(LEVRE(x)); return float(rayon(P3(x, y_haut(x, a) - EP_LEVRE, a))) / IN


_SX = np.r_[29.6, np.arange(32, 201, 4.0), 201.3]
_RL = np.array([rayon_levre(x) for x in _SX])
_NEZ = [(.80, .020), (.56, .070), (.30, .150), (.09, .225)]                         # bas du nez : fraction de PIED_NEZ, hauteur / epaisseur de l'aile (face avant presque droite, figure 7.2.5 C)
_DOS = [(0, .29), (.03, .36), (.10, .435), (.22, .50), (.37, .55), (.534, .58), (.68, .605), (.805, .617), (.92, .600)]      # nez et dessus : fraction nez -> levre, hauteur [D] + rayon


def nez_volet(x, n=41):
    """contour (a, y) du nez du volet dans le plan x : du bas (a = _AV0) a la levre d'extrados, en passant par le nez"""
    x = float(x); an, al = float(a_nez(x)), float(LEVRE(x)); L = an - al; yb = lambda a: y_bas(x, a); T0 = y_haut(x, an) - yb(an); x0 = (an - float(_AV0(x))) / L; Q = [(x0, 0.0)] + [(k * x0, e) for k, e in _NEZ] + _DOS
    P = [(an - k * L, yb(an - k * L) + e * T0) for k, e in Q]; P.append((al, y_haut(x, al) - EP_LEVRE - JEU_LEVRE)); P = np.array(P); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; f = spline(s, P); C = f(np.linspace(0, s[-1], n))
    O = axe_volet(x); Rm = float(np.interp(x, _SX, _RL)) - float(JEU_LEVRE)         # limite : tourner sans toucher la levre
    for k in range(n):
        q = P3(x, C[k, 1], C[k, 0]); w = sht(q) / IN; r = math.hypot(w[0], w[1])
        if r > Rm: w[0] *= Rm / r; w[1] *= Rm / r; z = AXE_I + w[0] * R_VOLET + w[1] * H_VOLET + w[2] * U_VOLET; C[k] = z[2], z[1]
    return C


def section_volet(x, n=41, m=14):
    """section fermee du volet dans le plan x : (a, y) du bord de fuite haut, vers l'avant par l'extrados, le nez, puis l'intrados jusqu'au bord de fuite bas"""
    x = float(x); al = float(LEVRE(x)); f = np.linspace(0, 1, m); ah = float(a_bf(x)) + f * (al - .26 - float(a_bf(x))); H = np.stack([ah, y_haut(np.full(m, x), ah)], 1); N = nez_volet(x, n)[::-1]; ab = N[-1, 0] + f[1:] * (float(a_bf(x)) - N[-1, 0]); B = np.stack([ab, y_bas(np.full(m - 1, x), ab)], 1); return np.concatenate([H, N, B])


def logement_volet(x, n=33):
    """face interieure (vers le volet) du panneau blanc du logement, dans le plan x : (a, y) du bas (devant le nez, 20 mm au-dessus de la peau d'intrados) jusqu'a la levre d'extrados. Le volet y tourne sans toucher : jeu 10 mm au nez, 1,6 a la levre."""
    x = float(x); N = nez_volet(x, 161); Q = sht(np.stack([np.full(len(N), x), N[:, 1], N[:, 0]], 1)) / IN; ph, r = np.arctan2(Q[:, 0], Q[:, 1]), np.hypot(Q[:, 0], Q[:, 1]); k = int(ph.argmin()); r[k:] = np.maximum.accumulate(r[k:])      # enveloppe du nez pendant la rotation
    P = np.stack([r * np.sin(ph), r * np.cos(ph)], 1); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); jeu = mm(10.0) + (JEU_LEVRE - mm(10.0)) * np.clip((ph - ph[k]) / (ph[-1] - ph[k]), 0, 1); P = P + jeu[:, None] * np.stack([-T[:, 1], T[:, 0]], 1); P = P[int(P[:, 0].argmin()):]
    t0 = float(Q[0, 2]); vers = lambda w: AXE_I + w[0] * R_VOLET + w[1] * H_VOLET + t0 * U_VOLET; a0 = vers(P[0])[2]; hb = float(sht(P3(x, y_bas(x, a0) + mm(20.0), a0))[1]) / IN
    if hb < P[0, 1] - .05: P = np.concatenate([[[P[0, 0], hb]], P])
    l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; u = np.linspace(0, l[-1], n); P = np.stack([np.interp(u, l, P[:, 0]), np.interp(u, l, P[:, 1])], 1); W = np.array([vers(w) for w in P]); return np.stack([W[:, 2], W[:, 1]], 1)


# echancrures du nez du volet aux deux bouts : au-dela des plans echancrure_i / echancrure_e, rien en avant de cette abscisse s (mm) [M] ; la peau d'INTRADOS du volet s'arrete a ces memes plans, le carenage mobile ferme dessous
ECHANCRURE_VOLET = dict(I=76.0, E=70.0)
# decoupes de la peau FIXE d'intrados pour les rails (x0, x1, a avant) -> jusqu'au bord de la peau ; cachees par les carenages fixes
DECOUPE_RAIL_I = dict(s=-226.0, t=(-38.0, 50.0)); DECOUPE_RAIL_E = dict(s=-226.0, t=(-58.0, 27.0))      # abscisse s du bord avant de la decoupe, etendue en t (mm)

LOGEMENT_T = dict(i=76.0, e=-76.0)                                                   # le panneau blanc du logement va du plan t = 76 (rail I) au plan t = -76 (rail E) ; au-dela, baies ouvertes jusqu'a l'ame du longeron : rail, chariot, verin. Une nervure blanche ferme chaque bout du panneau, une paroi ferme chaque bout de l'aile (plans fixe_i et fixe_e). Encoches trapezoidales du panneau : FERRURES_LOGEMENT

# ================================================================== 4. CARENAGES DES RAILS (trois par volet) : moitie avant fixe sous l'aile, moitie arriere portee par le volet ; joint droit de 10 mm, presque vertical, dans le plan de l'axe virtuel. Moyenne de trois sources independantes (vraies pieces, TBM 960 F-HAHF, profils de N700EL et N883CA), +-12 mm [M]
CARENAGES = dict(                                                                    # quille (s, h) en mm dans le plan du rail ; t : flancs a la base (sous la peau), mm depuis le plan du rail
    I=dict(rail="I", fixe=[(-390, 352), (-374, 336), (-350, 318), (-310, 299), (-265, 283.5), (-210, 272.5), (-154, 267.5), (-78, 264), (-10, 262.5)], mobile=[(0, 267), (150, 267), (300, 276), (350, 280), (394, 372)], t=(-32.0, 56.0), prof=88.0, note="flanc cote bout d'aile presque vertical"),
    C=dict(rail="C", fixe=[(-341, 297), (-333, 286), (-317, 270.5), (-302, 259.5), (-268, 245.5), (-233, 235.5), (-197, 227.5), (-160, 220.5), (-62, 211), (-10, 210.6)], mobile=[(0, 212), (120, 214), (220, 221), (317, 233), (363, 316)], t=(-44.0, 50.0), prof=95.0, note="U symetrique, 69 mm de large a mi-hauteur ; autocollant JACKING POINT sur la face vers le bout d'aile"),
    E=dict(rail="E", fixe=[(-311, 236), (-299, 222), (-275, 209.5), (-257, 201.5), (-237, 194), (-216, 186.5), (-178, 177.5), (-147, 171), (-112, 164), (-64, 155.5), (-10, 151.5)], mobile=[(0, 152), (130, 151), (262, 157), (308, 236)], t=(-60.0, 22.0), prof=88.0, note="flanc cote aileron dans le plan du bout du volet (t = 22), avec deux vis sombres ; V a petite quille arrondie vers t = 5"))

# ================================================================== 5. AILERON, COMPENSATEUR (gauche), SPOILER
AILERON_I = RAIL_E.pt(-78, 252)                                                     # roulement dans la plaque du rail externe
AILERON_E = P3(239.6, y_bas(238.5, -165.8) + mm(18.0), -165.8)                      # bossage du bras triangulaire boulonne sur la nervure de bout [M]
AILERON_COURSE = (-20.0, 15.0)                                                      # degres [O] : + = bord de fuite vers le HAUT
def axe_aileron(x): f = (np.asarray(x, float) - AILERON_I[0]) / (AILERON_E[0] - AILERON_I[0]); return AILERON_I + f[..., None] * (AILERON_E - AILERON_I)
def tourne_aileron(deg): return matrice(AILERON_I, AILERON_E, deg)


def section_aileron(x, n=25, m=14):
    """section fermee de l'aileron (avec le compensateur) dans le plan x : (a, y) du bord de fuite haut, par l'extrados, le nez arrondi centre sur l'axe, le bord avant bas, puis l'intrados"""
    x = float(x); O = axe_aileron(x); al = float(AILERON_H(x)); ab = float(AILERON_B1(x)); lv = np.array([al - O[2], y_haut(x, al) - EP_LEVRE * .7 - O[1]]); R = math.hypot(*lv) - mm(2.5); a1 = al - mm(4.0); f = np.linspace(0, 1, m); ah = float(a_bf(x)) + f * (a1 - float(a_bf(x))); H = np.stack([ah, y_haut(np.full(m, x), ah)], 1)
    k0 = math.atan2(math.sqrt(max(R * R - (H[-1, 0] - O[2]) ** 2, .01)), H[-1, 0] - O[2]); bas = np.array([ab - O[2], y_bas(x, ab) + .05 - O[1]]); d = float(np.hypot(*bas)); k1 = math.atan2(bas[1], bas[0]) + math.acos(min(R / d, 1.0)); t = np.linspace(k0 - .03, k1, n); N = O[[2, 1]] + R * np.stack([np.cos(t), np.sin(t)], 1)
    u = np.linspace(0, 1, 7)[1:, None]; Z = N[-1] + (O[[2, 1]] + bas - N[-1]) * u                                                                          # arc centre sur l'axe, puis droite tangente jusqu'au bord avant bas
    aa = ab - .04 + f * (float(a_bf(x)) - ab + .04); B = np.stack([aa, y_bas(np.full(m, x), aa)], 1); return np.concatenate([H, N, Z, B])


def axe_tab(x): a = TAB_H(x); return np.stack([np.asarray(x, float), y_haut(x, a) - .09, np.asarray(a, float)], -1)      # charniere piano, au ras de l'extrados
TAB_I, TAB_E = axe_tab(201.6), axe_tab(239.2); TAB_COURSE = 14.0                    # degres, + = bord de fuite du compensateur vers le haut ; le compensateur prend toute l'envergure de l'aileron gauche (memes plans de bout)
BANDE_D = dict(x=(216.4, 224.6), corde=mm(35.0), pli=17.0)                          # aileron DROIT : petite bande fixe pliee vers le bas au bord de fuite, 5 a 8 rivets
def _axe_spoiler(x): a = float(SPOILER_AV(x)); return P3(x, y_haut(x, a) - mm(12.5), a + mm(30.0))
SPOILER_I, SPOILER_E = _axe_spoiler(X_SPOILER[0]), _axe_spoiler(X_SPOILER[1]); SPOILER_REPOS = 2.4      # axe : 30 mm DEVANT le bord avant et 12,5 sous l'extrados ; au neutre la plaque est deja levee de 2,4 deg (bord arriere vers 4,5 mm au-dessus de la peau) : milieu entre le gauche (7,2 mm +-2) et le droit (au ras) de DGA 1372 au sol [M]
X_CLOISON_SPOILER = 171.9                                                           # nervure blanche en travers du logement, a mi-longueur
ENCOCHE_SPOILER = dict(x=158.75, l=mm(48.0), avant=mm(18.5))                         # encoche rectangulaire du bord avant du logement, remplie par une languette claire du spoiler (trait noir en L)
def ouverture_spoiler():
    """contour (x, a) du trou de la peau d'extrados, coins vifs, avec son encoche avant ; le spoiler est 1,5 mm plus petit"""
    x0, x1 = X_SPOILER; e = ENCOCHE_SPOILER; g, d = e["x"] - e["l"] / 2, e["x"] + e["l"] / 2; av = lambda x: float(SPOILER_AV(x)); ar = lambda x: float(SPOILER_AR(x)); return [(x0, av(x0)), (g, av(g)), (g, av(g) + e["avant"]), (d, av(d) + e["avant"]), (d, av(d)), (x1, av(x1)), (x1, ar(x1)), (x0, ar(x0))]
X_SPOILER_COMMANDE, X_SPOILER_APPUI = 158.75, 186.2                                  # ferrure commandee ; charniere simple
_LOI = pchip([-20, -10, 0, 5, 10, 15], [-2.4, -2.4, 0, 10.1, 27.6, 55.6])           # aileron -> spoiler (deg en plus du neutre) ; angles totaux : 58 deg pour +15 [O], 30 pour +10 [M], 12,5 pour +5, 0 a partir de -10 : plaque dans la peau quand l'aileron descend
def loi_spoiler(al): return float(_LOI(np.clip(al, -20, 15)))
def tourne_spoiler(deg): return matrice(SPOILER_I, SPOILER_E, deg)

# ================================================================== 6. TRAIN PRINCIPAL GAUCHE (repos : sorti, amortisseur detendu)
X_JAMBE, A_JAMBE = 76.26, -161.08                                                   # axe de la jambe, VERTICAL dans H [M] ; voie 3,874 m, bras 5,190 m [O] ; il passe par l'essieu et par le milieu du pneu
Y_PEAU_JAMBE = y_bas(X_JAMBE, A_JAMBE)                                              # peau d'intrados au droit de la jambe : les hauteurs de la jambe s'en deduisent
COURSE_POSE, COURSE_AMORTI = 5.2, 6.5                                               # enfoncement avion pose ; enfoncement maximal (in). Chrome visible : 7,7 detendu, 2,5 (63 mm) pose
Y_ESSIEU_POSE = Y_PEAU_JAMBE - 26.1; ESSIEU = P3(X_JAMBE, Y_ESSIEU_POSE - COURSE_POSE, A_JAMBE)      # essieu avion pose [M] ; essieu au repos (detendu)
Y_BAS_FUT = Y_PEAU_JAMBE - 10.7                                                     # bas du fut (partie moulee fixe)
Y_HAUT_FUT = Y_PEAU_JAMBE + 7.75                                                    # sommet du fut, juste sous l'extrados
R_PNEU, R_PNEU_CHARGE, L_PNEU = 8.80, 7.50, 5.60                                    # pneu 18 x 5,5 : rayon libre, rayon sous charge, largeur [O]
PNEU = [(4.88, 2.10), (5.5, 2.45), (6.3, 2.74), (6.9, 2.78), (7.5, 2.70), (8.1, 2.48), (8.5, 2.10), (8.72, 1.50), (8.80, .80), (8.80, 0.0)]      # profil : (rayon, demi-largeur), sans les rainures
# empilement le long de l'essieu (x) : fusee vers l'exterieur = cote fourche. Repere commun de la jambe (essieu, fourche) et de la roue (jante, disque, frein) [M] plans Parker 40-489 et 30-311
ROUE_X = dict(joint=X_JAMBE + .44, z_int=-1.0, rebord_int=73.77, moyeu_int=74.29, rebord_ext=78.74, couronne=79.00, moyeu_ext=78.57, disque=(79.07, 79.45), etrier=(79.745, 80.83))      # joint des deux demi-jantes ; rebords ; bout de la couronne a 18 clavettes ; disque (epais .38) ; plaque du frein, en C autour de la fourche
FOURCHE = [(12.0, 78.9, 80.7), (9.0, 79.61, 80.96), (5.0, 80.01, 80.96), (0.0, 80.01, 80.90), (-1.6, 80.01, 80.90)]      # demi-fourche EXTERIEURE : (hauteur au-dessus de l'essieu, x de la face interieure, x de la face exterieure) [M] ; largeur le long de a : 3,3 in dans la fente du frein (3,5)
D_ESSIEU = dict(roulement=1.50, frein=1.64)                                         # essieu : porte par la fourche (jambe) ; roulements, ecrou, bouchon : roue_princ
RACCORD_FREIN = P3(80.35, ESSIEU[1] + 4.15, A_JAMBE + 3.75)                           # le flexible (jambe) arrive ici par le haut et l'avant ; le coude bleu et l'etrier sont a roue_princ
D_AXES = dict(rotule_av=1.10, rotule_ar=1.25, verin=.75, compas=.55, bielle=.31)    # diametres des axes : la jambe porte les tourillons des rotules, le puits porte leurs paliers sur les longerons ; oeil du verin large de 1,0 le long de a
D_CHROME = 2.70                                                                     # tube coulissant
ROTULE_AV, ROTULE_AR = P3(77.894, -15.779, -144.9), P3(75.645, -15.078, -165.75)    # axe de rotation de la jambe : deux rotules sur les longerons ; regle pour que les deux portes ferment au ras de la peau et que le pneu loge sous l'extrados (jeu .40) [M]
ANGLE_TRAIN = 86.32                                                                 # degres, de sorti a rentre (le pied va vers le fuselage, et 4,9 in vers l'avant)
def tourne_jambe(deg): return matrice(ROTULE_AV, ROTULE_AR, deg)
AXE_ROUE = (ESSIEU, ESSIEU + P3(1, 0, 0))
# compas (devant la jambe)
COMPAS_H0 = P3(X_JAMBE, Y_BAS_FUT + 1.35, A_JAMBE + 3.45); COMPAS_B0 = P3(X_JAMBE, ESSIEU[1] + 11.5, A_JAMBE + 3.25); L_COMPAS = 5.25      # pivots haut (fut) et bas (tete de fourche), entraxe de chaque bras
# porte de jambe : charniere propre sur l'aile, deux cols de cygne ; une bielle la relie au fut
CHARNIERE_AV, CHARNIERE_AR = P3(80.70, -17.47, -148.0), P3(80.70, -17.47, -163.0); ANGLE_PORTE = 87.76
def tourne_porte(deg): return matrice(CHARNIERE_AV, CHARNIERE_AR, deg)
# verin : contrevent et verrou ; corps sur l'ame du longeron arriere, tige sur le bossage arriere du fut
VERIN_FIXE = P3(50.0, y_bas(50.0, -164.8) + 3.1, -164.8); VERIN_TIGE0 = P3(78.4, y_bas(78.4, -164.8) - 2.4, -164.8)
ORDRE_TRAIN = (.12, .88)                                                            # part de la commande pendant laquelle la jambe tourne (le reste : pression, verrou)


def _coude(P, Q, L, avant):
    """sommet d'un compas a deux bras egaux L entre P et Q, du cote de la direction avant"""
    P, Q = np.asarray(P, float), np.asarray(Q, float); m = (P + Q) / 2; d = Q - P; e = np.linalg.norm(d); d = d / e; n = np.asarray(avant, float); n = n - (n @ d) * d; n /= np.linalg.norm(n); return m + n * math.sqrt(max(L * L - e * e / 4, 1e-6))


COMPAS_S0 = _coude(COMPAS_H0, COMPAS_B0, L_COMPAS, (0, 0, 1))                       # sommet commun, au repos
BIELLE_PORTE0 = P3(82.35, -31.55, -157.8)                                           # axe sur la porte (equerre de la face interieure)


def _bielle():
    """point d'attache de la bielle sur le fut : sa longueur doit etre la meme train sorti et train rentre, portes fermees"""
    D1 = applique(tourne_porte(ANGLE_PORTE), BIELLE_PORTE0); T = tourne_jambe(ANGLE_TRAIN); g = lambda x: np.linalg.norm(applique(T, P3(x, -29.09, -157.8)) - D1) - np.linalg.norm(P3(x, -29.09, -157.8) - BIELLE_PORTE0); lo, hi = 78.2, 80.6; a, b = g(lo), g(hi)
    if a * b > 0: return P3(79.3, -29.09, -157.8)
    for _ in range(60):
        c = .5 * (lo + hi); v = g(c)
        if a * v <= 0: hi = c
        else: lo, a = c, v
    return P3(.5 * (lo + hi), -29.09, -157.8)


BIELLE_FUT0 = _bielle(); L_BIELLE = float(np.linalg.norm(BIELLE_FUT0 - BIELLE_PORTE0))


def _angle_porte(th):
    """angle de la porte pour un angle th de la jambe : la bielle garde sa longueur"""
    F = applique(tourne_jambe(th), BIELLE_FUT0); g = lambda q: np.linalg.norm(applique(tourne_porte(q), BIELLE_PORTE0) - F) - L_BIELLE; q = th * ANGLE_PORTE / ANGLE_TRAIN
    for _ in range(30): d = (g(q + .01) - g(q - .01)) / .02; q -= float(np.clip(g(q) / d if abs(d) > 1e-6 else 0, -3, 3))
    return q


_TH = np.linspace(0, ANGLE_TRAIN, 60); _PH = np.array([_angle_porte(t) for t in _TH]); _PH = _PH - _PH[0]
def angle_porte(th): return float(np.interp(th, _TH, _PH))


# ---- contours, points (x, a), TRAIN RENTRE (portes fermees, a fleur de la peau d'intrados)
PORTE_JAMBE = [(50.594, -151.965), (50.608, -151.893), (50.645, -151.829), (50.701, -151.781), (50.769, -151.755), (50.843, -151.752), (66.095, -153.761), (66.415, -153.782), (66.736, -153.759), (67.05, -153.694), (67.354, -153.588), (67.64, -153.442), (67.904, -153.259), (68.141, -153.042), (73.476, -147.476), (73.808, -147.175), (74.18, -146.923), (74.582, -146.725), (75.009, -146.586), (75.451, -146.508), (75.899, -146.492), (76.345, -146.539), (76.78, -146.648), (77.196, -146.817), (77.584, -147.043), (77.937, -147.32), (78.247, -147.644), (78.509, -148.008), (78.717, -148.406), (78.868, -148.828), (78.958, -149.268), (78.986, -149.715), (78.884, -162.628), (78.85, -163.065), (78.756, -163.493), (78.603, -163.904), (78.394, -164.29), (78.134, -164.643), (77.827, -164.957), (77.48, -165.225), (77.099, -165.442), (76.692, -165.604), (76.266, -165.708), (75.829, -165.752), (66.087, -166.046), (65.998, -166.056), (65.912, -166.08), (65.831, -166.118), (65.378, -166.377), (65.291, -166.417), (65.198, -166.441), (65.102, -166.449), (57.4, -166.4), (50.469, -166.206), (50.402, -166.194), (50.341, -166.161), (50.294, -166.111), (50.264, -166.049), (50.255, -165.981)]      # contour lisse, vrais arcs, du coin avant bas au coin arriere bas par le haut [M] +-0,3 : D-FBNV, N850BN et photo Daher b (camera recalee sur la jambe seule) ; bord bas penche comme sur Sirocco et D-FBNV
PUITS_ROUE = dict(centre=(40.7, -156.2), r=9.96)                                     # poche ronde de la roue
_ang = lambda x, a: math.atan2(a + 156.2, x - 40.7)


def _arc(r, t0, t1, pas=6.0): n = max(2, int(abs(math.degrees(t1 - t0)) / pas) + 1); t = np.linspace(t0, t1, n); return [(40.7 + r * math.cos(q), -156.2 + r * math.sin(q)) for q in t]


PORTE_BASSE_X = [(10, 81.9), (7, 82.3), (5, 82.4), (0, 82.6), (-3, 82.6)]            # face exterieure, train sorti et detendu : (hauteur au-dessus de l'essieu, x) ; elle ferme alors au ras de la peau a .3 pres : la DESSINER fermee sur la peau, puis de_ferme
# porte basse (solidaire de la fourche), fermee : bord droit cote fuselage, deux arcs, col vers la porte de jambe
PORTE_BASSE = [(34.892, -163.618), (34.88, -163.748), (34.89, -163.879), (34.92, -164.006), (34.971, -164.127), (35.041, -164.237), (35.129, -164.335), (35.231, -164.417), (35.511, -164.608), (36.258, -165.025), (37.038, -165.376), (37.846, -165.659), (38.676, -165.87), (39.52, -166.009), (40.373, -166.075), (41.229, -166.066), (42.081, -165.983), (42.888, -165.833), (42.922, -165.826), (42.957, -165.819), (44.497, -165.476), (44.744, -165.404), (44.98, -165.301), (45.894, -164.829), (45.95, -164.799), (46.004, -164.767), (46.744, -164.324), (46.884, -164.255), (47.035, -164.212), (47.19, -164.196), (51.163, -164.123), (51.223, -164.11), (51.274, -164.075), (51.308, -164.023), (51.32, -163.963), (51.32, -152.407), (51.32, -152.05), (51.317, -152.007), (51.306, -151.965), (51.289, -151.926), (51.266, -151.889), (51.238, -151.857), (51.205, -151.829), (51.167, -151.807), (51.127, -151.792), (51.085, -151.783), (50.589, -151.718), (50.339, -151.686), (50.09, -151.653), (49.885, -151.611), (49.688, -151.539), (49.504, -151.441), (49.336, -151.317), (49.187, -151.17), (49.062, -151.003), (48.504, -150.141), (47.955, -149.493), (47.352, -148.895), (46.7, -148.35), (46.004, -147.864), (45.268, -147.44), (44.499, -147.08), (43.702, -146.787), (42.883, -146.564), (42.047, -146.412), (41.202, -146.333), (40.352, -146.326), (39.506, -146.392), (38.668, -146.531), (38.021, -146.697), (37.947, -146.727), (37.884, -146.778), (37.839, -146.844), (37.814, -146.92)]      # contour lisse, vrais arcs [M] +-0,3 : bord droit et levre remontes de .3 a 1.3 in vers la jambe : milieu entre les photos portes fermees (Sirocco, OE-EKZ, D-FBNV) et la photo Daher b ou elle est .45 plus haut sur la fourche ; epaulement et col arriere de D-FBNV et F-HAHF ; cercle de la poche ; la levre (x > 50,5) passe sous la porte de jambe
# ouverture de la peau : le tour des deux portes fermees, deja arrondi (8,5 degres par segment au plus ; petits coins : fleche sous .0035 in), decale de JEU_PORTE, et le cercle de la poche la ou la porte basse est coupee droit. Dans l'ordre : dent avant, cercle, epaulement et ligne du col, coin, tour de la porte de jambe. Refaire PORTE_JAMBE, PORTE_BASSE et cette liste ENSEMBLE (travail/aile/integration/train2/contours.py)
JEU_PORTE = .08
_T = [tuple(p) for p in decale_poly(PORTE_JAMBE, JEU_PORTE)]
OUVERTURE_TRAIN = [(50.354, -151.607), (50.103, -151.574), (49.907, -151.533), (49.721, -151.466), (49.547, -151.373), (49.388, -151.256), (49.248, -151.117), (49.127, -150.957), (48.568, -150.093), (48.013, -149.439), (47.406, -148.835), (46.749, -148.287), (46.047, -147.797), (45.305, -147.369), (44.53, -147.006), (43.726, -146.711), (42.9, -146.486), (42.058, -146.333), (41.206, -146.253), (40.35, -146.246), (39.496, -146.313), (38.652, -146.453), (37.813, -146.668), (36.996, -146.954), (36.208, -147.311), (35.453, -147.734), (34.737, -148.222), (34.067, -148.77), (33.447, -149.374), (32.882, -150.029), (32.376, -150.731), (31.932, -151.475), (31.555, -152.254), (31.247, -153.063), (31.01, -153.895), (30.847, -154.745), (30.758, -155.606), (30.744, -156.472), (30.805, -157.335), (30.941, -158.19), (31.15, -159.03), (31.432, -159.848), (31.784, -160.639), (32.203, -161.396), (32.686, -162.115), (33.23, -162.788), (33.83, -163.412), (34.482, -163.981), (35.183, -164.482), (35.469, -164.676), (36.222, -165.097), (37.009, -165.451), (37.823, -165.736), (38.659, -165.949), (39.511, -166.089), (40.371, -166.155), (41.234, -166.146), (42.092, -166.062), (42.903, -165.912), (42.938, -165.905), (42.974, -165.897), (44.517, -165.554), (44.772, -165.48), (45.015, -165.373), (45.931, -164.9), (45.988, -164.869), (46.045, -164.836), (46.782, -164.394), (46.913, -164.33), (47.05, -164.291), (47.195, -164.276), (49.988, -164.225), (50.058, -164.235), (50.121, -164.267), (50.171, -164.317), (50.203, -164.38), (50.212, -164.45), (50.175, -165.985), (50.187, -166.072), (50.227, -166.157), (50.292, -166.225), (50.374, -166.27), (50.461, -166.286), (57.399, -166.48), (65.105, -166.529), (65.211, -166.52), (65.318, -166.492), (65.415, -166.448), (65.868, -166.189), (65.94, -166.155), (66.014, -166.135), (66.093, -166.126), (75.834, -165.831), (76.279, -165.787), (76.716, -165.68), (77.134, -165.514), (77.525, -165.292), (77.881, -165.017), (78.195, -164.695), (78.462, -164.333), (78.676, -163.938), (78.833, -163.516), (78.929, -163.077), (78.964, -162.631), (79.066, -149.713), (79.038, -149.257), (78.945, -148.807), (78.791, -148.373), (78.577, -147.966), (78.309, -147.593), (77.99, -147.261), (77.629, -146.976), (77.231, -146.745), (76.805, -146.572), (76.359, -146.46), (75.902, -146.412), (75.442, -146.428), (74.989, -146.508), (74.552, -146.651), (74.139, -146.853), (73.759, -147.112), (73.42, -147.419), (68.085, -152.985), (67.854, -153.196), (67.599, -153.373), (67.322, -153.514), (67.029, -153.617), (66.725, -153.68), (66.415, -153.702), (66.103, -153.682)]
PLAFOND_PUITS = .15                                                                  # le plafond de la poche est a .15 in sous la face exterieure de l'extrados (le pneu rentre passe a .40 : garder .2 de jeu)
VIS_PORTE_BASSE = [(41.85, -158.3), (42.75, -153.0), (39.0, -157.95), (40.05, -152.7)]   # milieux des quatre paires de vis (deux a 20 mm, en ligne avec le bord droit), porte fermee [M] D-FBNV et photo Daher b


def de_ferme(quoi):
    """matrice qui ramene a l'etat de repos (train sorti) une piece dessinee TRAIN RENTRE : 'porte_jambe', 'porte_basse' ou 'jambe'"""
    return np.linalg.inv(tourne_porte(_PH[-1]) if quoi == "porte_jambe" else tourne_jambe(ANGLE_TRAIN))


# ================================================================== 7. BOUT D'AILE, FEUX, EQUIPEMENTS (x, a) sur la peau sauf mention ; details dans faits_equipements.txt
FEUX_BOUT = dict(fin_boudin=230.7, glace=234.6, l_glace=10.2)                       # le boudin s'arrete ; piece de bord d'attaque peinte ; glace moulee de 0,26 m autour du bout
PHARE = dict(p=P3(238.073, 3.910, -137.254), l=mm(137.0), h=mm(82.5), lacet=1.92, site=-1.05, roulis=7.39)      # bloc Whelen 71674 : centre de la face (y = milieu du profil), tourne de 6 a 9 deg vers le fuselage, 2,5 vers le bas
FEU_NAV = dict(p=P3(241.563, 4.396, -138.725), taille=(mm(100.8), mm(45.0), mm(59.0)))      # bloc Whelen 71170 : rouge a gauche, vert a droite, eclats blancs
RADAR = dict(x=178.0, sous_ba=1.2, r=5.86, nez=-113.0, joint=-129.4, vis=-129.35, cylindre=5.0, collier=(171.2, 183.65), queue=-143.4, langue=-154.8)      # nacelle du radar, GAUCHE seulement ; radome = cylindre long de 5,0 puis demi-ellipse de 11,1 ; 8 vis a tete ronde tous les 45 deg, motif tourne de 7,5 deg
PITOT = dict(x=149.2, a=-166.2, bout=-161.7, sous_peau=mm(90.0), d=.60)             # une par aile, sous l'intrados ; a = pied du mat (milieu de l'embase), bout = nez du tube
PALETTE_D = dict(x=174.0, l=2.8)                                                     # detecteur de decrochage, aile DROITE seulement, au bord d'attaque : platine de metal nu, 2 + 2 vis
OAT = dict(x=229.5, a=-152.8, d=mm(7.5), h=mm(25.0))                                 # sonde de temperature, GAUCHE seulement, sous l'intrados
BOUCHON = dict(x=202.2, a=-149.1, d=4.7, d_blanc=6.9, trou=2.62)                                # remplissage de carburant, extrados ; trou : rayon du trou de la peau (peau) ; embase, joint et bouchon : equipement
TERRE = dict(x=197.6, a=(-146.9, -150.8), h=mm(43.0))                                # plaque de mise a la terre dressee pres du bouchon
MISE_A_L_AIR = dict(x=206.0, a=(-150.4, -154.4), l=mm(43.0), h=mm(26.0))             # demi-ogive sous l'aile
PURGES = [(83.0, -163.6), (32.25, -140.5)]
TRAPPES_RONDES = [(205.1, -152.3, 186, 24), (177.2, -153.0, 186, 24), (149.9, -153.1, 186, 24), (124.9, -153.6, 186, 24), (94.3, -154.3, 186, 24), (217.3, -138.6, 175, 5), (190.0, -139.4, 186, 24), (162.1, -138.9, 186, 24), (136.1, -138.6, 186, 24), (113.6, -137.9, 168, 20), (93.1, -137.5, 186, 24), (75.1, -136.8, 168, 20), (58.2, -136.5, 168, 20), (41.4, -136.4, 168, 20)]      # (x, a, diametre exterieur mm, nombre de vis) : quatorze plaques de visite a fleur, intrados ; cercle des vis = .90 du diametre ; la derniere (217,3) n'a que cinq vis
AMARRAGE = dict(x=170.7, a=-163.4, l=mm(38.0), h=mm(34.0), trou=mm(20.0))             # ferrure d'amarrage sous l'aile, trou rond
MARCHE = dict(x=(30.1, 47.0), a=(-134.3, -143.95))                                    # bande antiderapante, extrados, GAUCHE seulement
MECHES = dict(aileron=(227.5, -178.4), volet=(192.2, -180.6), l=mm(165.0), piquee=25.0)      # meches d'electricite statique sous le bord de fuite ; deux autres au winglet

# ================================================================== 8. GROUPES MOBILES COMMUNS. Racine : AILE (fixe)
GROUPES = {
    "VOLET": dict(anim="volet", parent="AILE", origine=tuple(AXE_I)),
    "VERIN_VOLET_I": dict(anim="volet", parent="AILE", origine=tuple(pivot(RAIL_I))), "ECROU_I": dict(anim="volet", parent="AILE", origine=tuple(ecrou(RAIL_I, 0))),      # corps du verin (pivote sur sa fourche) ; ecrou et sa cale, alignes sur la vis
    "VERIN_VOLET_E": dict(anim="volet", parent="AILE", origine=tuple(pivot(RAIL_E))), "ECROU_E": dict(anim="volet", parent="AILE", origine=tuple(ecrou(RAIL_E, 0))),
    "VIS_I": dict(anim="volet", parent="VERIN_VOLET_I", origine=tuple(pivot(RAIL_I))), "VIS_E": dict(anim="volet", parent="VERIN_VOLET_E", origine=tuple(pivot(RAIL_E))),      # vis : tournent dans le corps
    "AILERON": dict(anim="aileron", parent="AILE", origine=tuple(AILERON_I)), "TAB": dict(anim="tab", parent="AILERON", origine=tuple(TAB_I)), "SPOILER": dict(anim="aileron", parent="AILE", origine=tuple(SPOILER_I)),
    "JAMBE": dict(anim="train", parent="AILE", origine=tuple(ROTULE_AV)), "COULISSE": dict(anim="amorti", parent="JAMBE", origine=tuple(ESSIEU)), "ROUE": dict(anim="roue", parent="COULISSE", origine=tuple(ESSIEU)),
    "COMPAS_H": dict(anim="amorti", parent="JAMBE", origine=tuple(COMPAS_H0)), "COMPAS_B": dict(anim="amorti", parent="JAMBE", origine=tuple(COMPAS_S0)),
    "PORTE_JAMBE": dict(anim="train", parent="AILE", origine=tuple(CHARNIERE_AV)), "BIELLE_PORTE": dict(anim="train", parent="AILE", origine=tuple(BIELLE_FUT0)),
    "VERIN_CORPS": dict(anim="train", parent="AILE", origine=tuple(VERIN_FIXE)), "VERIN_TIGE": dict(anim="train", parent="AILE", origine=tuple(VERIN_TIGE0)),
}


def angle_jambe(e): return ANGLE_TRAIN * float(lisse(e["train"], *ORDRE_TRAIN))


def etat(e):
    """matrices absolues des groupes communs ; identite au repos"""
    d = VOLET_MAX * e["volet"]; M = {"VOLET": tourne_volet(d)}; n = tours(d) * 360.0
    for k, r in (("I", RAIL_I), ("E", RAIL_E)):
        p, q0, q1 = pivot(r), ecrou(r, 0.0), ecrou(r, d); M["VERIN_VOLET_" + k] = vise(p, q0, p, q1); M["ECROU_" + k] = vise(q0, p, q1, p); M["VIS_" + k] = M["VERIN_VOLET_" + k] @ matrice(p, q0, n)
    al = e["aileron"]; M["AILERON"] = tourne_aileron(al); M["TAB"] = M["AILERON"] @ matrice(TAB_I, TAB_E, e["tab"]); M["SPOILER"] = tourne_spoiler(loi_spoiler(al))
    th = angle_jambe(e); J = tourne_jambe(th); M["JAMBE"] = J; z = COURSE_AMORTI * e["amorti"]; M["COULISSE"] = J @ tra((0, z, 0)); M["ROUE"] = M["COULISSE"] @ matrice(*AXE_ROUE, 360.0 * e["roue"])
    B = COMPAS_B0 + P3(0, z, 0); S = _coude(COMPAS_H0, B, L_COMPAS, (0, 0, 1)); M["COMPAS_H"] = J @ vise(COMPAS_H0, COMPAS_S0, COMPAS_H0, S); M["COMPAS_B"] = J @ vise(COMPAS_S0, COMPAS_B0, S, B)
    ph = angle_porte(th); M["PORTE_JAMBE"] = tourne_porte(ph); f, g = applique(J, BIELLE_FUT0), applique(M["PORTE_JAMBE"], BIELLE_PORTE0); M["BIELLE_PORTE"] = vise(BIELLE_FUT0, BIELLE_PORTE0, f, g)
    p = applique(J, VERIN_TIGE0); M["VERIN_CORPS"] = vise(VERIN_FIXE, VERIN_TIGE0, VERIN_FIXE, p); M["VERIN_TIGE"] = vise(VERIN_TIGE0, VERIN_FIXE, p, VERIN_FIXE); return M


if __name__ == "__main__":
    np.set_printoptions(suppress=True, precision=3)
    print("axe virtuel : u", U_VOLET, "arriere", R_VOLET, "haut", H_VOLET); print("sous la peau (in) :", [round(float(y_bas(x, axe_volet(x)[2]) - axe_volet(x)[1]), 2) for x in (34.47, 113.7, 200.0)])
    for k, r in RAILS.items(): print("rail", k, "origine", r.O, "glissiere au repos", r.pt(0, r.R), "peau h/b (h mm) a s=0", [round(float(r.sht(P3(r.pt(0, r.R)[0], f(r.pt(0, r.R)[0], r.O[2]), r.O[2]))[1]), 1) for f in (y_haut, y_bas)])
    print("arbres", arbre(RAIL_I), arbre(RAIL_E), "paliers", np.array(PALIERS), "peau dessous", [round(float(p[1] - y_bas(p[0], p[2])), 2) for p in PALIERS]); print("longueurs des bielles (mm)", [round(float(np.linalg.norm(b - a)) * IN) for a, b in BIELLES], "tours a fond %.1f" % tours(34)); print("verins : longueurs", [[round(float(np.linalg.norm(ecrou(r, d) - pivot(r))) * IN) for d in (0, 10, 34)] for r in (RAIL_I, RAIL_E)])
    print("aileron", AILERON_I, AILERON_E, "au-dessus de la peau", y_bas(200.0, AILERON_I[2]), "; levre a", float(AILERON_H(201.6)), float(AILERON_H(239)), "; bas", float(AILERON_B1(201.6)), float(AILERON_B1(239)))
    print("essieu detendu", ESSIEU, "bas du fut", Y_BAS_FUT, "haut", Y_HAUT_FUT, "extrados", y_haut(X_JAMBE, A_JAMBE)); print("roue rentree", applique(tourne_jambe(ANGLE_TRAIN), ESSIEU), "bielle de porte", BIELLE_FUT0, "longueur %.2f" % L_BIELLE, "porte", [round(angle_porte(t), 1) for t in np.linspace(0, ANGLE_TRAIN, 11)])
    print("verin du train : longueurs", [round(float(np.linalg.norm(applique(tourne_jambe(t), VERIN_TIGE0) - VERIN_FIXE)), 2) for t in np.linspace(0, ANGLE_TRAIN, 6)]); print("compas : sommet au repos", COMPAS_S0, "; pose", _coude(COMPAS_H0, COMPAS_B0 + P3(0, COURSE_POSE, 0), L_COMPAS, (0, 0, 1)))
    e = dict(volet=0, aileron=0, tab=0, train=0, amorti=0, roue=0); print("repos : ecart a l'identite", max(float(np.abs(m - np.eye(4)).max()) for m in etat(e).values()))
