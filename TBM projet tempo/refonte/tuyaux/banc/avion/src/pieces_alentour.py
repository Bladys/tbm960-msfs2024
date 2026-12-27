# -*- coding: utf-8 -*-
"""Entourage du moteur du TBM 960, d'apres la video de visite avant vol (cote gauche) et le PIM.
Les positions viennent de la video : elles sont approchees a 1 ou 2 pouces. Les pieces du cote droit, que la video ne montre pas, sont estimees."""
import math
import numpy as np
from geo import *
from formes import *
import cotes_moteur as K
from pieces_bati import BLANC, S_ARCEAU, R_ARCEAU, R_TUBE, R_BRAS, R_TRESSE, E_FIXATION, V, droite, _struts, _au, _contour_arceau, _arc, _sur_bras, _tresse_bras, _coupe_axe, _lien_commun, bati_moteur, rubans_bati      # le bati-moteur est dans pieces_bati.py
import cotes_train as KT                             # volumes du train avant : pattes de la jambe, ouverture de la cloison


PASSAGES = ((7.33, 14.68, .38, "g"), (8.60, 14.10, .345, "g"), (8.30, 13.55, .135, "c"), (11.62, 13.12, .09, "r"), (12.35, 13.05, .12, "c"), (13.66, 13.23, .41, "g"), (14.45, 12.90, .25, "c"), (14.72, 11.95, .33, "g"), (15.55, 12.30, .40, "g"),
            (17.15, 10.38, .40, "g"), (17.95, 11.28, .13, "c"), (18.30, 10.70, .17, "c"), (17.48, 11.08, .15, "c"), (17.20, 9.30, .14, "c"), (-17.60, 9.20, .14, "c"), (15.0, 6.45, .76, "r"), (2.68, 13.60, .20, "c"), (2.68, 13.05, .20, "c"),
            (-2.10, 12.0, .43, "g"), (-3.40, 12.0, .43, "g"), (-13.50, 6.0, .32, "r"), (-9.60, 7.20, .42, "r"), (-6.20, -8.60, .46, "g"), (10.70, -7.60, .19, "c"), (8.55, -8.45, .175, "c"), (-8.70, -8.45, .13, "c"),
            (19.30, -11.90, .43, "g"), (17.98, -12.22, .15, "c"), (17.80, -12.54, .15, "c"), (16.40, -13.50, .50, "r"))


def rivet(d=.10, fin="visserie"):
    return revolution([(0, d), (.35 * d, .85 * d), (.6 * d, 0)], 7, fin, seuil=70)


def loft(sections, fin, bouts=(False, False), lg=9.5):
    """Surface reliant des contours 3D de meme nombre de points ; ilots UV decoupes tous les lg pouces."""
    S = [np.asarray(q, float) for q in sections]; n = len(S[0]); P = np.vstack(S); F, UV = [], []; per = [np.r_[0, np.cumsum(np.linalg.norm(np.roll(q, -1, 0) - q, axis=1))] for q in S]
    larg = max(p[-1] for p in per); nb = max(1, math.ceil(larg / 14.0)); v0, bl = 0.0, 0
    for i in range(len(S) - 1):
        h = float(np.linalg.norm(S[i + 1] - S[i], axis=1).mean())
        if v0 + h > lg and v0:
            v0 = 0.0; bl += 1
        for j in range(n):
            k = (j + 1) % n; F.append((i * n + j, i * n + k, (i + 1) * n + k, (i + 1) * n + j)); c = min(nb - 1, j * nb // n); o = 40.0 * c + 700.0 * bl
            UV.append([(per[i][j] + o, v0), (per[i][j + 1] + o, v0), (per[i + 1][j + 1] + o, v0 + h), (per[i + 1][j] + o, v0 + h)])
        v0 += h
    p = Piece().ajoute(P, F, UV, fin)
    for q, i, sens in ((bouts[0], 0, -1), (bouts[1], len(S) - 1, 1)):
        if q:
            idx = [i * n + j for j in range(n)]; idx = idx if sens > 0 else idx[::-1]; p.f.append(tuple(idx)); c = S[i].mean(0); a = norme(S[i][1] - S[i][0]); b = norme(np.cross(np.cross(a, S[i][n // 3] - S[i][0]), a))
            p.uv.append([(float((P[t] - c) @ a) + 9000 + 60 * sens, float((P[t] - c) @ b)) for t in idx]); p.m.append(fin if q is True else q)
    return p


# Cote gauche releve en trois dimensions sur neuf images de la video de visite avant vol, cameras calees sur les cotes du capot : positions a 0,3 in pres en general, 0,8 in dans la profondeur.
AXE_ALT = (12.84, 5.37)                            # alternateur de secours : cercles du carter et du stator ajustes sur les vues 877 et 892 [F], ecart 3 a 7 px (50 px avant)
AXE_CLIM = (7.2, 10.15)                            # compresseur de climatisation
S_COURROIES = (61.05, 59.95)                       # plans des courroies : compresseur ; alternateur, juste derriere le boitier d'accessoires ; la large, recalee sur les vues 865 et 872 [F]
AXE_DEM = (4.4, 2.1)                               # demarreur-generateur et ses deux poulies
R_PLENUM = 12.1
C1 = V(15.59, 5.36, 35.41); D1 = norme((.36, -.862, .356)); N1 = norme((.666, -.006, -.746)); X1 = norme((.389, -.851, .354))      # vanne carree : point et sens de l'axe du tube, normale a la face visible, petit cote de la plaque ; [V] ajustes ensemble sur sept vues (846, 854, 865, 873, 874, 877, 906), ecart moyen 0,09 in
C2 = V(18.41, 2.42, 49.67); Z2 = norme((.2735, .2360, -.9325)); X2 = norme((-.97, -.03, -.24))                            # vanne horizontale : croisement avec l'axe vertical, sens de l'air, cote moteur ; [V] meme ajustement
CLOISON_TUBES = ((15.0, 6.45, 1.05), (15.55, 12.3, .78), (17.15, 10.38, .60), (7.33, 14.68, .46), (8.60, 14.10, .44), (13.66, 13.23, .48), (14.72, 11.95, .50), (18.3, 10.7, .42), (17.2, 9.3, .40), (-17.6, 9.2, .40), (-3.4, 12.0, .52), (-2.1, 12.0, .52),
                 (-6.2, -8.6, .65), (10.7, -7.6, .40), (-13.5, 6.0, .5), (-9.6, 7.2, .6), (19.3, -11.9, .72), (18.0, -12.4, .62), (16.4, -13.5, .72))                      # traversees de la cloison (x, y, rayon)


def _q1():
    """Repere de la vanne carree : x suivant le petit cote de la plaque, y le long du boitier vers l'arriere, z vers l'observateur."""
    return repere(C1, N1, X1)


def _cable_vanne_carree():
    """Depart et sens du cable de la vanne carree : base sur la plaque en (-0,64 ; 2,55), corps qui part de la plaque et se couche vers le boitier de l'actionneur [V] (873, 874, 906 triangulees)."""
    return _q1() @ tra(-.64, 2.55, 1.63), np.array([0, 0, .42]), norme((-.66, .26, .70))


def _q2():
    """Repere de la vanne horizontale : x vers le moteur, y vers le haut, z vers l'arriere."""
    return repere(C2, Z2, X2)


def _l(M, *p):
    return (M @ np.array([*p, 1.0]))[:3]


def _d(M, *v):
    return norme(M[:3, :3] @ np.array(v, float))


def rayon_plenum(s):
    return float(np.interp(s, [30.5, 37.7, 49.3], [9.1, 12.2, R_PLENUM]))


def plenum():
    """Caisson d'air du moteur : levre souple, cone avant, deux viroles et leur joint affleurant, face arriere plane, raccordement inferieur au conduit d'admission."""
    f = "plenum_beige"; KW = dict(souder=0); R = R_PLENUM
    # [V] profil mesure sur 865, 872, 873 et 906 (2 a 3 pixels) : cone de s 30,5 (R 9,1) a s 37,7 (R 12,2), viroles jusqu'a s 49,3 (R 12,1), face arriere plane jusqu'a s 50,4 (R 9,1)
    ext = [(30.50, 9.02), (30.50, 9.10), (37.50, 12.114), (37.62, 12.165), (37.76, 12.195), (37.92, 12.20), (49.04, R), (49.07, R - .035), (49.11, R - .035), (49.14, R), (49.24, R - .005), (49.33, R - .05), (49.38, R - .13), (50.40, 9.13), (50.40, 9.04)]
    inn = [(50.32, 9.04), (49.31, R - .16), (49.26, R - .10), (49.18, R - .08), (37.92, 12.12), (37.70, 12.09), (37.52, 12.03), (30.58, 9.04)]
    o = objet(rev_s(ext + inn, 96, f, ferme=True, seuil=18), "PLENUM", **KW)
    b = objet(extrusion(rect(14.4, 7.4, .8, 0, 45.5), -14.0, -7.4, fin=f).T(np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, A_S], [0, 0, 0, 1.0]])), "bas", **KW)      # la decoupe du bac s'arrete avant la face arriere
    r = objet(tige(9.0, 13.6, 2.62, 40, f, 0).T(radial(K.E_VANNE, 180)), "droite", **KW)
    e = objet(extrusion([(28.0, 7.05), (36.55, 7.50), (36.80, 7.25), (36.80, -4.9), (36.55, -5.2), (28.0, -5.2)], -14.0, 14.0, fin=f).T(np.array([[0, 0, 1, 0], [0, 1, 0, 0], [-1, 0, 0, A_S], [0, 0, 0, 1.0]])), "flancs", **KW)      # [V] bord superieur de l'echancrure ; [E] son bord bas : passage des fixations du moteur
    t_ = []                                                                                                                    # [E] passages : les deux bras inferieurs et les deux bras du bas frolent la virole
    for c in (1, -1):
        for n_, r0 in (("bas", .90), ("sol", .68)):
            q, u = _au(_struts(c)[n_], 33.6); t_.append(objet(tige(0, 9.4, r0, 18, f, 0).T(repere(q, u)), "bras" + n_ + str(c), **KW))
    booleen(o, [b, r, e] + t_); jette(b, r, e, *t_); nettoie(o, .4)
    # levre avant : bande souple brun-noir evasee, un lisere rouge sombre a chaque bord [V] (s 30,25 R 9,48 ; s 30,50 R 9,09)
    arc = lambda prof, fin, **k: somme([rev_s(prof, n, fin, ang0=a, tour=t, **k) for a, t, n in ((52.5, 75, 20), (216.5, 107, 28))])
    p = arc([(30.62, 9.16), (30.47, 9.085), (30.25, 9.47), (30.21, 9.44), (30.42, 9.01), (30.62, 9.05)], "mastic_noir", seuil=30) + arc([(30.55, 9.16), (30.46, 9.145), (30.42, 9.21), (30.47, 9.24), (30.55, 9.19)], "rouge_brique") + arc([(30.30, 9.43), (30.24, 9.52), (30.18, 9.47), (30.20, 9.42)], "rouge_brique")
    # joint central plat, gris-brun, affleurant [V] (s 43,0 a 43,35) ; filet sombre de l'arete arriere ; ni sur la bouche du bac, ni sur la sortie de droite
    for a, t, n in ((-53, 220.5, 60), (192.5, 41, 11)):
        p = p + rev_s([(42.99, 12.13), (43.00, 12.168), (43.34, 12.166), (43.35, 12.13)], n, "soute_kaki", ang0=a, tour=t, seuil=60)
    p = p + rev_s([(49.055, R - .070), (49.055, R - .026), (49.125, R - .026), (49.125, R - .070)], 48, "mastic_noir", ang0=-53, tour=286)
    # raccord inferieur (tole), jonctions, rivets ; derriere la face arriere du plenum, une tole ferme le dessus du bac [E]
    Q = np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, A_S], [0, 0, 0, 1.0]]); g = rect(14.5, 10.7, .85, 0, 47.1); h = rect(14.32, 10.52, .78, 0, 47.1)
    p = p + extrusion(_en_u(g, h, 42.0), -13.9, -9.3, fin=f).T(Q) + extrusion(_en_u(rect(15.20, 11.40, 1.0, 0, 47.1), rect(14.44, 10.64, .80, 0, 47.1), 42.42), -13.47, -13.34, fin=f).T(Q)
    p = p + bloc(adouci([(-7.25, 49.4), (7.25, 49.4), (7.25, 52.45), (-7.25, 52.45)], [0, 0, .85, .85]), -9.36, -9.28, .02, f).T(Q)
    p = p + somme([rivet(.11).T(repere(ps(x, -13.34, 47.1 + y), (0, 1, 0))) for x, y in [(sx * 7.42, y) for sx in (-1, 1) for y in np.linspace(-4.1, 4.7, 8)] + [(x, 5.52) for x in np.linspace(-6.4, 6.4, 8)]])
    # vis laiton du cone [V] (9,05 ; 8,0 ; s 37,5)
    p = p + (revolution([(-.05, .20), (.03, .20), (.04, .15)], 14, "cadmium_jaune") + bombee(.13, "cadmium_jaune").T(tra(0, 0, .03))).T(radial(37.31, 41.5, 12.11) @ rot("Y", 23))
    # sortie de la vanne de decharge du compresseur, cote droit
    M = radial(K.E_VANNE, 180)
    H = lambda a, r, h: _l(M, r * math.cos(a), r * math.sin(a), math.sqrt((R + h) ** 2 - (r * math.sin(a)) ** 2)); T = np.linspace(0, 2 * math.pi, 37)[:-1]      # joue soudee qui suit la virole ; le tube s'arrete a fleur : le bras inferieur droit passe devant
    p = p + revolution([(9.05, 2.40), (11.80, 2.40), (11.80, 2.52), (9.05, 2.52)], 40, f, ferme=True).T(M) + revolution([(11.72, 2.37), (11.72, 2.54), (11.90, 2.54), (11.92, 2.52), (11.92, 2.37)], 40, "gaine_noire", ferme=True).T(M)
    p = p + loft([[H(a, r, h) for a in T] for r, h in ((2.50, -.10), (2.50, .035), (2.54, .055), (2.98, .055), (3.02, .035), (3.02, -.10), (2.50, -.10))], f)
    p = p + somme([boite((-2.38, 2.38), (y - .04, y + .04), (11.35, 11.75), f).T(M) for y in (-1.4, -.7, 0, .7, 1.4)])
    return o, p + _bride_haute() + _face_arriere_plenum()


def _bride_haute():
    """Bride du tube haut : tole mince a lobe rond et patte droite, cordon rouge au bord et autour du tube, sur un bossage embouti de la virole."""
    f = "plenum_beige"; M = bride_prelevement(); r_ = "silicone_rouge"
    # [V] contour releve dans le plan de la bride sur 865, 872 et 906 (ecart 0,2 in) ; le cote avant du lobe, sous le tube, est deduit
    c = adouci([(-1.60, -2.18), (.60, -2.0), (.80, -1.62), (.76, -1.02), (.93, -.30), (.98, .50), (.80, 1.42), (.35, 2.20), (-.25, 2.75), (-.95, 2.85), (-1.65, 2.40), (-2.12, 1.50), (-2.27, .45), (-2.12, -.55), (-1.88, -1.25), (-1.82, -1.95)], .22, 30)
    R = 12.2; h = 12.36; V_ = lambda C, z: np.array([_l(M, x, y, z) for x, y in C]); pied = []
    for d, k in ((.16, .0), (.30, .08), (.60, .30), (1.0, .60), (1.5, .86), (2.1, 1.0)):                                     # bossage : il part du bord de la bride et rejoint la virole ; [V] silhouette a R 12,6-12,9 de s 39,7 a 41,2 sur 872 et 906
        pied.append(np.array([_l(M, x, y, -.12 + k * (math.sqrt(max(R * R - (y + 1.9) ** 2, 1)) - .04 - (h - .12))) for x, y in [(min(x, .84 if d < .5 else .86), y) for x, y in rentre(c, -d)]]))      # il s'arrete devant le joint central
    p = loft(pied, f) + bloc(rentre(c, -.18), -.20, -.11, .03, f).T(M)
    p = p + bloc(rentre(c, -.10), -.13, -.02, .035, r_).T(M) + bloc(c, -.05, .03, .02, f).T(M) + aux(revolution([(0, .17), (.02, .17), (.03, .13)], 12, "cadmium_jaune") + bombee(.12, "cadmium_jaune").T(tra(0, 0, .02)), [(-1.45, -1.72), (.42, -1.55)], .03).T(M) + aux(rivet(.09), [(-1.24, 2.20), (.0, 2.12), (.60, 1.02), (.62, -.28)], .03).T(M)
    a = math.radians(46.6); E_ = [_l(M, -.72 + 1.50 * math.cos(t) * math.cos(a) - .90 * math.sin(t) * math.sin(a), .38 + 1.50 * math.cos(t) * math.sin(a) + .90 * math.sin(t) * math.cos(a), .05) for t in np.linspace(0, 2 * math.pi, 33)[:-1]]
    E_ = np.array(E_ + E_[:2]); return p + balaye(E_, .20, 8, r_, bouts=False) + balaye(np.array([_l(M, x, y, .05) for x, y in ((.05, -.45), (.42, -.72), (.80, -1.05))]), .07, 6, r_)


def _face_arriere_plenum():
    """Quincaillerie de la face arriere [V] : boulon brun, patte en Z a deux rivets, raccord freine au fil, petit boulon, joint rose en marche."""
    f = "plenum_beige"; k = (50.40 - 49.38) / (R_PLENUM - .13 - 9.13); s = lambda x, y: 49.38 + (R_PLENUM - .13 - math.hypot(x, y)) * k                    # station de la face au droit de (x, y)
    def pose_(x, y, dz=0.0):
        r = math.hypot(x, y); n = norme((k * x / r, k * y / r, -1.0)); return repere(V(x, y, s(x, y)) + n * dz, n, (x, y, 0))
    p = (revolution([(0, .36), (.035, .36), (.05, .34), (.05, .2)], 22, "bronze") + ecrou(.27, .17, tige_=0, fin="bronze").T(tra(0, 0, .04))).T(pose_(.75, 11.65))
    # patte en Z : aile rivetee sur la face, pli, languette qui remonte derriere l'arete de la virole
    M = pose_(-.60, 11.70); X = repere(M[:3, 3], M[:3, 2], (-1, -.08, 0))                                                    # x vers la droite de l'avion, y vers le haut, z vers l'arriere
    p = p + bloc(rect(1.60, .46, .06), 0, .055, .015, f).T(X) + boite((-.80, -.745), (-.23, .23), (0, .40), f, .012).T(X) + bloc(rect(.42, 1.10, .08, -.985, .32), .35, .405, .015, f).T(X) + aux(rivet(.12), [(-.55, .06), (.58, -.06)], .055).T(X)
    # raccord : embase en laiton sur la face, corps en acier couche le long du bord, au large du voyant d'huile, fil frein vers le petit boulon
    M = pose_(7.41, 6.63); o = _l(M, 0, 0, .34); d = norme((-.80, .34, -.34)); X = repere(o, d, (0, 1, 0)); N = pose_(7.96, 6.11)
    p = p + (revolution([(0, .33), (.05, .33), (.06, .25)], 20, "cadmium_jaune") + six_pans(.48, .46, fin="cadmium_jaune", z0=.05, deux_faces=True)).T(M) + (revolution([(-.05, .19), (.26, .19), (.27, .15)], 14, "cadmium_jaune", seuil=40) + six_pans(.40, .52, fin="acier_usine", z0=.26, deux_faces=True) + revolution([(.77, .15), (.84, .15), (.84, .21), (.92, .21), (.92, .15)], 14, "acier_usine", seuil=40) + six_pans(.54, .28, fin="acier_usine", z0=.90, deux_faces=True) + revolution([(1.17, .20), (1.24, .20), (1.26, .14), (1.26, 0)], 14, "acier_usine", seuil=40)).T(X)
    q = _l(X, 0, .21, .52); w = _l(N, 0, .15, .10); p = p + ecrou(.17, tige_=.08, fin="bronze").T(N) + balaye(souple([q, (q + w) / 2 + np.array([.08, -.05, -.22]), w], .15), .016, 5, "visserie")
    # joint rose du bord interieur, avec sa marche au-dessus du voyant [V] (5,38 ; 7,34 ; s 50,4)
    for a0, a1, r in ((56.0, 128.0, 9.13), (-62.0, 53.2, 9.33)):
        T = np.radians(np.linspace(a0, a1, max(4, round((a1 - a0) / 5)))); p = p + balaye(np.array([V(r * math.cos(t), r * math.sin(t), 50.40 - (r - 9.13) * k + .01) for t in T]), .065, 7, "manchon_rose")
    t0, t1 = math.radians(53.2), math.radians(56.0); return p + balaye(np.array([V(9.33 * math.cos(t0), 9.33 * math.sin(t0), 50.35), V(9.13 * math.cos(t1), 9.13 * math.sin(t1), 50.41)]), .065, 7, "manchon_rose")


def bride_prelevement():
    """Plan de la bride du tube haut, tangent a la virole a 53,8 degres : x vers l'arriere, y vers le haut du moteur, z vers l'exterieur ; h = 12,36."""
    return repere(V(5.761, 11.098, 42.0), (.5902, .8073, 0), (0, 0, -1))


# ================================================================== circuit de prelevement d'air (cote gauche)
def _bas(s):
    """Axe de la ligne basse entre le premier collier et le manchon noir."""
    a, b = V(19.78, -3.45, 37.4), V(20.2, -6.60, 47.2); return a + (b - a) * (s - 37.4) / 9.8


def _ligne_basse(t):
    """Point de la ligne basse a la distance t (pouces) du depart du manchon coulissant, vers l'avant."""
    a, b = _bas(47.2), _bas(37.4); return a + norme(b - a) * t


def _coque(P, prof, n=32, fin="inox_tube", ang=8.0, lmax=7.0, lg=10.0, relief=None, x0=None, vers=None, tours=None):
    """Conduite FERMEE le long de la courbe fine P ; prof : [(abscisse, rayon[, finition a partir d'ici])], abscisse negative = depuis la fin, deux points a la meme abscisse = marche droite.
    Une section de plus tous les ang degres dans les coudes ; relief(d, a, U) : ecart de rayon a l'abscisse d pour les angles a (directions U). vers : direction de l'angle 0 (l'oeil) ; tours : angles des cotes, serres du cote de l'oeil."""
    ang = 1.25 * ang; P = np.asarray(P, float); L = longueur(P); tot = L[-1]; T = np.gradient(P, L, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; tourne = np.r_[0, np.cumsum(np.degrees(np.arccos(np.clip((T[1:] * T[:-1]).sum(1), -1, 1))))]; C = tourne + 1e-3 * L
    q, f = [], fin
    for e in prof:
        f = e[2] if len(e) > 2 else f; d = e[0] if math.copysign(1, e[0]) > 0 else tot + e[0]; q.append((min(max(d, 0.0), tot), float(e[1]), f))
    R = []
    for (a, ra, fa), (b, rb, _) in zip(q, q[1:]):
        R.append((a, ra, fa)); ca, cb = np.interp([a, b], L, C); k = max(1, math.ceil(max((cb - ca) / ang, (b - a) / lmax) - 1e-3))
        R += [(d, ra + (rb - ra) * (d - a) / max(b - a, 1e-9), fa) for d in np.interp(ca + (cb - ca) * np.arange(1, k) / k, C, L)]
    R.append(q[-1]); m = len(R); n = 26 if n == 32 else 22 if n == 24 else n; a = 2 * math.pi * np.arange(n) / n if tours is None else np.asarray(tours, float); n = len(a); V_, F, UV, M = [], [], [], []; t0 = T[0]; x = np.asarray(x0 if x0 is not None else ((0, 1.0, 0) if abs(t0[1]) < .9 else (1.0, 0, 0)), float); u = 2 * math.pi * max(r for _, r, _ in R) * np.r_[a, a[0] + 2 * math.pi] / (2 * math.pi); v = 0.0; bl = 0
    for d, r, _ in R:
        c = np.array([np.interp(d, L, P[:, i]) for i in range(3)]); t = norme([np.interp(d, L, T[:, i]) for i in range(3)]); x = x if vers is None else np.asarray(vers, float); x = norme(x - (x @ t) * t); y = np.cross(t, x); U = np.cos(a)[:, None] * x + np.sin(a)[:, None] * y; V_.append(c + (r + (relief(d, a, U) if relief else 0 * a))[:, None] * U)
    for i in range(m - 1):
        h = math.hypot(R[i + 1][0] - R[i][0], R[i + 1][1] - R[i][1])
        if v + h > lg and v: v = 0.0; bl += 1
        for j in range(n):
            k = (j + 1) % n; F.append((i * n + j, i * n + k, (i + 1) * n + k, (i + 1) * n + j)); UV.append([(u[j] + 100 * bl, v), (u[j + 1] + 100 * bl, v), (u[j + 1] + 100 * bl, v + h), (u[j] + 100 * bl, v + h)]); M.append(R[i][2])
        v += h
    for i, sens in ((0, -1), (m - 1, 1)):
        o = [i * n + j for j in range(n)][::sens]; F.append(tuple(o)); UV.append([(9000 + 50 * sens + R[i][1] * math.cos(a[g % n]), R[i][1] * math.sin(a[g % n])) for g in o]); M.append(R[i][2])
    return Piece().ajoute(np.vstack(V_), F, UV, M)


def _tour(p, d, prof, n=32, fin="inox_tube", seuil=35, x=None):
    """Piece de revolution FERMEE sur l'axe (p, d) ; prof : [(abscisse, rayon[, finition jusqu'au point suivant])], vers l'avant de d puis retour eventuel par l'interieur ; les bouts sont fermes jusqu'a l'axe."""
    q, f, fins = [(prof[0][0], 0.0)], fin, [prof[0][2] if len(prof[0]) > 2 else fin]
    for e in prof:
        f = e[2] if len(e) > 2 else f; q.append((e[0], e[1])); fins.append(f)
    q.append((prof[-1][0], 0.0)); return revolution(q, 26 if n == 32 else n, fin, fins=fins, seuil=seuil).T(repere(p, d, x))


def _soudure(d, r, l=.20, h=.016, fin="inox_tube"):
    """Soudure orbitale : petit cordon bombe, teinte doree sur l de part et d'autre ; a inserer dans un profil."""
    return [(d - l, r, "inox_soudure"), (d - .035, r), (d, r + h), (d + .035, r), (d + l, r, fin)]


def _rotule_haute():
    """Rotule sous la vanne carree : col a deux filets, epaule, coquille a huit plis doux sur sa moitie basse, levre roulee."""
    P = droite(C1 + D1 * 1.10, C1 + D1 * 4.17, .1); z = lambda t: t - 1.10
    pli = lambda d, a, _: -.060 * np.clip(np.cos(8 * a), 0, 1) ** 1.5 * float(np.interp(d + 1.10, (2.95, 3.40, 3.72, 3.90, 3.95), (0, .55, 1.0, .75, 0)))
    return _coque(P, [(z(1.10), .80), (z(1.46), .80), (z(1.49), .77), (z(1.97), .765), (z(1.98), .735), (z(2.02), .735), (z(2.03), .78), (z(2.41), .78), (z(2.42), .755), (z(2.46), .76), (z(2.48), .93), (z(2.56), 1.04), (z(2.75), 1.11), (z(3.00), 1.155), (z(3.25), 1.185), (z(3.50), 1.16), (z(3.72), 1.08), (z(3.91), .955), (z(3.94), .92), (z(3.96), .965), (z(4.02), .985), (z(4.12), .98), (z(4.17), .94)], 32, relief=pli)


def _collier_v(p, d, R, l, x, bout=1.6, dec=0.0, h=.21, xb=None, b=None, fin="inox_poli", trous=(), n=6, k=.115, ec=.31, jeu=.11):
    """Collier en V [V] (906, 874) : bague a deux flancs, bande plate dont les bouts replies forment quatre petites boucles creuses, vis en T entre les boucles, ecrou long, rondelle, filet couvert de vernis de blocage rose.
    R : rayon de la bande ; x : de l'axe vers la vis ; la vis part vers d ^ x, son bout est a bout pouces du milieu des boucles, lui-meme decale de dec le long de la vis ; ec : longueur de l'ecrou, jeu : tige nue avant lui ; trous : trous de la patte basse, en pouces depuis la bague."""
    b = b or .5 * l; bb = .46 * l; e = .045; xb = xb or R + k + .045
    q = revolution([(-l / 2, R - .20), (-l / 2, R - .045), (-b - .02, R - .012), (b + .02, R - .012), (l / 2, R - .045), (l / 2, R - .20)] if b < .44 * l else [(-l / 2 - .03, R - .20), (-l / 2 - .03, R - .07), (-l / 2, R - .012), (l / 2, R - .012), (l / 2 + .03, R - .07), (l / 2 + .03, R - .20)], 24, fin, ferme=True, seuil=20); u = lambda r, a: np.array((r * math.cos(a), r * math.sin(a)))
    for s in (1, -1):
        c = np.array((xb, dec + s * h)); g = math.hypot(*c); al = math.atan2(c[1], c[0]) + s * math.acos(min((R + e + k - .015) / g, 1.0)); w = u(1, al); m = c - (k - .015) * w; A = np.linspace(s * math.pi, al, 5 + int(abs(s * math.pi - al) > 2.6)); K = [u(R + e, a) for a in A] + [m, m - e * w] + [u(R - .014, a) for a in A[::-1]]
        q = q + extrusion([tuple(v) for v in (K if s < 0 else K[::-1])], -b, b, [], fin); bl = [(-bb * .30, 0), (-bb * .30, k), (-bb, k), (-bb, .55 * k), (-bb + .07, .5 * k), (-bb + .07, 0)]
        q = q + revolution([(-z, r) for z, r in bl], n, fin, seuil=50).T(tra(c[0], c[1], 0)) + revolution(bl[::-1], n, fin, seuil=50).T(tra(c[0], c[1], 0)); tg = norme(m - (R + e) * w)
        for t_ in (trous if s < 0 else ()):
            o = (R + e + .002) * w + t_ * tg; O = repere((*o, 0), (*w, 0), (*tg, 0)); E_ = enveloppe([(-.05, 0, .055), (.05, 0, .055)], 8); q = q + extrusion(E_[::2], -.02, .003, [], "interieur_noir").T(O)
    y0 = dec + h + jeu; f = dec + bout; nu = revolution([(dec - h - .22, 0), (dec - h - .22, .13), (dec - h - .09, .13), (dec - h - .09, .07), (y0, .07), (y0, .16), (y0 + ec, .16), (y0 + .01 + ec, .195), (y0 + .08 + ec, .195), (y0 + .09 + ec, .15), (y0 + .09 + ec, 0)], n + 2, fin, seuil=40); v = y0 + ec + .08; m = max(v + .06, min(v + .28, f - .36))
    nu = nu + revolution([(v, 0), (v, .155), (m, .145), (m + .08, .11), (max(f - .20, m + .10), .105), (max(f - .17, m + .12), .07)], n, "vernis_rose", seuil=50) + revolution([(f - .22, 0), (f - .22, .072), (f - .03, .068), (f, .05), (f, 0)], n, fin, seuil=40)
    return (q + nu.T(repere((xb, 0, 0), (0, 1, 0)))).T(repere(p, d, x))


def tubes_prelevement():
    """Air preleve sur le moteur [V] : tube haut, rotule, tube en U, rotule, soufflet, vanne, bulbe et venturi, gros tube, branche verticale, ligne basse.  Toutes les coques sont fermees."""
    i, w = "inox_tube", "inox_soudure"; Q = _q2(); L = lambda *p: _l(Q, *p); S = lambda *P: souple(P, .12); y = Q[:3, 1]
    # sortie P2.5 du moteur, tube superieur jusqu'au collier de la vanne carree, col de la vanne
    p = _coque(S(V(4.48, 11.04, 41.9), V(5.37, 11.33, 41.39), V(7.35, 11.02, 40.05), V(9.66, 10.50, 38.49), V(11.35, 10.17, 37.5), V(12.80, 9.76, 36.9), V(13.58, 9.40, 36.70), V(14.06, 8.91, 36.69), C1 - D1 * 3.6, C1 - D1 * 2.87), [(0, .69)] + _soudure(-.75, .69, .16) + [(-.44, .69), (-.38, .73), (-.35, .84), (-.0, .84)], 32, ang=10)
    p = p + _tour(C1, D1, [(-2.86, .86), (-2.53, .86), (-2.48, .79), (-2.44, .78), (-2.40, .845), (-2.13, .86), (-2.07, .83), (-1.60, .83)], 32)
    # rotule sous la vanne carree : col a deux filets, epaule, coquille a douze plis, levre roulee ; elle penche de 5 degres sur l'axe de la vanne
    p = p + _rotule_haute()
    # tube en U, une soudure au milieu du bras droit
    P = S(C1 + D1 * 3.6, C1 + D1 * 4.3, V(17.63, .43, 33.78), V(17.76, -.39, 34.06), V(17.60, -1.25, 34.80), V(17.33, -1.58, 35.52), V(16.98, -1.51, 36.33), V(16.45, -.87, 38.0), V(15.97, -.15, 39.62), L(0, 0, -9.3), L(0, 0, -8.5))
    p = p + _coque(P, [(0, .69)] + _soudure(7.75, .69) + [(-1.05, .69, w), (-.0, .69)], 32, ang=7.5)
    # rotule devant la vanne horizontale : boule, levre, fourreau, trois levres, anneau clair, tube
    p = p + _tour(C2, Z2, [(-9.85, .665, w), (-9.72, .74), (-9.61, .81, i), (-9.42, .98), (-9.16, 1.13), (-8.86, 1.225), (-8.54, 1.25), (-8.01, 1.245), (-7.60, 1.21), (-7.28, 1.155), (-7.26, 1.185), (-7.19, 1.195), (-7.13, 1.185), (-7.11, 1.14), (-7.17, 1.10)], 32, seuil=50)
    p = p + _tour(C2, Z2, [(-7.26, 1.06), (-7.02, 1.06), (-7.00, 1.10), (-5.79, 1.10), (-5.72, 1.14), (-5.60, 1.14), (-5.57, 1.08), (-5.50, 1.08), (-5.47, 1.13), (-5.37, 1.13), (-5.33, 1.075), (-5.26, 1.075), (-5.23, 1.115), (-5.15, 1.115), (-5.13, 1.07), (-5.11, 1.125), (-4.96, 1.125), (-4.92, 1.07), (-3.30, 1.07, w), (-2.62, 1.07)], 32, seuil=25)
    # bulbe et venturi, depuis la bride de la vanne jusqu'au gros collier en V
    p = p + _tour(C2, Z2, [(.86, 1.15, w), (.98, 1.185, i), (1.12, 1.215), (1.32, 1.235), (1.55, 1.225), (1.88, 1.165), (2.14, 1.085), (2.48, .965), (2.86, .82), (3.28, .68), (3.70, .60), (4.30, .568), (5.55, .575), (6.65, .63), (7.29, .685), (7.88, .745), (8.31, .79, w), (8.66, .82), (8.72, .99), (9.10, .99)], 32, seuil=60)
    # gros tube : talon a deux marches, soudure, coude vers la cloison, coupelle emboutie
    G = S(L(0, 0, 9.20), L(0, 0, 10.0), V(21.24, 4.89, 59.76), V(21.16, 5.17, 60.74), V(20.40, 5.43, 62.29), V(19.0, 5.56, 63.45), V(17.6, 5.57, 63.86), V(16.6, 5.62, 63.95))
    p = p + _coque(G, [(0, .99), (.72, .99), (.73, 1.04), (.80, 1.04), (.82, .93), (.87, .855), (.94, .82)] + _soudure(1.11, .82, .16) + [(-.80, .82, w), (-.0, .82)], 32, ang=9)
    p = p + _tour(V(16.75, 5.62, 63.92), (-1, 0, -.09), [(-1.20, .72), (-1.15, .80), (-1.05, .84), (-.92, .84), (-.62, 1.16), (-.55, 1.30), (-.48, 1.34), (.06, 1.34), (.16, 1.27), (.22, 1.10), (.42, .84), (.60, .78)], 28)
    p = p + _coque(S(V(16.45, 5.62, 63.95), V(15.85, 5.75, 64.35), V(15.25, 6.05, 65.6), V(15.0, 6.35, 67.4), V(15.0, 6.45, 70.9)), [(0, .76), (-.0, .76)], 20, ang=13)
    # derivation verticale : bague, col dore, puis coude vers la ligne basse
    p = p + _tour(C2, -y, [(1.80, .43), (2.32, .43), (2.38, .57), (2.74, .57)], 24) + _tour(C2, -y, [(2.80, .57), (3.12, .57), (3.19, .46, w), (3.36, .445), (3.39, .47), (3.46, .47), (3.49, .445), (3.74, .445), (3.78, .49), (3.98, .49)], 24)
    p = p + _coque(S(L(0, -4.85, 0), L(0, -5.25, 0), V(19.25, -3.37, 51.19), V(19.46, -3.95, 51.20), V(19.66, -4.52, 51.08), V(19.83, -5.05, 50.81), V(19.97, -5.52, 50.44), V(20.10, -5.98, 50.04), V(20.24, -6.44, 49.64), V(20.36, -6.86, 49.21), V(20.41, -7.06, 48.63), V(20.38, -7.0, 48.02), V(20.30, -6.77, 47.45), _bas(47.0), _bas(46.3)), [(0, .50), (.45, .50), (-1.05, .50, w), (-.0, .50)], 24, ang=8)
    # ligne basse, de la rotule a barillet jusqu'a la prise du moteur : 24 cotes jusque derriere le tube en U, 16 au-dela (cache)
    F_ = S(_ligne_basse(6.62), _ligne_basse(7.4), V(19.79, -4.06, 38.62), V(19.28, -3.90, 37.50), V(18.76, -3.64, 36.35), V(18.35, -2.92, 35.41), V(17.96, -1.97, 34.93), V(17.20, -.82, 34.95), V(16.45, .02, 34.62), V(15.41, .62, 34.10), V(14.16, .78, 33.45), V(12.7, .95, 31.2), V(11.75, 1.40, 28.8), V(10.5, 1.90, 27.0), V(9.0, 2.2, 26.2)); k = int(np.argmin(np.linalg.norm(F_ - V(14.6, .76, 33.7), axis=1)))
    p = p + _coque(F_[:k + 1], [(0, .62), (.40, .62), (.44, .52, w), (.72, .50, i), (-.0, .50)], 24, ang=10) + _coque(F_[k - 1:], [(0, .50), (-.0, .50)], 14, ang=15)
    P = S(V(15.0, .70, 33.88), V(14.16, .78, 33.45), V(12.9, .94, 32.2), V(11.9, 1.25, 31.1)); p = p + _coque(P, [(0, .52), (0, .64), (.04, .68), (-.04, .68), (-.0, .64), (-.0, .52)], 16, "gaine_noire", ang=14)
    for t in (.35, float(longueur(P)[-1]) - .35): p = p + _tour(*au_long(P, t), [(-.15, .69), (-.15, .715), (.15, .715), (.15, .69)], 16, "inox_poli") + bloc(rect(.40, .26, .04), 0, .16, .03, "inox_poli", bas=.0).T(repere(au_long(P, t)[0] + np.array((0, .69, 0)), (0, 1, 0)))
    d = norme((1, -.30, -.28)); o = V(9.05, 2.2, 26.2)
    return p + _tour(o, d, [(-.05, 1.0), (.12, 1.0), (.14, .98), (.16, .72), (.7, .64), (.8, .52)], 20) + aux(six_pans(.25, .14, fin="inox"), [polaire(.86, 60 * k) for k in range(6)], .14).T(repere(o, d))


def colliers_prelevement():
    """Sept colliers en V, barillet et manchon coulissant de la ligne basse, barillet noir de la branche verticale."""
    Q = _q2(); y = Q[:3, 1]; z = Z2; i, w = "inox_tube", "inox_soudure"; d = norme(_bas(37.4) - _bas(47.2)); o = _ligne_basse(0)
    p = _collier_v(C1 - D1 * 2.87, D1, 1.04, .75, (.88, .44, .17), 1.90, dec=.02, b=.26, ec=.24, jeu=.80) + _collier_v(C1 + D1 * 1.16, D1, 1.0, .68, (.93, .37, -.05), 1.40, dec=.00, b=.24, ec=.24, jeu=.50)
    p = p + _collier_v(C2 + z * -6.37, z, 1.18, 1.28, (.03, .97, .25), 1.42, dec=.31, h=.20, b=.36) + _collier_v(C2 + z * 9.28, -z, 1.19, .94, (.94, .14, .31), 2.02, dec=-.345, h=.205, trous=(.14, .36, .56), n=8, ec=.52)
    p = p + _tour(C2, z, [(9.69, .99), (9.69, 1.14), (9.72, 1.16), (9.88, 1.16), (9.91, 1.14), (9.91, .99)], 32, "inox_poli")
    # branche verticale : collier en V, barillet de metal bruni a bande noire, levre claire
    p = p + _collier_v(C2 - y * 2.775, -y, .88, .83, (.95, 0, -.30), 1.36, dec=.18, h=.245, b=.20, k=.14)
    p = p + _tour(C2, -y, [(3.88, .74), (3.89, .79), (3.93, .81, "acier_sombre"), (4.28, .84), (4.70, .855, "noir_satin"), (4.84, .85), (5.02, .76), (5.12, .69), (5.14, .60), (5.14, .57, i), (5.24, .565), (5.27, .50)], 24, i)
    # ligne basse : manchon coulissant a deux bourrelets, collier, barillet a deux gorges, collier
    p = p + _tour(o, d, [(.18, .51), (.24, .58), (.30, .605), (.36, .605), (.40, .58), (.96, .585), (1.0, .605), (1.05, .605), (1.08, .585), (1.09, .53), (1.16, .53), (1.17, .565), (1.70, .57, w), (1.84, .575), (1.88, .62), (2.34, .62)], 22, i)
    p = p + _collier_v(o + d * 2.50, d, .70, .98, (1, 0, 0), 1.63, dec=-.45, h=.19, xb=.90) + _tour(o, d, [(2.42, .62), (2.86, .62, w), (2.95, .74), (3.76, .83), (3.79, .82), (3.80, .80, i), (3.84, .80), (3.85, .86), (3.89, .875), (4.78, .875), (4.81, .865), (4.82, .83), (4.87, .83), (4.88, .865), (5.05, .86), (5.24, .80, w), (5.36, .70), (5.48, .61), (6.02, .59), (6.08, .62), (6.56, .62)], 24, i)
    return p + _collier_v(o + d * 6.64, d, .70, .98, (1, 0, 0), 1.63, dec=-.55, h=.24, xb=.90)


def _repere_connecteur():
    """Repere du connecteur de l'actionneur : z le long du connecteur (vers l'arriere), y vers le haut ; base au milieu des trois vis mesurees sur la face arriere du boitier [V]."""
    Q = _q2(); return repere(_l(Q, -.02, 5.66, -1.56), _d(Q, .10, -.03, .994), _d(Q, 0, 1, 0))


def _connecteur_actionneur():
    """Connecteur visse directement sur le boitier [V] (892, 880) : bague bleue, corps bronze a pans, bague moletee, anneau poli, serre-cable a deux vis, etiquette, lien bleu, gaine a deux etages ; axe z, face du boitier en z = 0."""
    p = _plein([(-.12, .43), (.05, .43), (.07, .40)], 22, "acier_sombre", 40) + _plein([(.05, .425), (.19, .425)], 24, "nylon_bleu"); c = []
    for k in range(6):                                                                                                        # six meplats, six secteurs canneles
        c += [(.415 * math.cos(math.radians(60 * k + a)), .415 * math.sin(math.radians(60 * k + a))) for a in (-15, 15)] + [((.425 if i % 2 else .402) * math.cos(math.radians(60 * k + 20 + 10 * i)), (.425 if i % 2 else .402) * math.sin(math.radians(60 * k + 20 + 10 * i))) for i in range(3)]
    p = p + bloc(c, .18, .76, .03, "cadmium_jaune") + _plein([(.74, .385), (.87, .385), (.87, .44)], 24, "acier_usine", 30)
    c = [((.485 if i % 2 else .462) * math.cos(math.pi * i / 16), (.485 if i % 2 else .462) * math.sin(math.pi * i / 16)) for i in range(32)]; p = p + bloc(c, .86, 1.20, .025, "acier_usine")
    p = p + revolution([(1.19, 0), (1.19, .455), (1.21, .485), (1.38, .485), (1.42, .455), (1.42, .37), (1.36, .345), (1.24, .28), (1.22, 0)], 18, "inox_poli", seuil=35) + tige(1.1, 2.15, .155, 12, "gaine_noire")
    for s_ in (-1, 1):                                                                                                        # deux machoires et leurs deux vis
        p = p + bloc(_net(adouci([(-.40, .13), (-.17, .13), (-.10, .165), (.10, .165), (.17, .13), (.40, .13), (.40, .27), (.20, .36), (-.20, .36), (-.40, .27)], .03, 60)), 1.46, 1.74, .03, "acier_usine", bas=.03).T(rot("Z", 0 if s_ > 0 else 180))
        p = p + (tige(-.42, .50, .052, 8, "visserie") + _vis_c(.10).T(tra(0, 0, .28))).T(repere((s_ * .29, 0, 1.60), (0, 1, 0)))
    p = p + _plein([(1.90, .205), (2.08, .205)], 14, "cable_blanc") + ligature((0, 0, 2.11), (0, 0, 1), .185, (0, 1, .1), l=.12)
    return p + _plein([(2.08, .15), (2.10, .225), (2.50, .225), (2.55, .195), (2.58, .178), (3.05, .168), (3.10, .15)], 14, "gaine_noire", 45)


def _net(c, e=.03):
    """Contour sans ses points presque confondus : un chanfrein y retournerait des triangles."""
    c = [tuple(q) for q in c]; r = [c[0]]
    for q in c[1:]:
        if math.dist(q, r[-1]) > e: r.append(q)
    return r[:-1] if math.dist(r[0], r[-1]) <= e else r


def _plein(prof, n=24, fin="alu_coule", seuil=35):
    """Piece de revolution FERMEE d'axe Z local ; prof comme pour _tour."""
    q, f, fins = [(prof[0][0], 0.0)], fin, [prof[0][2] if len(prof[0]) > 2 else fin]
    for e in prof:
        f = e[2] if len(e) > 2 else f; q.append((e[0], e[1])); fins.append(f)
    q.append((prof[-1][0], 0.0)); return revolution(q, n if n < 16 else max(14, round(.78 * n)), fin, fins=fins, seuil=seuil)


def _vis_c(d=.15, fin="visserie", n=7):
    """Vis a tete cylindrique, six pans creux, coque fermee legere."""
    return _plein([(0, .84 * d), (.94 * d, .82 * d), (d, .43 * d), (.52 * d, .36 * d)], n, fin, 25)


def _vis_b(d=.12, fin="visserie", n=7):
    """Vis a tete ronde a empreinte, coque fermee legere."""
    return _plein([(0, d), (.20 * d, .98 * d), (.52 * d, .50 * d), (.36 * d, .30 * d)], n, fin, 50)


def _ecrou_f(d=.17, fin="visserie", rondelle=True, n=6, tige_=.36):
    """Ecrou six pans sur rondelle avec son bout de filet, coques fermees, base en z = 0."""
    e = .2 * d if rondelle else 0.0; h = e + .85 * d; p = _plein([(e, .92 * d), (h - .13 * d, .92 * d), (h, .78 * d)], 6, fin, 20) + _plein([(h - .02, .5 * d), (h + (tige_ + .06) * d, .46 * d)], n, fin, 30)
    return p + _plein([(0, 1.14 * d), (e, 1.14 * d)], 10, fin) if rondelle else p


def _collier_ferme(p, d, r, patte=(0, 1, 0), fin="gaine_noire", acier="inox", l=.5, lp=.55, vis=True, ep=.11, n=16):
    """Collier coussine FERME : bande de caoutchouc, feuillard, patte de fixation tournee vers 'patte' et son boulon."""
    b = r + ep; q = revolution([(-l / 2, r - .03), (-l / 2, b - .02), (-l / 2 + .02, b), (l / 2 - .02, b), (l / 2, b - .02), (l / 2, r - .03)], n, fin, ferme=True, seuil=50) + (revolution([(-l * .19, b - .02), (-l * .19, b + .03), (l * .19, b + .03), (l * .19, b - .02)], n, acier, ferme=True) if acier else Piece())
    q = q + bloc(rect(lp + .10, .13, .02, b + lp / 2 - .05), -l * .30, l * .30, .015, acier or "inox", bas=.015)
    if vis: q = q + (_ecrou_f(.14, tige_=.07) + _vis_c(.13).T(tra(0, 0, -.13) @ rot("X", 180))).T(repere((b + lp * .62, .065, 0), (0, 1, 0)))
    return q.T(repere(p, d, patte))


def _oreilles(R, D=1.478, re=.27, conge=.30, pas=45):
    """Contour d'une bride a quatre oreilles : cercle R, oreilles de rayon re a la distance D, raccords concaves [V]."""
    P, r = [], []; c = math.sqrt(R * R - re * re); b = math.degrees(math.asin(re / R))
    for k in range(4):
        a = math.radians(45 + 90 * k); u = np.array((math.cos(a), math.sin(a))); v = np.array((-u[1], u[0]))
        for e, f, g in ((c, -re, conge), (D + re, -re, re * .98), (D + re, re, re * .98), (c, re, conge)): P.append(tuple(u * e + v * f)); r.append(g)
        for t in np.linspace(b + 20, 70 - b, 2): P.append((R * math.cos(a + math.radians(t)), R * math.sin(a + math.radians(t)))); r.append(0)
    return _net(adouci(P, r, pas))


def _connecteur_carre():
    """Connecteur de la vanne carree [V] (906, 873) : embase ronde sombre a quatre vis, culot, bague a baionnette, serre-cable a deux vis, bande blanche a lien bleu ; repere de _cable_vanne_carree."""
    B, o, d = _cable_vanne_carree(); K = repere(o, d, (0, 1, 0))
    p = _plein([(-.01, .42), (.05, .42), (.07, .39)], 20, "acier_sombre", 40) + aux(_vis_c(.07), [polaire(.345, a) for a in (45, 135, 225, 315)], .06) + _plein([(.06, .30), (.26, .30), (.30, .27), (.42, .27), (.60, .19)], 18, "acier_usine", 35)
    q = _plein([(-.12, .24), (.06, .24), (.06, .30), (.09, .32), (.26, .32), (.29, .30), (.29, .22), (.62, .20)], 18, "inox_poli", 35) + _plein([(.55, .165), (.86, .165)], 12, "gaine_noire")
    for a in (0, 120, 240): q = q + bloc(rect(.10, .16, .03), .0, .035, .01, "nickel").T(rot("Z", a) @ repere((.315, 0, .175), (1, 0, 0), (0, 1, 0)))
    for s_ in (-1, 1): q = q + bloc(adouci([(-.30, .10), (-.12, .10), (-.07, .15), (.07, .15), (.12, .10), (.30, .10), (.30, .20), (.15, .27), (-.15, .27), (-.30, .20)], .03, 45), .42, .60, .02, "acier_usine", bas=.02).T(rot("Z", 0 if s_ > 0 else 180)) + _vis_c(.075, "inox_poli").T(repere((s_ * .22, .20, .51), (0, 1, 0)))
    return (p + (q + _plein([(.66, .185), (.80, .185)], 14, "cable_blanc")).T(K)).T(B)


def _platine_avant():
    """Repere de la platine verte du coin avant bas : x vers la peau, y vers le bas, z vers l'arriere."""
    return repere(V(20.59, -3.0, 32.0), (.24, -.01, -.97), (.97, -.05, .24))


def vannes_prelevement():
    """Vanne carree de regulation, vanne horizontale et son actionneur electrique sur sa console [V] : tout est place dans les reperes des deux axes d'air, cotes triangulees sur cinq vues a 0,1 in pres."""
    f, g, w = "boitier_beige", "alu_sable", "inox_soudure"; M = _q1(); Q = _q2(); L = lambda *p: _l(Q, *p); H = Q @ np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, 0], [0, 0, 0, 1.0]])      # H : x vers le moteur, y vers l'avant, z vers le haut
    # vanne carree : bloc brosse dans sa longueur, filet de joint brique, embase et coiffe mate a epaulement, trois vis, vis des chants, connecteur
    p = bloc(rect(5.17, 3.05, .07, 1.075, .635), -.96, 1.63, .035, "champagne", bas=.035).T(M @ rot("Z", 90)); K_ = M @ tra(-.61, .18, 0)
    p = p + _plein([(1.60, 1.53), (1.665, 1.53), (1.68, 1.515), (1.68, 1.47)], 40, "rouge_brique", 60).T(K_) + _plein([(1.62, 1.485), (1.715, 1.485), (1.74, 1.46), (1.74, 1.27), (1.80, 1.235), (2.30, 1.205), (2.36, 1.15), (4.38, 1.03), (4.60, .985), (4.74, .85), (4.79, .66)], 40, f, 40).T(K_)
    p = p + aux(_vis_b(.115, "visserie", 8), [polaire(1.34, a) for a in (-86, 32, 152)], 1.735).T(K_)
    for x, y, a in ((.89, 3.15, 0), (.89, 1.75, 0), (-2.16, 3.15, 180), (-2.16, 1.75, 180), (.45, -1.51, -90)): p = p + _vis_b(.12, "visserie").T(M @ repere((x, y, .10), (math.cos(math.radians(a)), math.sin(math.radians(a)), 0)))
    p = p + _connecteur_carre()
    # vanne horizontale : tole de tete, joint dore, bride coulee a quatre oreilles, corps, bride arriere, joint noir, plaque inox du bulbe
    c0, c1_, c2_ = rect(2.64, 2.64, .27, pas=22.5), _oreilles(1.215), rect(2.60, 2.60, .25, pas=30); p = p + (bloc(c0, -2.62, -2.545, .02, "inox", bas=.02) + bloc(c2_, -2.55, -2.485, .0, "bronze") + bloc(c1_, -2.49, -2.09, .07, g, bas=.03)).T(Q)
    p = p + (_plein([(-2.12, 1.225), (-2.06, 1.21), (-1.97, 1.19), (.28, 1.19), (.34, 1.205), (.70, 1.205)], 36, g, 40) + bloc(c1_, .36, .69, .03, g, bas=.07) + bloc(rect(2.52, 2.52, .22, pas=30), .68, .765, .0, "interieur_noir") + bloc(rect(2.64, 2.64, .20, pas=30), .76, .87, .02, "inox", bas=.02)).T(Q)
    q = [(a, b) for a in (-1.045, 1.045) for b in (-1.045, 1.045)]; p = p + (aux(_plein([(0, .115), (.05, .115), (.085, .08), (.065, .05)], 8, "inox", 60), q, -2.09) + aux(_plein([(0, .235), (.045, .235)], 14, "cadmium_clair") + _vis_c(.185, "visserie", 8).T(tra(0, 0, .045)), q, .87)).T(Q) + aux(_ecrou_f(.15, rondelle=False), q, 0).T(Q @ tra(0, 0, -2.62) @ rot("X", 180)) + aux(_ecrou_f(.15, rondelle=False), q, 0).T(Q @ tra(0, 0, .36) @ rot("X", 180))
    F_ = np.array([(-1.10, 1.00, 1.05), (-1.20, .82, .97), (-1.24, .3, .93), (-1.24, -.3, .93), (-1.20, -.82, .97), (-1.10, -1.00, 1.05)]); p = p + balaye(np.array([L(*v) for v in F_]), .016, 4, "inox_poli")      # [V] fil frein entre les deux vis exterieures (874, 906)
    for s_ in (1, -1):                                                                                                         # [V] goujons a double ecrou couverts de vernis orange, au ras du corps (873, 874, 906)
        p = p + (bloc(enveloppe([(-.59, s_ * 1.33, .20), (-.30, s_ * 1.05, .22)], 14), -.20, .12, .03, g, bas=.03) + (tige(-1.12, -.18, .085, 7, "visserie", 0) + _plein([(-1.04, .12), (-1.02, .17), (-.86, .175), (-.82, .13)], 8, "cuivre", 50) + _plein([(-.62, .14), (-.58, .185), (-.38, .185), (-.35, .14)], 6, "cuivre", 50) + _plein([(-.34, .20), (-.30, .20)], 12, "visserie")).T(tra(-.59, s_ * 1.33, .10))).T(Q)
    # bossages haut et bas, chapeau jaune, tige de commande et sa rotule sur l'axe de l'actionneur
    Y = Q @ np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, 0], [0, 0, 0, 1.0]])
    p = p + (_plein([(.95, .74), (1.17, .675), (2.02, .655), (2.08, .62)], 30, "alu_coule", 30) + _plein([(2.06, .30), (2.21, .30), (2.24, .27)], 6, "cadmium_clair", 25)).T(Y) + _plein([(.95, .72), (1.20, .60), (1.32, .55), (1.93, .545), (1.99, .50)], 26, "alu_coule", 30).T(Y @ rot("X", 180))
    B = Q @ tra(-.03, 3.45, 0); a, b = L(-.01, 3.40, -.16), L(0, 2.20, 0); d = b - a; n_ = float(np.linalg.norm(d))
    p = p + (tige(0, n_, .082, 10, "inox") + six_pans(.24, .26, fin="visserie", z0=.16, deux_faces=True)).T(repere(a, d)) + _plein([(-.17, .10), (-.13, .15), (-.05, .185), (.05, .185), (.13, .15), (.17, .10)], 14, "acier_usine", 60).T(repere(a, Z2)) + tige(-.02, .20, .115, 10, "acier_usine").T(repere(a, d))
    # console en tole : dessus en deux largeurs, fond, face avant, joue exterieure en gousset boulonnee au corps
    c = "vert_fonderie"; p = p + bloc(adouci([(-1.31, 4.96), (-1.06, 2.60), (.55, 2.60), (.55, .55), (1.24, .55), (1.24, 4.96)], .04, 45), 1.97, 2.05, .02, c, bas=.02).T(H) + bloc([(-1.30, 4.95), (-1.05, 2.60), (-.99, 2.60), (-1.24, 4.95)], 1.87, 1.98, .015, c, bas=.015).T(H) + boite((1.16, 1.24), (.60, 4.96), (.84, 1.98), c, .015).T(H) + boite((-1.31, 1.24), (4.88, 4.96), (.88, 1.98), c, .015).T(H)
    p = p + bloc(adouci([(-2.60, 2.04), (-2.60, .86), (-.40, .78), (-.40, 1.55)], [.02, .05, .05, .15], 30), -.03, .03, .012, c, bas=.012).T(Q @ np.array([[0, 0, 1, -.98], [0, 1, 0, 0], [-1, 0, 0, 0], [0, 0, 0, 1.0]]) @ np.diag([-1.0, 1, -1, 1])) + boite((-1.05, -.50), (2.57, 2.63), (.88, 2.0), c, .012).T(H)
    # jambes du corps d'actionneur, bride d'acier serree au sommet de la vanne, ecrou dore dessous
    for x, y in ((-1.13, 2.61), (-.92, 1.25), (.98, 1.25), (.98, 2.61)): p = p + _plein([(2.04, .20), (2.10, .20), (2.12, .15), (3.12, .15)], 10, "plaque_grise", 40).T(H @ tra(x, y, 0))
    p = p + bloc(enveloppe([(-.94, 1.25, .20), (-.20, .42, .20)], 14), 2.055, 2.135, .02, "inox_poli", bas=.02).T(H) + _ecrou_f(.14, "cadmium_jaune").T(H @ tra(-.94, 1.25, 1.97 + .085) @ rot("X", 180)) + _ecrou_f(.13).T(H @ tra(-1.15, 2.61, 1.97) @ rot("X", 180))
    # actionneur : boitier tourne de 1,9 degre, semelle debordante, corps gris a fond rond, joue arriere, moteur
    A = H @ rot("Z", 1.87); c = adouci([(-1.41, 1.60), (1.05, 1.60), (1.05, 6.45), (-1.41, 6.45)], [.30, .30, .16, .16], 18); p = p + loft([np.array([(*q_, z) for q_ in rentre(c, d_)]) for d_, z in ((0, 4.83), (0, 6.42), (.025, 6.52), (.08, 6.60), (.16, 6.65), (.25, 6.67))], f, bouts=(True, True)).T(A)
    p = p + bloc(adouci([(-1.47, 1.95), (-1.33, 1.80), (-1.03, 1.02), (1.20, 1.02), (1.20, 6.51), (-1.47, 6.51)], [.05, .05, .05, .08, .08, .08], 30), 4.755, 4.835, .015, f, bas=.015).T(A) + bloc(rect(.55, 1.75, .04, .62, 4.9), 6.665, 6.685, .006, "alu_brut").T(A)      # etiquette argentee du dessus, muette
    u = adouci([(-.92, 4.76), (-.92, 2.60), (1.02, 2.60), (1.02, 4.76)], [.02, .965, .965, .02], 15); v = adouci([(-1.06, 4.76), (-1.06, 2.54), (1.12, 2.54), (1.12, 4.76)], [.02, 1.08, 1.08, .02], 15)
    p = p + (bloc(_net(u), -.98, -.89, .02, f, bas=.02) + bloc(_net(v), -3.36, -.97, .04, "fonte_reducteur", bas=.08)).T(Q)
    p = p + (_plein([(-.90, .60), (-.86, .60), (-.85, .52), (-.79, .50), (-.74, .43), (-.73, .20), (-.52, .19), (-.50, .15)], 28, "acier_usine", 30) + aux(_vis_b(.095, "or_anodise"), [(.07, .58), (-.58, -.48), (.86, -.40)], -.89) + _vis_b(.13, "jaune_vif").T(tra(.0, .06, -.50)) + bloc(enveloppe([(0, 0, .17), (.05, -.05, .16)], 12), -.50, -.34, .02, "acier_usine")).T(B)
    C_ = Q @ tra(-.24, 3.68, 0); p = p + (_plein([(-6.55, .22), (-6.48, .45), (-6.35, .66), (-6.15, .83), (-5.88, .93), (-5.55, .96), (-3.30, .96)], 34, "champagne", 40) + somme([(extrusion([(q_[0], q_[1]) for q_ in [polaire(1.03, a_ + t_) for t_ in (-34, -17, 0, 17, 34)] + [polaire(.94, a_ + t_) for t_ in (34, 0, -34)]], -3.72, -3.34, [], "or_anodise") + _vis_b(.10, "or_anodise", 6).T(repere((*polaire(1.03, a_ + 14), -3.55), (*polaire(1, a_ + 14), 0)))) for a_ in (172, 292, 52)])).T(C_)
    for x, y, z in ((-.85, 1.34, 4.835), (1.0, 1.10, 4.835), (1.10, 3.8, 4.835), (1.10, 6.1, 4.835)): p = p + _vis_b(.10, "or_anodise").T(H @ tra(x, y, z))
    for s_, y in ((-2.60, 5.31), (-6.14, 5.20)): p = p + (_plein([(0, .19), (.05, .19)], 14, "inox") + _vis_c(.17, "inox", 8).T(tra(0, 0, .05))).T(repere(_l(A, -1.41, -s_ - .05, y), _d(A, -1, 0, 0)))
    # connecteur de l'actionneur, visse sur la face arriere du boitier par quatre vis
    N = _repere_connecteur(); p = p + _connecteur_actionneur().T(N) + aux(_vis_c(.12, "visserie", 6), [(a_, b_) for a_ in (-.43, .43) for b_ in (-.43, .43)], -.03).T(N)
    # commande de la vanne : piquage sur le coude de la ligne basse, raccord union, tube champagne, ecrou sur le col de la branche verticale [V] (874, 906) ; les deux piquages sont [E]
    T_ = souple([V(18.62, -3.42, 36.02), V(18.52, -3.92, 36.75), V(18.42, -3.80, 38.0), V(18.35, -3.42, 39.9), V(18.2, -2.84, 42.5), V(18.1, -2.35, 45.0), V(18.05, -1.97, 47.0), V(18.06, -1.62, 48.5), V(18.22, -1.32, 49.35), V(18.52, -1.08, 49.98)], .1); lt = float(longueur(T_)[-1])
    p = p + _coque(T_, [(.30, .25), (.62, .25, w), (.75, .225, "champagne"), (3.75, .225)], 16, ang=12) + _coque(T_, [(3.70, .10), (-.05, .10)], 12, "champagne", ang=10, lmax=9)
    for t_, q_ in ((3.42, six_pans(.52, .26, fin="nickel", deux_faces=True)), (3.73, six_pans(.56, .58, fin="nickel", deux_faces=True) + _plein([(.56, .20), (.72, .19), (.80, .11)], 12, "nickel", 40)), (lt - .42, six_pans(.34, .22, fin="nickel", deux_faces=True) + _plein([(.20, .15), (.42, .16)], 12, "nickel"))): p = p + q_.T(repere(*au_long(T_, t_)))
    # sonde de la ligne basse [V] : corps noir, bague bleue, connecteur, equerre d'acier a deux vis sur le barillet
    a, b = V(17.72, -4.86, 43.46), V(15.0, -4.72, 43.60); d = norme(b - a); p = p + (bloc(rect(.92, .92, .12), -.10, -.02, .015, "acier_usine", bas=.015) + _plein([(-.02, .40), (.16, .40), (.20, .34), (1.05, .34), (1.06, .345, "nylon_bleu"), (1.22, .345), (1.23, .30, "acier_sombre"), (1.75, .30), (1.80, .33), (2.05, .33), (2.10, .24), (2.70, .20)], 18, "gaine_noire", 35) + aux(_vis_b(.07), [polaire(.33, a_) for a_ in (40, 140, 220, 320)], .16)).T(repere(a, d, (0, 1, 0)))
    K = repere(a + d * 2.62, d, (0, 1, 0))
    for s_ in (-1, 1): p = p + bloc(adouci([(-.30, .11), (.30, .11), (.24, .24), (-.24, .24)], .04, 45), 0, .20, .02, "acier_usine", bas=.02).T(K @ rot("Z", 0 if s_ > 0 else 180)) + _vis_c(.085, "inox_poli").T(K @ repere((s_ * .21, .22, .10), (0, 1, 0)))
    o, e = _ligne_basse(4.35), norme(_bas(37.4) - _bas(47.2)); u = a - d * .06; K = repere((u + o) / 2, norme(np.cross(e, u - o)), u - o); l_ = float(np.linalg.norm(u - o)); p = p + bloc(adouci([(-l_ / 2 + .80, -.34), (l_ / 2, -.40), (l_ / 2, .40), (-l_ / 2 + .80, .34)], .05, 45), -.05, .05, .015, "acier_usine", bas=.015).T(K) + aux(_ecrou_f(.12), [(l_ / 2 - .45, -.16), (l_ / 2 - .45, .16), (-l_ / 2 + 1.05, 0)], .05).T(K)
    return p


def ferrures_vertes():
    """Ferrures en alliage leger, primaire vert [V] (873, 874, 876, 906) : support de la vanne horizontale et ses deux douilles, jambe boulonnee sur l'equerre du radiateur, tirant dore, gousset avant, carter creme du coin avant."""
    f = "primaire_vert"; Q = _q2(); L = lambda *p: _l(Q, *p); G = Q @ np.array([[0, 0, -1, 0], [0, 1, 0, 0], [1, 0, 0, 0], [0, 0, 0, 1.0]])      # G : x vers l'arriere, y vers le haut, z vers l'exterieur ; contour releve dans le plan x = 1,75 de la vanne
    c = adouci([(-2.40, 1.55), (-2.05, 2.02), (-.45, 2.17), (-.02, 2.07), (.72, 1.38), (1.72, 1.49), (2.12, 1.38), (2.21, .15), (2.14, -.70), (2.44, -1.95), (.60, -2.12), (-.90, -2.42), (-2.55, -2.40)], [.2, .25, .25, .25, .35, .2, .26, .5, .5, .28, .5, .3, .3], 22.5)
    p = bloc(c, -1.80, -1.71, .03, f, bas=.03, trous=[[(-1.0 + .42 * math.cos(t), .1 + .62 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 17)[:-1]][::-1]]).T(G)
    p = p + bloc(adouci([(1.05, 1.28), (1.98, 1.30), (2.07, .15), (2.01, -.72), (2.27, -1.78), (1.18, -1.88)], [.15, .2, .4, .4, .22, .2], 22.5), -1.73, -1.60, .07, f).T(G) + bloc(adouci([(-2.36, -1.52), (-1.42, -1.52), (-1.42, -1.95), (-2.36, -2.2)], .08, 45), -1.73, -1.62, .04, f).T(G)      # plage arriere en relief, talon du bas
    for a_, b_ in (((.62, 1.36), (.80, -1.90)), ((-.30, 2.02), (-.12, -2.0))): p = p + balaye(droite(_l(G, *a_, -1.72), _l(G, *b_, -1.72)), .055, 8, f)      # nervures
    # bloc arriere ou passe le bras inferieur du bati : encoche ronde ouverte vers l'arriere, joint noir, contre-plaque a coins ronds [V] (865, 874, 877, 906 dans le meme plan a 0,1 in)
    e_ = [(2.65 - .74 * math.cos(math.radians(a)), -.13 + .74 * math.sin(math.radians(a))) for a in np.linspace(90, -90, 13)]; K_ = [(1.30, -1.62), (2.78, -1.70), (2.78, -.87)] + e_[::-1] + [(2.78, .61), (2.78, 1.36), (1.30, 1.22)]
    p = p + bloc(K_, -3.05, -1.93, .035, f).T(G)
    for a_ in ([(2.86, .61), (3.23, .64), (3.23, 1.37), (2.86, 1.36)], [(2.86, -1.70), (3.25, -1.72), (3.25, -.90), (2.86, -.87)]):
        h_ = adouci(a_, [0, .06, .30, 0] if a_[0][1] > 0 else [0, .30, .06, 0], 30); y0, y1 = min(y for _, y in a_), max(y for _, y in a_); p = p + bloc(h_, -3.05, -1.93, .05, f).T(G) + boite((2.77, 2.87), (y0 + .04, y1 - .04), (-3.0, -1.98), "interieur_noir").T(G)
    for x, y in ((1.36, .78), (1.62, -1.22)):                                                                                  # deux boulons a goupille
        O = G @ tra(x, y, -1.60); p = p + _ecrou_f(.165, "cadmium_jaune", tige_=.62).T(O) + balaye(np.array([(O @ [*v, 1])[:3] for v in ((-.14, -.05, .205), (.13, .05, .205), (.24, .17, .20), (.30, .30, .16))]), .022, 5, "inox_poli")
    for z, h_ in ((-2.29, .42), (.26, .40)):                                                                                   # bras vers les deux brides de la vanne
        for y in (-1.045, 1.045): p = p + bloc(adouci([(-.17, 1.02), (.17, 1.02), (.17, 1.76), (-.17, 1.76)], .05, 45), y - .24, y + .24, .04, f, bas=.04).T(Q @ np.array([[0, 1, 0, 0], [0, 0, 1, 0], [1, 0, 0, z], [0, 0, 0, 1.0]]))
    # jambe : tube vert, tete aplatie boulonnee sur la plaque, oeil du bas boulonne sur l'equerre du radiateur d'huile [E]
    J = souple([L(1.98, -1.30, .10), L(1.98, -2.05, .20), V(17.08, -2.2, 50.72), V(17.45, -4.3, 50.48), V(17.92, -6.9, 50.18), V(18.05, -8.3, 50.12), V(18.0, -11.0, 50.30), V(17.62, -14.0, 50.95)], .1); lj = float(longueur(J)[-1]); e_ = norme(_d(Q, 1, 0, 0))
    p = p + _coque(J, [(0, .15), (.55, .20), (1.30, .27), (-.80, .27), (-.45, .20), (-.0, .15)], 18, f, ang=9, lmax=7)
    t0, t1 = norme(J[0] - J[9]), norme(J[-1] - J[-10]); u0 = norme(e_ - (e_ @ t0) * t0); p = p + bloc(enveloppe([(-.60, 0, .30), (.30, 0, .30)], 14), -.17, .06, .02, f, bas=.02).T(repere(J[0], u0, t0)) + _ecrou_f(.17, "cadmium_jaune").T(repere(_l(Q, 1.70, -1.30, .10), -e_))
    M = _repere_radiateur(); W = lambda *v: _l(M, *v); o = W(-4.75, 2.42, -.25); n = _d(M, 0, 1, 0); x_ = np.array((1.0, 0, 0)); x_ = norme(x_ - (x_ @ t1) * t1); K = repere(J[-1], x_, t1)
    p = p + bloc(enveloppe([(-.35, 0, .27), (.42, 0, .30)], 14), -.09, .09, .02, f, bas=.02).T(K)
    q = J[-1] + t1 * .42; p = p + (tige(-.34, .30, .085, 8, "visserie") + _vis_c(.16).T(tra(0, 0, .22)) + _ecrou_f(.15).T(tra(0, 0, -.18) @ rot("X", 180))).T(repere(q, x_))
    for s_ in (-1, 1):                                                                                                         # deux flasques de l'equerre, de l'oeil au sol
        u = o + x_ * (s_ * .135) - n * .02; m = q + x_ * (s_ * .135); d = norme(u - m); r_ = repere(m, x_ * s_, d); l_ = float(np.linalg.norm(u - m)); p = p + bloc(adouci([(-.30, -.27), (l_ - .02, -.75), (l_ - .02, .75), (-.30, .27)], [.26, .05, .05, .26], 30), -.035, .045, .012, f, bas=.012).T(r_)
    p = p + (bloc(rect(1.9, 1.5, .18), -.04, .06, .02, f) + aux(_ecrou_f(.13), [(a, b) for a in (-.72, .72) for b in (-.50, .50)], .06)).T(repere(o, n, (0, 0, -1)))
    # collier noir et tirant dore qui va au caisson
    k = int(np.argmin(np.abs(J[:, 1] + 4.95))); q = J[k]; t = norme(J[k + 5] - J[k - 5]); w = V(16.97, -5.45, 50.58); u = norme((w - q) - ((w - q) @ t) * t); v = norme(np.cross(t, u)); p = p + _collier_ferme(q, t, .27, tuple(u), "gaine_noire", "cadmium_jaune", l=.62, lp=.75, ep=.13, vis=False); a = w + np.array([.10, .03, -.12]); b = V(22.46, -4.05, 55.80)
    p = p + (_plein([(-.17, .29), (.17, .29)], 18, "bronze", 30) + six_pans(.34, .16, fin="visserie", z0=.17, deux_faces=True)).T(repere(w, v)) + balaye(droite(a, b), .095, 12, "champagne") + (six_pans(.30, .30, fin="nickel", deux_faces=True) + _plein([(-.34, .16), (.02, .17)], 12, "champagne")).T(repere(a + norme(b - a) * .45, b - a))      # [V] rondelle (16,97 ; -5,45 ; s 50,6) et tige champagne de 0,19 in, devant la grosse gaine, jusqu'a l'arete avant du caisson (906)
    # gousset vertical derriere le coude en U : [V] (874, 906) il monte derriere la gaine de l'alternateur, chant arriere vertical en (13,2 ; s 35,85), lumiere ovale de 0,95 x 1,27 in en (13,6 ; -0,75 ; s 34,25)
    X = repere(V(13.20, 0, 35.85), (.970, 0, -.2425), (-.2425, 0, -.970)); c = adouci([(-3.05, -2.9), (-2.55, -3.6), (-.55, -3.6), (0, -3.05), (0, 3.80), (-1.15, 3.80), (-1.42, 2.3)] + [(-2.50 + 1.02 * math.cos(math.radians(a)), .80 + 1.02 * math.sin(math.radians(a))) for a in (48, 24, 0, -24, -48, -72, -96, -120)] + [(-3.05, -.22)], .16); p = p + bloc(c, 0, .10, .02, f, trous=[[(-1.65 + .475 * math.cos(t), -.75 + .635 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 21)[:-1]][::-1]]).T(X) + boite((-3.05, -2.95), (-2.8, -.28), (-.62, .05), f, .02).T(X)      # grande echancrure : la ligne d'air de l'avant la traverse
    p = p + aux(_vis_b(.10, "alu_brut", 6), [(-2.80, y) for y in (-2.5, -1.6, -.6)] + [(-.30, -3.0), (-.95, -3.4), (-1.9, -3.4)], .10).T(X)
    Y = repere(V(13.5, 0, 37.0), (0, 1, 0), (.35, 0, -.94)); p = p + _plein([(-2.15, .44), (-2.13, .46), (-1.12, .46), (-1.10, .44)], 20, f, 30).T(Y) + _plein([(-3.05, .30), (-2.97, .39), (-2.85, .43), (-2.13, .43)], 20, "mastic_creme", 50).T(Y) + bloc(rect(.55, .55, .05), .44, .47, .01, "jaune_vif").T(Y @ tra(0, 0, -1.55) @ rot("Y", 90))      # [V] corps cylindrique clair a etiquette jaune, muette, juste derriere (874, 906)
    # coin avant bas de la baie, derriere le joint : platine verte sur le cadre avant, carter creme moule a trois vis bronze, bouton noir a deux points blancs [V] ; la boite creme en surplomb a ete retiree, la video ne montre rien la
    Y = _platine_avant(); c = adouci([(-1.55, -2.0), (-4.45, -2.42), (-5.35, -.4), (-6.35, 1.35), (-6.45, 3.3), (-.95, 3.3), (-.95, 1.72), (-1.25, 1.28), (-1.83, .86), (-1.68, -.33)], [.38, .38, .3, .3, .1, .1, .25, .2, .25, .3])      # x vers la peau, y vers le bas, z vers l'arriere
    p = p + bloc(c, .02, .10, .02, f).T(Y) + bloc(adouci([(-1.95, -1.27), (-4.62, -1.72), (-5.10, -.10), (-5.28, 1.0), (-5.98, 1.65), (-6.05, 3.2), (-1.20, 3.2), (-1.24, 2.2), (-1.36, 1.85), (-1.78, 1.32), (-2.02, .62)], [.30, .30, .2, .25, .25, .1, .1, .1, .2, .2, .3]), .10, .26, .05, "mastic_creme", bas=.02).T(Y)
    p = p + bloc(adouci([(-2.45, -.95), (-4.2, -1.2), (-4.5, .75), (-2.55, .80)], .25), .24, .40, .10, "mastic_creme", bas=.02).T(Y)
    for x, y in ((-2.52, -.90), (-1.83, 1.76), (-4.74, .25)):
        p = p + (_plein([(.20, .27), (.33, .27), (.35, .24)], 18, "bronze") + _vis_b(.17, "cadmium_jaune", 10).T(tra(0, 0, .34))).T(Y @ tra(x, y, 0))
    # patte qui porte le bout avant de la gaine a fil blanc, boulonnee au bas de la platine [E]
    p = p + bloc(adouci([(-5.55, 2.80), (-2.65, 2.80), (-3.0, 4.3), (-3.25, 5.75), (-4.95, 5.75), (-5.2, 4.3)], [.12, .12, .4, .45, .45, .4]), .10, .19, .02, f, bas=.0, trous=[[(-4.1 + .36 * math.cos(t), 4.95 + .36 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 15)[:-1]][::-1]]).T(Y) + aux(_ecrou_f(.14), [(-5.15, 3.05), (-4.1, 3.05), (-3.05, 3.05)], .19).T(Y)
    p = p + bloc(rect(.92, 1.86, .455, -.98, -.03), -.02, .34, .09, "gaine_noire", bas=.02).T(Y) + aux(_plein([(.32, .085), (.36, .075), (.37, .04)], 10, "peinture_blanche"), [(-1.05, -.14), (-1.0, .30)], 0).T(Y)
    return p


# ================================================================== caisson isole
def _froisse(u, v, g=0):
    """Bruit de valeur adouci, entre -1 et 1 : froissement d'une feuille."""
    u, v = np.broadcast_arrays(np.asarray(u, float), np.asarray(v, float)); i, j = np.floor(u), np.floor(v); a, b = u - i, v - j; a, b = a * a * (3 - 2 * a), b * b * (3 - 2 * b)
    h = lambda p, q: np.mod(np.sin(p * 127.1 + q * 311.7 + g * 74.7) * 43758.5453, 1.0) * 2 - 1
    return (h(i, j) * (1 - a) + h(i + 1, j) * a) * (1 - b) + (h(i, j + 1) * (1 - a) + h(i + 1, j + 1) * a) * b


CONTOUR_CAISSON = ((11.6, -9.7), (22.75, -9.7), (22.65, 1.62), (17.0, 2.0), (11.6, 1.75))
S_CAISSON = (55.8, 70.7)


S_RELIEF = (58.95, 59.10, 59.25, 59.45, 59.70, 60.20, 60.80, 61.40, 62.00, 62.60, 63.20, 64.00, 65.00, 66.00, 67.00, 68.00, 69.00, 69.60)      # [V] saillie du flanc bombe : decalage des rangs du gaufrage mesure sur six vues (846, 854, 874, 876, 877, 906), ecart moyen 0,006 in ; au-dela de s 66,5, cache par le joint : [E]
B_RELIEF = (0, .11, .18, .32, .38, .52, .71, .86, .98, 1.08, 1.10, 1.12, 1.10, 1.06, .98, .76, .30, 0)
def _talus_caisson(s):
    """[V] Hauteurs des deux talus du bombe (877, 854, 874, 876, 906, corrigees de la saillie) : bas, debut et fin du plat, haut. La tache claire du haut est ce talus, tourne vers le ciel ; la bande sombre du bas, l'autre, tourne vers le sol."""
    return -4.72, np.interp(s, (58.95, 59.5, 60.5, 61.5, 62.3, 63.0, 64.0, 65.2, 66.3, 67.3, 69.6), (-4.60, -4.22, -4.02, -3.87, -3.77, -3.77, -3.87, -4.00, -4.15, -4.28, -4.50)), np.interp(s, (58.95, 59.3, 59.5, 60.3, 61.3, 62.2, 63.0, 63.8, 64.6, 65.0, 65.5, 66.5, 69.6), (.50, .32, .26, .18, .07, -.05, -.03, .12, .28, .41, .50, .55, .58)), .70


def _relief_caisson(y, s):
    """Flanc bombe [V] : plat devant, pli franc a s = 59,0 (un tiers de pouce en un demi-pouce), montee jusqu'a 1,1 in vers s = 63."""
    b0, b1, h0, h1 = _talus_caisson(s); return np.interp(s, S_RELIEF, B_RELIEF) * np.clip((h1 - y) / (h1 - h0), 0, 1) * np.clip((y - b0) / (b1 - b0), 0, 1)


def _enveloppe_caisson():
    """Feuille d'inox gaufree qui habille le caisson, coque FERMEE, repliee par-dessus les aretes (rayon .2) : pas de baguette ni d'agrafe.
    UV en pouces : u suivant l'axe de l'avion, v le long du contour (v = y sur le flanc) ; les rangs passent sans coupure du flanc au dessus et a la face avant."""
    c = adouci(CONTOUR_CAISSON, [.8, .8, .20, 6.0, .8], 22.5); n = len(c); i0 = next(i for i in range(n) if c[i][0] > 22.5 and c[(i + 1) % n][0] > 22.5 and c[(i + 1) % n][1] - c[i][1] > 4); c = c[i0:] + c[:i0]; a, b = np.array(c[0]), np.array(c[1])
    # contour : flanc de bas en haut (hauteurs qui suivent les plis du bombe), ourlet ecrase, pli du dessus, dessus, face cachee, dessous
    fixes = [a[1], -7.6, -5.9]; haut = [.93, 1.08, 1.17, 1.24, 1.31, 1.37]; nf = len(fixes) + 15 + len(haut); R = []
    for i in range(1, n):
        p, q = np.array(c[i]), np.array(c[(i + 1) % n]); L = float(np.linalg.norm(q - p)); vu = q[1] > 1 and q[0] > 13; k = max(1, math.ceil(L / (1.05 if vu else 5.0))); T = [t / k for t in range(k)]
        if i == 5 or (vu and L > 2 and p[0] > 21.5): T = [0, .10, .22] + [t for t in T if t > .3]                               # points serres pres du pli
        R += [p + (q - p) * t for t in T]
    R = np.array(R); arc = b[1] + np.r_[0, np.cumsum(np.linalg.norm(np.diff(R, axis=0), axis=1))]; fin = arc[-1] + float(np.linalg.norm(a - R[-1])); m = nf + len(R)
    # [V] arete avant : pli arrondi, bande d'ourlet d'un quart de pouce, gorge sombre, puis les rangs (906, 877)
    ST = [(55.80, .24), (55.82, .13), (55.90, .045), (56.02, -.012), (56.09, -.012), (56.125, .030), (56.21, .032), (56.26, 0)] + [(s, 0) for s in (56.6, 57.1, 57.6, 58.15, 58.65, 58.95, 59.08, 59.25, 59.45, 59.70, 60.2, 60.8, 61.4, 62.0, 62.6, 63.2, 64.0, 64.7, 65.3, 66.0, 66.35, 66.7, 67.3, 68.2, 69.0, 69.6, 70.7)]
    V_, W_ = [], []
    for s, e in ST:
        b0, b1, h0, h1 = _talus_caisson(s); ys = np.array(fixes + [b0 - .07, b0 + .02, (b0 + b1) / 2, b1 - .04, b1 + .06] + [b1 + (h0 - b1) * t for t in (.28, .50, .65, .77, .88)] + [h0 - .07, h0 + .01, (h0 + h1) / 2, h1 - .03, h1 + .05] + haut); C = np.vstack([np.c_[a[0] + (b[0] - a[0]) * (ys - a[1]) / (b[1] - a[1]), ys], R]); v = np.r_[ys, arc]
        d = np.roll(C, -1, 0) - np.roll(C, 1, 0); N = np.c_[d[:, 1], -d[:, 0]] / np.linalg.norm(d, axis=1)[:, None]; k = min(1.0, max(0.0, (s - 55.8) / .6)); ar = 1 - .8 * min(1.0, max(0.0, (s - 66.1) / .4)); pres = np.clip(1 - np.abs(v - 1.30) / .55, 0, 1) * (.45 + .55 * k) * ar      # froissement de la feuille : fort pres du pli du dessus, faible ailleurs
        o = np.interp(v, (.93, 1.08, 1.17, 1.24, 1.31, 1.37, 1.44, 1.56, 1.72, 2.0), (0, .015, .025, -.030, -.055, -.012, .030, .030, .010, 0)) * (1 + .6 * _froisse(s / 1.1, v / .5, 5)) * k * ar                        # [V] ourlet ecrase, clair, au-dessus d'un creux sombre
        g = o + pres * (.030 * _froisse(s / .52, v / .24, 2) + .022 * _froisse(s / .31 + 7, v / .17, 4)) + k * .016 * _froisse(s / 1.9, v / 1.7) * (1 - pres); q = C - N * e + N * g[:, None]; q[:nf, 0] += _relief_caisson(ys, s)
        ct = np.zeros(m); ct[:nf] = .47 * np.sqrt(np.clip(1 - ((ys + .35) / 1.02) ** 2, 0, 1)) * np.interp(s, (58.3, 58.95, 59.7, 60.8), (0, 1, 1, 0))      # [V] le pli contourne la bride de la mise a l'air
        bo = .035 if s < 56.12 else 0; z = s + ct + .021 * (1.6 - q[:, 1]) * max(0.0, min(1.0, (58.1 - s) / 2.1)); V_ += [ps(x, y, c_) for (x, y), c_ in zip(q, z)]; W_ += [(c_ + (.11 * w + bo) * _froisse(s / .33, t / .21, 8), t + (.085 * w + bo) * _froisse(s / .29, t / .19, 9)) for c_, t, w in zip(z, v, pres)]      # l'arete avant penche de .021 [F] ; rangs brouilles dans les plis
    V_ = np.array(V_); W_ = np.array(W_); kv = 2.08 / (12 * .168)                                                            # une repetition de l'image fait 12 rangs ; pas des rangs mesure .168 in [V]
    F, UV = [], []
    for i in range(len(ST) - 1):
        for j in range(m):
            f = (i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j); w = W_[list(f)].copy()
            if j == m - 1: w[1:3, 1] = fin
            F.append(f); UV.append([(float(x), float(y) * kv) for x, y in w])
    p = Piece().ajoute(V_, F, UV, "gaufre"); q = V_[:m]; z0 = len(V_) - m
    p = p + Piece().ajoute(q, [tuple(range(m))[::-1]], [[(float(x) - 22.72 + 55.75, float(y) * kv) for x, y, _ in q[::-1]]], "gaufre") + Piece().ajoute(V_[z0:], [tuple(range(m))], [[(float(x), float(y) * kv) for x, y, _ in V_[z0:]]], "gaufre")
    if np.cross(V_[1] - V_[0], V_[m + 1] - V_[1])[0] < 0:                                                                     # normales vers l'exterieur
        p.f = [t[::-1] for t in p.f]; p.uv = [t[::-1] for t in p.uv]
    # bord releve de la feuille devant les deux gaines rouges, coque FERMEE : pli incline, puis bande droite coupee net a s = 66.55 [V]
    H, K_ = [], [(22.60, 1.26, 1.24), (22.700, 1.42, 1.41), (22.695, 1.60, 1.61), (22.535, 1.84, 1.90), (22.50, 0, 2.30), (22.465, 0, 2.33), (22.455, 1.40, 2.9)]
    for s, h, d in ((66.33, 1.60, .10), (66.44, 1.72, .03), (66.52, 1.80, .005), (66.575, 1.92, 0), (66.605, 2.07, 0), (66.63, 2.18, 0), (66.72, 2.21, 0), (67.0, 2.20, 0), (67.35, 2.22, 0), (67.75, 2.21, 0), (68.2, 2.23, 0), (68.75, 2.21, 0), (69.4, 2.22, 0), (70.1, 2.21, 0), (70.7, 2.22, 0)):
        e = np.array([0, .25, .15, .15, 1, 1, 0]) * .014 * _froisse(s / .45, np.arange(7) * .8, 7); H += [(ps(x - d + t, min(y, h - .02) if y else h, s), (s + .05 * j * float(_froisse(s / .4, w / .3, 3)), w)) for j, ((x, y, w), t) in enumerate(zip(K_, e))]
    n, m = len(K_), len(H) // len(K_); F = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(m - 1) for j in range(n)] + [tuple(range(n))[::-1], tuple((m - 1) * n + j for j in range(n))]; P_ = np.array([t[0] for t in H])
    p = p + Piece().ajoute(P_, F, [[(H[t][1][0], H[t][1][1] * kv) for t in f] for f in F], "gaufre")
    # [V] liseret pince de l'arete avant, clair et mince, un peu ondule (906 : x 1329)
    Y_ = np.linspace(1.30, -3.70, 11); S_ = [[(x + .02 * float(_froisse(i * .7, 2.2, 13)), y, A_S - (55.80 + .021 * (1.6 - y) + s + .012 * float(_froisse(i * .9, 5.1, 12)))) for x, s in ((22.44, .02), (22.44, -.10), (22.50, -.11), (22.50, .02))] for i, y in enumerate(Y_)]
    return p + loft(S_, "alu_brut", bouts=(True, True))


def caisson():
    """Caisson habille d'une feuille d'inox gaufree, bas arriere gauche de la baie : l'enveloppe, puis ses ferrures."""
    p = Piece()
    # mise a l'air du flanc [V] : bride evasee de 1.72 enfoncee dans la feuille, gradins, bague brillante, tube de 1.10 a levre fine, saillie .85 ; deux gouttes de brasure
    M = repere(V(22.68, -.35, 58.52), (1, 0, 0), (0, 0, -1)); p = p + _anneau([(-.10, .50), (-.10, .855), (.015, .862), (.036, .850), (.060, .785), (.088, .715), (.120, .668), (.140, .655), (.150, .632), (.166, .628), (.180, .640), (.200, .640), (.214, .628), (.226, .590), (.250, .556), (.800, .550), (.835, .546), (.850, .532), (.840, .516), (.800, .508)], 32, "inox_tube", 60).T(M) + tige(.02, .10, .52, 24, "interieur_noir", 0).T(M)
    p = p + somme([_plein([(-.01, .035), (.012, .033), (.028, .020)], 7, "inox_soudure", 60).T(repere((M @ np.array([.60 * math.cos(t), .60 * math.sin(t), z, 1]))[:3], (1, 0, 0))) for t, z in ((3.02, .21), (3.22, .235))])
    # fond sombre ou plongent les deux gaines rouges, derriere le bord releve de la feuille
    M = repere(V(21.72, 1.715, 67.62), norme((.069, 1, 0)), (0, 0, -1)); p = p + bloc(adouci([(-.92, -.70), (.62, -.70), (.62, 1.05), (-.30, 1.05), (-.92, .55)], .3), -.06, .012, .008, "interieur_noir").T(M)
    # les deux bouches de la face avant : bride a quatre vis, bec soude que coiffe la gaine ; la premiere est inclinee vers le bas, dans l'axe de sa gaine [V] (906, 874)
    for x, y, r_, e, D in ((19.70, -3.20, .72, .36, (0, -.25, .45)), (18.25, -4.45, .50, .24, (0, 0, 1))):
        o = V(x, y, 55.8 + .021 * (1.6 - y)); M = repere(o, (0, 0, 1)); p = p + _anneau([(-.05, r_ - .08), (-.05, r_ + e), (.06, r_ + e), (.08, r_ + e - .03), (.09, r_ - .08)], 26, "alu_brut", 25).T(M) + aux(_vis_b(.10, "visserie", 7), [polaire(r_ + e * .60, 90 * i + 45) for i in range(4)], .08).T(M)
        p = p + _anneau([(-.10, r_ - .08), (-.10, r_ + .05), (.14, r_ + .05), (.17, r_), (.62, r_), (.66, r_ + .025), (.72, r_ + .02), (.74, r_ - .08)], 26, "alu_brut").T(repere(o, D))
    # ferrure doree du tirant : patte vissee a l'arete avant du caisson, oeil ou s'attache le fil de retenue [V] (906 : 1333, 1290)
    M = repere(V(22.30, -4.05, 55.92), (0, 0, 1), (1, 0, 0)); p = p + bloc(enveloppe([(-.34, 0, .20), (.20, 0, .20), (.20, -.26, .10)], 14), -.03, .10, .02, "cadmium_clair", bas=.02).T(M) + _vis_b(.13, "cadmium_jaune").T(M @ tra(-.34, 0, .10)) + _plein([(-.10, .13), (.24, .13), (.27, .10)], 12, "cadmium_clair").T(M @ tra(.20, 0, 0)) + tore(0, .085, .022, 10, 5, "inox_poli").T(M @ tra(.22, -.28, .10) @ rot("Y", 90))
    p = p + _vis_b(.12, "bronze").T(repere(V(22.70, -5.59, 56.10), (1, 0, 0)))                                                # [V] vis bronze de l'ourlet
    # patte et fil de retenue : feuillard d'acier replie par-dessus l'arete avant du dessus, vis et oeil [V] (877, 906)
    M = np.array([[0, 0, 1, 21.70], [0, 1, 0, 0], [-1, 0, 0, A_S], [0, 0, 0, 1.0]]); p = p + bloc([(55.66, 1.36), (55.70, 1.36), (55.71, 1.78), (55.76, 1.83), (56.42, 1.775), (56.42, 1.815), (55.74, 1.875), (55.67, 1.80)][::-1], -.25, .25, .008, "inox_poli", bas=.008).T(M) + _vis_b(.14, "bronze").T(repere(V(21.70, 1.83, 56.12), (.05, 1, 0))) + tore(0, .10, .025, 12, 5, "inox_poli").T(repere(V(21.70, 1.95, 55.92), (1, 0, 0)))
    F_ = souple([V(21.70, 1.98, 55.82), V(21.80, 2.00, 55.45), V(22.2, 1.94, 54.87), V(22.8, 1.42, 54.30), V(23.5, .28, 53.66), V(23.95, -.55, 53.45), V(24.2, -1.45, 53.57), V(24.32, -2.47, 53.88), V(24.35, -3.40, 54.28), V(24.25, -4.55, 54.74), V(24.05, -5.40, 55.10), V(23.75, -5.90, 55.38), V(23.48, -6.03, 55.56), V(23.22, -5.85, 55.68), V(22.92, -5.25, 55.72), V(22.65, -4.60, 55.74), V(22.52, -4.40, 55.80)], .3)
    p = p + balaye(allege(F_, 4.0), .032, 6, "inox_poli", lg=40) + _manche(F_, .02, .50, .032, "nickel", 8, .035, .01) + _manche(F_, float(longueur(F_)[-1]) - .50, float(longueur(F_)[-1]) - .02, .032, "nickel", 8, .035, .01)
    # cornieres vertes qui portent le caisson sur la cloison
    g = "primaire_vert"
    for x in (13.5, 20.6):
        p = p + boite((x - .5, x + .5), (-9.86, -9.72), (A_S - 70.9, A_S - 68.9), g, .03) + boite((x - .5, x + .5), (-11.0, -9.80), (A_S - 70.94, A_S - 70.82), g, .03) + aux(_ecrou_f(.17), [(0, -.30), (0, .22)], 0).T(repere(V(x, -10.45, 70.82), (0, 0, 1), (1, 0, 0)))
    for y in (-7.4, -1.6):
        p = p + boite((22.72, 22.84), (y - .5, y + .5), (A_S - 70.9, A_S - 69.7), g, .03) + boite((22.76, 23.8), (y - .5, y + .5), (A_S - 70.94, A_S - 70.82), g, .03) + aux(_ecrou_f(.17), [(0, 0)], 0).T(repere(V(23.4, y, 70.82), (0, 0, 1)))
    return _enveloppe_caisson(), p


# ================================================================== alternateur de secours, compresseur, demarreur
def _axe(c, s):
    return repere(ps(c[0], c[1], s), (0, 0, -1), (0, 1, 0))                                                               # z vers l'arriere, x vers le haut, y vers la gauche de l'avion


OREILLE_ALT = (15.80, 7.22)                        # trou de l'oreille ou s'attache la bielle verte [F] : ajuste sur 877 et 892
S_ALT = -.37                                       # avance du corps de l'alternateur sur les cotes z de sa fonction [F]
def _teinte(p, test, fin):
    """Donne la finition fin aux faces dont le centre verifie test(centres)."""
    v = np.asarray(p.v, float); ok = test(np.array([v[list(f)].mean(0) for f in p.f])); p.m = [fin if b else m for m, b in zip(p.m, ok)]; return p


def _prise_dem_alt():
    """Petite prise du flanc du demarreur, au bout du fil de l'alternateur de secours [E] : repere, z vers la gauche, x vers l'avant."""
    return repere(pe(AXE_DEM[0] + 3.0, AXE_DEM[1] - .08, 65.15), (1, 0, 0), (0, 0, 1))


def _branche_alternateur(P):
    """Axe de la branche de la grosse tresse P qui recoit les cables de l'alternateur de secours : elle quitte la tresse sous un lien, descend derriere le bras du bati (recule de 0,5 in vers le moteur), puis file vers la cloison."""
    S_ = lambda s, phi, d: _sur_bras(_struts(1)["haut"], s, phi, d); a, _ = au_long(P, _pres(P, S_(53.05, 75, .9))); a2, _ = au_long(P, _pres(P, S_(53.75, 60, .9)))
    import pieces_moteur as PM
    return PM.chemin([a2 + np.array([-.10, -.30, 0]), a + np.array([-.14, -.36, 0]), V(14.85, 8.5, 52.55), V(14.88, 7.72, 52.36), V(14.95, 6.34, 52.42), V(14.98, 4.89, 52.58), V(14.95, 3.41, 52.65), V(14.85, 1.8, 52.60), V(14.2, .2, 53.0), V(12.6, -.9, 53.9), V(11.2, -2.4, 55.2), V(10.75, -5.0, 57.0), V(10.7, -7.2, 60.0), V(10.7, -7.6, 64.0), V(10.7, -7.6, 70.9)], .19)


def alternateur_secours():
    """Alternateur de secours [F] : il donne le courant de bord si le demarreur-generateur tombe en panne ; la courroie etroite l'entraine. Carter avant gris a huit ouies, sillon et fil frein ; stator noir feuillete ; carter arriere a deux oreilles ; quatre tirants ; ventilateur de tole ; poulie doree ; bornes coiffees de noir, vernis rouge. Ses gros cables entrent dans la branche de la tresse verte, le petit va au demarreur."""
    import pieces_moteur as PM
    M = _axe(AXE_ALT, S_ALT); f = "alu_sable"; l = lambda *q: (M @ np.array([*q, 1.0]))[:3]; P_ = PM.plein
    # carter avant : jante, face percee de huit ouies sur un fond sombre, palier
    W = [[(1.98 * math.cos(a) + u * math.cos(a) - v * math.sin(a), 1.98 * math.sin(a) + u * math.sin(a) + v * math.cos(a)) for u, v in rect(.32, .62, .10, 0, 0, pas=45)][::-1] for a in np.radians([15, 165, 195, 225, 255, 285, 315, 345])]
    p = extrusion(cercle(0, 0, 2.545, 48), 54.42, 54.56, W, f).T(M) + revolution([(54.60, 2.52), (54.25, 2.54), (54.22, 2.60), (54.31, 2.66), (56.16, 2.66), (56.20, 2.55)], 48, f, seuil=30, ferme=True).T(M) + P_([(53.95, .74), (53.99, .81), (54.33, .81), (54.43, 1.55)], 26, "alu_brut", seuil=30).T(M) + P_([(54.62, 2.50), (54.64, 2.50)], 14, "interieur_noir").T(M)
    p = p + balaye(np.array([l(*polaire(2.657, a), 55.11) for a in range(80, -81, -10)]), .013, 5, "acier_sombre")
    # stator : paquet de toles noir, douze cordons de soudure
    p = p + P_([(56.18, 2.585), (57.32, 2.585)], 48, "noir_satin", seuil=30).T(M) + somme([boite((2.55, 2.60), (-.022, .022), (56.2, 57.30), "acier_sombre").T(M @ rot("Z", 30 * i + 20)) for i in range(12) if not 100 < 30 * i + 20 < 180])
    p = p + P_([(57.27, 2.55), (57.31, 2.73), (58.05, 2.74), (58.12, 2.93), (58.36, 2.92), (58.40, 2.60), (58.42, 1.9)], 44, f, seuil=26).T(M)
    # tirants : bossage avant et son ecrou, filetage, tige lisse, bossage arriere et la tete
    for a in (83, 170, 258, 348):
        q = polaire(3.0, a); r = polaire(2.45, a)
        p = p + bloc(enveloppe([(*q, .27), (*r, .44)], 12), 55.50, 56.22, .05, f, bas=.09).T(M) + bloc(enveloppe([(*q, .33), (*r, .52)], 10), 57.98, 58.34, .05, f).T(M)
        p = p + P_([(56.2, .15)] + [(56.24 + .035 * i + d, w) for i in range(6 if a == 83 else 0) for d, w in ((0, .135), (.018, .155))] + [(56.46, .15), (57.99, .15)], 10, "alu_brut", seuil=70).T(M @ tra(*q)) + PM.boulon(.17, .15, .12).T(M @ tra(*q, 55.50) @ rot("X", 180)) + tige(-.13, .13, .022, 5, "inox", 0).T(M @ tra(*q, 55.25) @ rot("Z", a) @ rot("X", 90)) + PM.boulon(.18, .15, 0).T(M @ tra(*q, 58.34))
    # oreille de reglage ou s'attache la bielle verte ; pivot du haut : bras, vis a tete freinee, rondelles
    I = np.linalg.inv(M); q = (I @ np.array([OREILLE_ALT[0], OREILLE_ALT[1], 0, 1]))[:2]; a = math.degrees(math.atan2(q[1], q[0])); z0, z1 = 57.67 - S_ALT, 58.12 - S_ALT
    p = p + bloc(enveloppe([(*q, .42), (*polaire(2.30, a), .95)], 16), z0, z1, .05, f, bas=.05).T(M) + _tete_hexa(.31, .16, "acier_sombre", ((.21, .04),)).T(M @ tra(*q, z1)) + tige(.19, .27, .085, 10, "acier_sombre").T(M @ tra(*q, z1))
    q = polaire(3.05, -3); p = p + bloc(enveloppe([(*q, .46), (*polaire(1.9, -3), 1.15)], 16), 57.62, 58.30, .07, f, bas=.07).T(M) + (_tete_hexa(.52, .24, "cadmium_jaune", ((.36, .06), (.42, .34)), "bronze")).T(rot("X", 180)).T(M @ tra(*q, 57.62)) + (_tete_hexa(.50, .26, "cadmium_jaune", ((.36, .06), (.31, .05))) + tige(.36, .58, .14, 10, "cadmium_jaune")).T(M @ tra(*q, 58.30))
    p = p + balaye(souple([l(q[0] + .26, q[1] + .02, 57.08), l(q[0] + .10, q[1] + .34, 57.0), l(q[0] - .25, q[1] + .52, 56.75), l(q[0] - .62, q[1] + .62, 56.55)], .15), .026, 5, "visserie")
    # fil coude, au ras du ventilateur [V] (865d, 874), de l'oreille au tirant du haut : frein de leurs ecrous [E]
    p = p + PM.fil_souple([V(15.80, 7.10, 58.28), V(15.68, 6.94, 58.50), V(15.65, 6.93, 58.86), V(15.65, 6.86, 58.91), V(15.65, 6.48, 58.88), V(15.66, 5.90, 58.78), V(15.76, 5.78, 58.45), V(15.82, 5.74, 58.16)], .022, 6, "inox", .12)[0]
    # ventilateur : disque plein a bord clair, pales triangulaires repliees vers le carter
    for k in range(9):
        N = M @ rot("Z", 40 * k + 14); p = p + extrusion([(2.05, 58.56), (2.84, 58.64), (2.86, 59.02), (1.75, 59.02)], -.022, .022, fin="acier_sombre").T(N @ np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, 1, 0, 0], [0, 0, 0, 1.0]]))
    p = p + _teinte(P_([(59.00, 2.86), (59.05, 2.92), (59.10, 2.84)], 48, "acier_sombre", seuil=30), lambda c: (np.hypot(c[:, 0], c[:, 1]) > 2.83) & (c[:, 2] > 59.05), "alu_brut").T(M) + P_([(58.4, .82), (59.70, .82)], 20, "acier_sombre").T(M)
    # poulie doree [F] : flasque avant a deux filets, gorge noire de la courroie, flasque arriere de R 1.44 creuse en cone autour de l'ecrou
    M = _axe(AXE_ALT, 0); e = S_COURROIES[1]; g = "or_anodise"
    p = p + P_([(58.80, 1.50), (58.85, 1.60), (59.00, 1.60), (59.035, 1.53), (59.07, 1.60), (59.20, 1.60), (59.235, 1.53), (59.27, 1.58), (59.38, 1.52), (e - .22, 1.32)], 36, g, seuil=30).T(M) + P_([(e - .24, 1.32), (e - .20, 1.16), (e + .20, 1.16), (e + .26, 1.30)], 32, "gaine_noire", seuil=30).T(M)
    p = p + P_([(e + .24, 1.30), (e + .30, 1.43), (e + .40, 1.44), (e + .425, 1.39), (e + .45, 1.44), (e + .62, 1.43), (e + .63, 1.24), (e + .42, .62)], 36, g, seuil=30).T(M) + (P_([(-.06, .44), (.10, .42)], 18, "acier_usine") + six_pans(.88, .40, fin="visserie", z0=.09, deux_faces=True) + tige(.45, .70, .27, 12, "visserie")).T(M @ tra(0, 0, e + .38)) + aux(PM.tete_vis(.08, 8, "rouge_vif"), [polaire(1.0, 35)], e + .555).T(M)
    # bornes avant [V] (vue 892) : plaque isolante, deux coudes de caoutchouc noir sur leurs goujons vernis de rouge ; leurs cables et celui du gros goujon entrent dans la branche de la tresse sous un manchon
    M = _axe(AXE_ALT, S_ALT); av = np.array([0, 0, 1.0]); X2 = _branche_alternateur(np.array(allege(souple(_grosse_tresse(), .5), 7, 6.0))); jb = _depuis(X2, V(14.98, 3.6, 52.5)); jh = _depuis(X2, V(14.85, 8.45, 52.55))
    sect = lambda a0, a1, r0, r1, n: [polaire(r1, a0 + (a1 - a0) * i / n) for i in range(n + 1)] + [polaire(r0, a1 - (a1 - a0) * i / 3) for i in range(4)]
    p = p + bloc(sect(26, 87.5, 1.78, 2.52, 5), 54.32, 54.43, .02, "noir_satin", bas=.02).T(M)
    for a, R, v, k, vers in ((40, 2.22, (-.62, -.55, .10), .95, 1), (57, 2.12, (-.85, -.25, .12), .70, 0)):
        q = polaire(R, a); N = M @ tra(*q, 54.34) @ rot("X", 180); b = l(*q, 54.34); v = norme(v)
        p = p + P_([(-.10, .20), (.06, .19)], 10, "visserie").T(N) + P_([(.05, .20), (.14, .195)], 10, "rouge_vif").T(N) + P_([(.13, .20), (.22, .325), (.37, .325), (.38, .305), (.56, .30)], 16, "gaine_noire", seuil=40).T(N)
        c = b + av * .54; w = c + av * .20 + v * (.40 + .3 * k); p = p + balaye(np.array([c - av * .02, c + av * .12 + v * .03, c + av * .19 + v * .16, c + av * .20 + v * .40, w]), [.30, .29, .27, .22, .15], 14, "gaine_noire")
        if vers: t = au_long(X2, jb)[1]; o = au_long(X2, jb)[0] + np.array([-.13, 0, .10]); p = p + PM.fil_souple([w - v * .1, w + v * .42, V(14.02, 5.78, 52.95), V(14.60, 5.05, 52.62), o - t * .55, o, o + t * .35], .10, 10, "gaine_noire")[0]
        else: p = p + PM.fil_souple([w - v * .1, w + v * .35, V(15.36, 4.55, 53.20), V(15.42, 3.55, 53.15), V(14.95, 2.75, 53.2), V(14.25, 2.05, 53.62), V(13.93, 1.905, 54.06)], .10, 10, "gaine_noire")[0]
    # gros goujon : cosse du cable a gaine blanche brunie au bout, cosse du cable noir, ecrous vernis de rouge
    q = polaire(2.24, 80); N = M @ tra(*q, 54.40) @ rot("X", 180); b = l(*q, 54.40); z = np.array([0, 0, 1.0])
    p = p + tige(-.1, .62, .115, 10, "visserie").T(N) + P_([(0, .28), (.06, .28), (.07, .25)], 16, "cadmium_jaune").T(N) + PM.boulon(.225, .17, 0).T(N @ tra(0, 0, .16)) + P_([(.385, .17), (.41, .16), (.42, .125), (.52, .125)], 10, "rouge_vif").T(N)
    h = norme((-.02, 1, 0)); c = b + z * .10; k = norme((-.10, -1, 0)); r = c + z * .025
    p = p + bloc(enveloppe([(0, 0, .20), (.42, 0, .11)], 12), -.02, .02, 0, "nickel").T(repere(c - z * .02, z, h)) + bloc(enveloppe([(0, 0, .20), (.40, 0, .11)], 12), -.02, .02, 0, "nickel").T(repere(c + z * .025, z, k))
    o, t = au_long(X2, jh); o = o + np.array([.05, 0, -.16]); w = [c + h * .30, c + h * .36 + z * .10, V(15.01, 6.16, 53.60), V(14.95, 7.0, 53.32), V(14.90, 7.81, 53.05), o + t * .10, o - t * .55]; p = p + balaye(souple(w[:3], .12), .055, 7, "tresse_metal")          # droit, sous le bras superieur [V] (865d, 874)
    p = p + PM.fil_souple(w[2:], .155, 14, "cable_blanc")[0] + balaye(np.array([w[2] - (w[3] - w[2]) * .03, w[2] + (w[3] - w[2]) * .55]), .168, 14, "mastic_creme")
    o, t = au_long(X2, jb); o = o + np.array([.15, 0, .13]); w = [r + k * .30, r + k * .52 + z * .06, r + k * .82 + z * .26, r + k * 1.25 + z * .50, r + k * 1.80 + z * .66, o, o + t * .40]; k_ = np.array(souple(w[:4], .15)); p = p + balaye(k_, np.interp(np.linspace(0, 1, len(k_)), (0, .15, .25, .62, .70, 1), (.10, .145, .155, .15, .165, .125)), 12, "gaine_noire") + PM.fil_souple(w[2:], .115, 12, "gaine_noire")[0]
    # couvercle noir lisse sur la face avant du carter, bossage du bas et deux vis zinguees [F] (vue 892)
    p = p + bloc(adouci(sect(89, 148, 1.75, 2.52, 9), .05), 53.98, 54.43, .035, "noir_brillant", bas=.035).T(M) + bloc(adouci(sect(112, 143, 1.85, 2.44, 5), .08), 53.78, 54.02, .06, "noir_satin", bas=.06).T(M)
    for a, r_, z_ in ((95, 2.38, 53.98), (138, 2.26, 53.78)): p = p + (six_pans(.24, .13, fin="visserie", z0=.02) + P_([(-.01, .17), (.02, .17)], 12, "visserie")).T(M @ tra(*polaire(r_, a), z_) @ rot("X", 180))
    # deux capuchons rouge sombre couches bout a bout sous le carter avant [F] (vues 877 et 906) : raccord du fil qui va a la petite prise du demarreur
    a, b = V(13.95, 1.90, 54.05), V(12.0, 2.0, 54.25); N = repere(a, b - a); L = float(np.linalg.norm(b - a)); p = p + P_([(-.05, .17), (.03, .19)], 14, "cable_blanc").T(N)
    for z0, z1 in ((.03, L * .46), (L * .50, L)): p = p + P_([(z0, .20), (z1 - .05, .205), (z1, .175)], 14, "gaine_rouge", seuil=40).T(N)
    K = _prise_dem_alt(); X4 = lambda *q: (K @ np.array([*q, 1.0]))[:3]; u = .20
    return p + tige(L * .40, L * .56, .15, 12, "interieur_noir").T(N) + PM.fil_souple([b - norme(b - a) * .05, b + norme(b - a) * .5, V(11.45, 1.86, 54.75), V(10.2, 1.55, 55.9), V(9.05, 1.30, 57.2), V(8.72, 1.22, 58.4), V(8.45, 1.18, 60.3), V(8.0, 1.22, 62.1), V(7.85, 1.30, 62.7), X4(1.6, 0, 2.85 * u), X4(.95, 0, 2.85 * u)], .10, 10, "gaine_noire")[0] + PM.bride_coussin(V(8.72, 1.22, 58.4), (0, 0, 1), .10, (-1, 0, 0), lp=.62, l=.34, n=10, vis=False) + PM.bride_coussin(V(7.85, 1.30, 62.7), (0, 0, 1), .10, (-1, .1, 0), lp=.72, l=.34, n=10, vis=False)      # deux colliers : bord du boitier d'accessoires, collier du demarreur ; il passe sous le brin de la courroie etroite


R_ALT_DEM = 1.44                                   # fond de gorge de la petite poulie rainuree du demarreur-generateur
U_CLIM = np.array([.958, -.285, 0])                                                                                           # [F] le compresseur est tourne de 16,5 degres : U vers l'exterieur
W_CLIM = np.array([.285, .958, 0])                                                                                            # W vers le haut, perpendiculaire a la semelle de son support
def _clim(u, w, s):
    """Point du repere du compresseur : u vers l'exterieur, w vers le haut du support, station s."""
    return np.array([AXE_CLIM[0], AXE_CLIM[1], A_S - s]) + U_CLIM * u + W_CLIM * w


def _conge(a, b, n1, n2, r, fin, k=3):
    """Conge creux de rayon r pose dans l'angle rentrant a-b de deux faces de normales n1 et n2."""
    a, b, n1, n2 = (np.asarray(q, float) for q in (a, b, n1, n2)); H = []
    for i in range(k + 1):
        t = math.pi / 2 * i / k; d = r * (n1 * (1 - math.sin(t)) + n2 * (1 - math.cos(t))); H += [a + d, b + d]
    F = [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(k)]; H = np.array(H); l = float(np.linalg.norm(b - a))
    if np.cross(H[1] - H[0], H[3] - H[1]) @ (n1 + n2) < 0: F = [f[::-1] for f in F]
    g = lambda j: (l * (j % 2), .55 * r * (j // 2)); return garde_sens(Piece().ajoute(H, F, [[g(j) for j in f] for f in F], fin))


def _tete_hexa(plat, h, fin, ron=(), fr="acier_usine"):
    """Tete hexagonale chanfreinee sur ses rondelles ; ron : (rayon, epaisseur) de bas en haut, base en z = 0."""
    from pieces_moteur import plein
    p, z = Piece(), 0.0
    for r, e in ron: p = p + plein([(z, r), (z + e, r)], 14, fr); z += e
    return p + six_pans(plat, h, fin=fin, z0=z, deux_faces=True)


def _support_clim():
    """[F] Support du compresseur, usine d'une piece : semelle, mur a trois poches, deux oreilles ; cotes triangulees sur 865, 872 et 880."""
    from pieces_moteur import plein
    g = "or_support"; S1, S2 = 55.58, 56.57; n, u, ar = W_CLIM, U_CLIM, np.array([0, 0, -1.0]); X = repere(_clim(0, 0, 0), n, u); q = float                                   # X : x = u, y = station, z = w
    p = bloc(adouci([(1.27, q(54.10)), (1.92, q(54.10)), (2.54, q(55.45)), (2.54, q(57.52)), (2.54, q(57.96)), (1.62, q(57.96)), (1.27, q(57.45))], [.12, .30, .2, .1, .46, .44, .3], 15), 1.80, 1.96, .025, g, bas=.025).T(X)
    p = p + bloc(adouci([(q(54.97), 1.82), (q(57.36), 1.82), (q(57.36), 2.29), (q(54.97), 2.29)], [.0, .0, .26, .26], 15), 1.27, 1.45, .022, g, bas=.022).T(repere(_clim(0, 0, 0), u, ar))
    o = adouci([(1.30, 1.81), (1.30, 2.29), (1.86, 2.26), (2.34, 2.13), (2.72, 1.94), (3.04, 1.69), (3.25, 1.45), (3.32, 1.16), (3.12, .90), (2.84, .90), (2.66, 1.08), (2.56, 1.36), (2.44, 1.81)], [.0, .0, .5, .6, .7, .6, .35, .28, .22, .20, .2, .35, .0], 20)
    for s in (S1, S2):
        p = p + bloc(o, -.10, .10, .022, g, bas=.022).T(repere(_clim(0, 0, s), (0, 0, 1), u))
    p = p + extrusion(adouci([(1.44, 1.72), (1.44, 1.93), (2.34, 1.955), (2.47, 2.00), (2.555, 1.95), (2.555, 1.34), (2.42, 1.27), (2.10, 1.42), (1.80, 1.72)], [0, 0, .1, .03, .05, .06, .12, .3, .1]), -(S2 - S1 - .2) / 2, (S2 - S1 - .2) / 2, fin=g).T(repere(_clim(0, 0, (S1 + S2) / 2), (0, 0, 1), u))       # face verticale entre les oreilles
    for s0, s1, f0, f1 in ((55.02, S1 - .10, 0, 1), (S1 + .10, S2 - .10, 1, 1), (S2 + .10, 57.32, 1, 0)):                       # conges des trois poches
        p = p + _conge(_clim(1.45, 1.96, s0), _clim(1.45, 1.96, s1), u, n, .15, g)
        for s, d, ok in ((s0, ar, f0), (s1, -ar, f1)):
            if ok: p = p + _conge(_clim(1.45, 1.96, s), _clim(2.44, 1.96, s), d, n, .11, g) + _conge(_clim(1.45, 1.96, s), _clim(1.45, 2.24, s), d, u, .15, g)
    # vis de fixation et leur trait rouge de controle, axe des oreilles et son ecrou crenele
    p = p + _tete_hexa(.53, .21, "acier_usine", ((.32, .05), (.30, .05))).T(repere(_clim(2.09, 1.96, 57.48), n, u)) + _tete_hexa(.53, .20, "acier_usine", ((.31, .05),)).T(repere(_clim(1.53, 2.02, 54.67), n, (.9, 0, -.4)))
    N = repere(_clim(2.09, 1.96, 57.48), n, (-.5, .15, .85)); p = p + boite((.05, .27), (-.035, .035), (.305, .318), "rouge_vif").T(N) + boite((.275, .29), (-.035, .035), (.09, .30), "rouge_vif").T(N) + boite((.29, .50), (-.035, .035), (-.005, .012), "rouge_vif").T(N)
    M = repere(_clim(2.96, 1.27, 0), (0, 0, -1), n); p = p + tige(55.3, 56.95, .185, 14, "acier_usine", 0).T(M) + (_tete_hexa(.50, .20, "cadmium_jaune", ((.31, .05), (.29, .04)))).T(rot("X", 180)).T(tra(0, 0, S1 - .10)).T(M)
    z = S2 + .10; e = plein([(z, .30), (z + .05, .30)], 14, "acier_usine") + six_pans(.50, .24, fin="cadmium_jaune", z0=z + .05) + plein([(z + .28, .235), (z + .30, .235)], 12, "cadmium_jaune")
    for i in range(6): e = e + bloc([(.13, -.072), (.225, -.082), (.225, .082), (.13, .072)], z + .29, z + .43, .02, "cadmium_jaune").T(rot("Z", 60 * i))                            # creneaux
    f = [(z + .29, .125)] + [(z + .30 + .035 * i + d, r) for i in range(7) for d, r in ((0, .125), (.018, .145))] + [(z + .585, .125), (z + .61, .10)]
    return p + (e + plein(f, 9, "bronze", seuil=70) + tige(-.27, .27, .028, 5, "inox", 0).T(tra(0, 0, z + .37) @ rot("Y", 90) @ rot("X", 30))).T(M)


def cables_clim():
    """Prise creme de l'embrayage du compresseur et cables noirs qui passent au-dessus de son etiquette [F] ; chacun entre dans le carter par un passe-fil."""
    import pieces_moteur as PM
    N = repere(V(7.30, 13.10, 56.98), (-.75, .45, .48)); p = PM.plein([(-.40, .09), (-.15, .115), (-.13, .145), (.04, .15), (.20, .10)], 11, "mastic_creme", seuil=40).T(N) + PM.fil_souple([V(7.18, 13.17, 56.90), V(7.05, 13.25, 56.82), V(6.90, 13.30, 56.76), V(6.80, 13.20, 56.78), V(6.77, 13.02, 56.88), V(6.78, 12.60, 57.0)], .06, 7, "gaine_noire", .2)[0]
    q, X = PM.fil_souple([V(7.33, 13.08, 56.96), V(7.55, 13.02, 57.14), V(7.95, 12.94, 57.50), V(8.40, 12.88, 58.12), V(8.60, 12.86, 58.75), V(8.62, 12.80, 59.32), V(8.60, 12.36, 59.76), V(8.40, 11.85, 59.88), V(8.10, 11.45, 59.90)], .075, 8, "gaine_noire", .3)
    d = _depuis(X, V(8.55, 12.87, 58.60)); p = p + q + PM.gaine_sur(X, d - .22, d + .20, .075, "cable_blanc", 10, .02)
    u, n, ar = U_CLIM, W_CLIM, np.array([0, 0, -1.0]); c_ = _clim(1.20, 2.018, 53.27); a = c_ + n * .20; b = a + np.array([.0, .10, 0]) + ar * .98 + u * (-.10); d = norme(b - a - n * .06); k = a + n * .17 + d * .80
    p = p + PM.fil_souple([k, k + d * .35, V(8.75, 12.62, 55.2), V(8.40, 12.94, 55.93), V(7.70, 13.40, 56.52), V(7.12, 13.60, 56.72), V(6.88, 13.55, 56.90), V(6.80, 13.28, 56.98), V(6.78, 12.40, 57.00)], .085, 10, "gaine_noire", .35)[0]
    f = [(-.10, .19), (.06, .19), (.13, .115)]; return p + PM.plein(f, 11, "gaine_noire").T(repere(V(6.78, 12.67, 57.00), (0, 1, 0))) + PM.plein(f, 11, "gaine_noire").T(repere(V(8.42, 11.88, 59.88), (.62, .78, 0)))


def compresseur_clim():
    """Compresseur de climatisation [F] : la courroie large l'entraine par son embrayage. Carter coule clair et lisse, support dore usine d'une piece, languette du connecteur, capuchon rouge couche."""
    import pieces_moteur as PM
    M = _axe(AXE_CLIM, -1.6); f = "alu_coule"; e = S_COURROIES[0] + 1.6; n, u, ar = W_CLIM, U_CLIM, np.array([0, 0, -1.0]); P_ = PM.plein
    # corps : dessus rond de R 2.55, flanc a pans sous le support ; epaule avant arrondie
    c = [(2.55 * math.sin(math.radians(t)), 2.55 * math.cos(math.radians(t))) for t in np.linspace(-100, 28, 19)] + [(1.24, 2.12), (1.24, 1.79), (1.70, 1.70), (1.80, 1.45), (1.78, .74), (2.10, .68), (2.10, .50), (1.76, .40), (1.78, -.8), (1.60, -1.7), (1.05, -2.25), (.2, -2.45), (-1.0, -2.3), (-1.9, -1.7), (-2.4, -1.05)]; c = np.array(c); H = []
    for s, k in ((53.82, .62), (53.84, .74), (53.92, .84), (54.06, .92), (54.24, .97), (54.46, 1.0), (56.4, 1.0), (57.95, 1.0), (58.02, .985), (58.05, .96)): H.append([_clim(x * k, y * k + .10 * (1 - k), s) for x, y in c])
    p = _support_clim() + loft(H, f, bouts=(True, True)) + P_([(59.60, 1.5), (59.73, 2.01), (60.13, 2.02), (60.18, 1.92), (60.60, 1.90), (61.05, 1.96), (61.095, 1.91), (61.15, 2.00), (61.46, 2.00), (61.47, 1.84), (61.72, 1.80)], 42, f, seuil=32).T(M)
    # colonnes des deux vis du support, bout de vis brun ; semelle de la colonne arriere
    for a, s, r, b in ((1.53, 54.67, .34, -2.35), (2.09, 57.48, .44, -2.45)): p = p + P_([(b, r - .06), (b + .06, r), (1.80, r)], 20, f, seuil=40).T(repere(_clim(a, 0, s), n, u))
    p = p + P_([(-.26, .12), (-.14, .16), (-.12, .25), (.02, .27)], 10, "bronze").T(repere(_clim(1.53, -2.36, 54.67), n, u)) + bloc(adouci([(1.0, -2.5), (2.02, -2.5), (2.02, 1.55), (1.0, 1.55)], .12), -.30, .30, .06, f, bas=.06).T(repere(_clim(0, 0, 57.80), (0, 0, 1), u)) + bloc(rect(1.05, .55, .06), 0, .34, .03, "boitier_beige").T(repere(_clim(2.02, -2.82, 57.50), n, ar))
    # trois bossages arriere, chacun coupe par le plan de joint [F] ; vis a six pans creux
    for i, (x, y, s0, s1) in enumerate(((8.98, 12.07, 57.76, 58.72), (9.42, 11.54, 57.98, 58.70), (9.69, 10.96, 57.96, 58.67))):
        d = norme(np.array([x - AXE_CLIM[0], y - AXE_CLIM[1], 0])); N = repere(np.array([x, y, A_S]), (0, 0, -1), d)
        for z0, z1 in ((s0, s1 - .50), (s1 - .47, s1)): p = p + bloc(enveloppe([(0, 0, .225), (-.70, 0, .33)], 14), z0, z1, .04, f).T(N)
        p = p + tige(s1 - .52, s1 - .45, .205, 12, "alu_sable", 0).T(N) + ((_tete_hexa(.36, .17, "visserie", ((.21, .04),)) + tige(.20, .33, .09, 7, "visserie", 0)).T(N @ tra(0, 0, s1)) if i != 1 else (PM.anneau(s1 - .02, s1 + .035, .10, .155, 12, "acier_usine") + tige(s1 - .02, s1 + .005, .11, 8, "interieur_noir", 0)).T(N))
    # raccords du dessus : cone et raccord vers les durites roses
    p = p + bloc(rect(1.5, 1.3, .3, 0, 0), .20, .72, .14, f).T(repere(V(6.85, 11.95, 57.6), (0, 1, 0), (0, 0, -1))) + P_([(.50, .62), (.70, .60), (1.35, .34), (1.42, .24)], 20, f, seuil=40).T(repere(V(6.75, 12.0, 57.62), (-.06, 1, .10)))
    p = p + bloc(rect(1.1, 1.0, .25), .30, .66, .10, f).T(repere(V(7.0, 11.9, 58.75), (0, 1, 0), (0, 0, -1))) + (P_([(0, .36), (.41, .35)], 16, "alu_brut") + six_pans(.62, .26, fin="nickel", z0=.40) + P_([(.66, .27), (.84, .25)], 12, "nickel")).T(repere(V(7.0, 12.62, 58.75), (0, 0, -1)))
    p = p + revolution([(-.35, .74), (-.34, .90), (.10, .90), (.11, .74)], 26, "alu_brut", ferme=True).T(repere(V(7.95, 10.6, 53.80), (0, 0, 1)))        # raccord avant, ou arrive la grande gaine rouge
    # poulie large et son embrayage : bande plate, gorges de bord, plateau noir a six vis dont une au trait rouge [V] (865)
    p = p + P_([(61.75, 2.12), (61.81, 2.20), (62.00, 2.20), (62.035, 2.15), (62.07, 2.20), (62.13, 2.10), (e + .46, 2.10), (e + .49, 2.20), (e + .56, 2.20), (e + .595, 2.15), (e + .63, 2.21), (e + .76, 2.21), (e + .81, 2.13), (e + .81, 1.2), (e + .97, 1.2), (e + .97, 2.10), (e + 1.02, 2.16), (e + 1.08, 2.12)], 46, "noir_brillant", seuil=30).T(M)
    p = p + P_([(e + 1.06, .58), (e + 1.20, .55), (e + 1.29, .30)], 20, "noir_brillant", seuil=40).T(M) + six_pans(.46, .16, fin="inox", z0=e + 1.27).T(M) + boite((-.04, .04), (.02, .235), (e + 1.42, e + 1.445), "rouge_vif").T(M) + aux(PM.tete_vis(.165, 9, "inox"), [polaire(1.95, a) for a in (52, 172, 292)], e + .81).T(M)
    p = p + somme([bloc(adouci([(.52, -.17), (1.36, -.23), (1.36, .23), (.52, .17)], [.05, .20, .20, .05], 30), e + 1.05, e + 1.13, .02, "noir_satin").T(M @ rot("Z", 120 * i)) for i in range(3)])                 # lames de rappel du plateau
    p = p + aux(P_([(-.02, .17), (.03, .17)], 10, "inox") + PM.tete_vis(.135, 8, "inox").T(tra(0, 0, .03)), [polaire(1.05, 120 * i) for i in range(3)], e + 1.13).T(M)
    # languette de tole qui porte le connecteur, serree sous la vis avant ; son bout arriere est releve [F]
    X = repere(_clim(0, 0, 0), n, u); q = float
    p = p + bloc(adouci([(1.02, q(52.66)), (1.70, q(52.66)), (1.96, q(53.50)), (2.18, q(54.50)), (2.30, q(55.10)), (2.24, q(55.45)), (1.50, q(55.46)), (1.50, q(54.95)), (1.10, q(54.3))], [.08, .10, .4, .4, .2, .16, .05, .05, .2], 15), 1.962, 2.018, .012, "or_verin", bas=.0).T(X) + _conge(_clim(1.50, 2.018, 55.44), _clim(2.10, 2.018, 55.44), -ar, n, .09, "or_verin")
    # plaque isolante jaune, borne et capuchon rouge couche vers l'arriere, cable noir
    c_ = _clim(1.20, 2.018, 53.27); x = norme(U_CLIM * .48 + ar * .877); N = repere(c_, n, x); p = p + bloc(rect(.86, .84, .06), 0, .035, .01, "acier_sombre").T(N) + bloc(rect(.84, .82, .06), .035, .115, .015, "jaune_vif").T(N) + aux(PM.tete_vis(.075, 8), [(-.33, .30), (.33, -.30)], .115).T(N)
    a = c_ + n * .20; b = a + np.array([.0, .10, 0]) + ar * .98 + u * (-.10); d = norme(b - a - n * .06); C = a + n * .11
    p = p + P_([(.0, .335), (.07, .335), (.17, .27), (.30, .235), (.40, .16)], 16, "rouge_vif", seuil=50).T(repere(c_ + n * .115, n, x)) + P_([(-.24, .10), (-.10, .20), (.10, .215), (.45, .19), (.74, .155), (.84, .235), (.93, .24), (.97, .12)], 15, "rouge_vif", seuil=50).T(repere(C + n * .06, d))
    # connecteur sous la languette : bague bleue, bague moletee, serre-cable a deux vis, gaine noire et lien bleu ; son cable rejoint la branche de la tresse sous un manchon noir ferme
    N = repere(_clim(1.30, 1.96, 53.24), -n, ar); p = p + P_([(-.02, .30), (.10, .30), (.10, .34), (.26, .34)], 16, "nylon_bleu").T(N) + PM.molette(.25, .66, .385, 14, .07, .02, "nickel").T(N) + P_([(.64, .35), (.86, .35), (.92, .29), (.98, .29), (.99, .37), (1.26, .37), (1.36, .24), (1.60, .20)], 15, "nickel", seuil=30).T(N)
    p = p + aux(tige(-.32, .32, .062, 6, "acier_usine", 0).T(rot("Y", 90)), [(0, .14), (0, -.14)], 1.52).T(N) + aux(PM.tete_vis(.09, 7).T(rot("Y", 90)), [(.32, .14), (.32, -.14)], 1.52).T(N)
    k = (N @ np.array([0, 0, 1.55, 1]))[:3]; b = V(9.70, 9.80, 53.70)
    return p + PM.fil_souple([k, k - n * .42, V(8.62, 9.42, 53.40), V(9.10, 9.16, 53.58), b + np.array([.03, -.42, .02])], .105, 10, "gaine_noire", .25)[0] + PM.attache(k - n * .30, n, .105, u) + P_([(-.06, .11), (.0, .155), (.55, .165), (.62, .14)], 11, "gaine_noire").T(repere(b, (.11, -.99, .04)))


CONTOUR_BIELLE = [(11.52, 9.72), (12.12, 10.12), (12.52, 9.60), (12.98, 9.29), (13.70, 9.04), (14.45, 8.80), (15.15, 8.48), (15.62, 8.14), (15.93, 7.80), (16.09, 7.48), (16.13, 7.18), (16.07, 6.98), (15.94, 6.91), (15.80, 6.98), (15.58, 7.18), (15.30, 7.50), (14.95, 7.90), (14.55, 8.20), (13.60, 8.44), (12.50, 8.64), (11.72, 8.84), (11.38, 9.05), (11.42, 9.40)]
POCHE_BIELLE = [(11.98, 9.58), (12.36, 9.28), (12.96, 9.05), (13.66, 8.86), (14.40, 8.62), (15.06, 8.30), (15.52, 7.96), (15.80, 7.62), (15.88, 7.36), (15.70, 7.33), (15.44, 7.60), (15.06, 8.02), (14.62, 8.33), (13.64, 8.58), (12.54, 8.78), (11.82, 8.98), (11.56, 9.14), (11.66, 9.44)]
def bras_tendeur():
    """Bielle vert clair en S [F], entre les oreilles du support et celle de l'alternateur : elle regle la tension de la courroie de l'alternateur. Tete fendue serree par une vis, coude a angles vifs, bras a deux evidements a fond gris, bout arrondi."""
    from pieces_moteur import plein
    f = "vert_pale"; X = repere(_clim(0, 0, 0), (0, 0, 1), U_CLIM); s0, s1, g0, g1 = 55.78, 56.30, 56.94, 57.55
    # tete : elle entoure l'axe ; fente au-dessus de l'axe, vis verticale brune a trait rouge
    p = bloc(adouci([(2.60, 1.04), (2.60, 1.72), (3.66, 1.78), (3.72, 1.10), (3.42, .84), (2.86, .86)], [.22, .03, .04, .10, .10, .25]), -s1, -s0, .025, f, bas=.025).T(X) + bloc([(2.98, 1.535), (3.70, 1.535), (3.70, 1.557), (2.98, 1.557)], -s1 - .006, -s0 + .006, 0, "interieur_noir").T(X)
    N = repere(_clim(3.24, 1.755, 56.03), norme(W_CLIM - .056 * U_CLIM), (.3, 0, -.95)); p = p + _tete_hexa(.50, .22, "bronze", ((.30, .045),), "bronze").T(N)
    p = p + bloc(rect(.40, .075, .02), .264, .272, 0, "rouge_vif").T(repere((N @ np.array([0, 0, 0, 1]))[:3], N[:3, 2], U_CLIM) @ tra(.09, 0, 0)) + bloc(rect(.075, .40, .02), 0, .006, 0, "rouge_vif").T(repere(_clim(3.70, 1.60, 56.03), norme(U_CLIM + .05 * W_CLIM), (0, 0, -1)))
    # bras inferieur : deux ames ajourees de part et d'autre d'un fond gris
    Y = repere(np.array([0, 0, A_S]), (0, 0, -1), (-1, 0, 0)); T_ = lambda c: [(-x, y) for x, y in c]; c, t = T_(CONTOUR_BIELLE), T_(adouci(POCHE_BIELLE, .06)); m = (g0 + g1) / 2
    p = p + bloc(c, m + .10, g1, .025, f, trous=[t]).T(Y) + bloc(T_(CONTOUR_BIELLE)[::-1], -(m - .10), -g0, .025, f, trous=[t]).T(Y @ np.diag([1.0, 1, -1, 1])) + extrusion(t, m - .10, m + .10, fin="gris_boitier").T(Y)
    p = p + extrusion(c, m - .101, m + .101, [t], f).T(Y)
    # bras superieur : de la tete au coude, faces planes
    H = []
    for o_, i_, za, zb in ((_clim(3.60, 1.50, 0), _clim(3.28, .94, 0), s0 + .012, s1 - .012), (_clim(3.71, 1.48, 0), _clim(3.40, .86, 0), s0 + .012, s1 - .012), ((12.12, 10.12, 0), (11.52, 9.72, 0), g0, g1), ((12.20, 9.98, 0), (11.50, 9.55, 0), g0 + .03, g1 - .03)):
        A_, B_, C_, D_ = (np.array([q[0], q[1], A_S - z]) for q, z in ((o_, za), (o_, zb), (i_, zb), (i_, za))); r = []
        for a, b, e in ((D_, A_, B_), (A_, B_, C_), (B_, C_, D_), (C_, D_, A_)): r += [b + norme(a - b) * .03, b + norme(e - b) * .03]
        H.append(r)
    p = p + loft(H, f, bouts=(True, True))
    return p + plein([(g1 - .02, .27), (g1 + .12, .27)], 14, "acier_sombre").T(repere(np.array([15.76, 7.24, A_S]), (0, 0, -1)))      # rondelle epaisse entre le pied et l'oreille


def courroies():
    """Courroies : la large, plate, mene le compresseur de climatisation ; l'etroite, devant elle, l'alternateur de secours."""
    p = Piece()
    for c, r, rd, s, l, e in ((AXE_CLIM, 2.12, 2.57, S_COURROIES[0] - .04, .47, .13), (AXE_ALT, 1.18, R_ALT_DEM, S_COURROIES[1], .20, .15)):
        a = [(*AXE_DEM, rd), (*c, r)]; p = p + garde_sens(bloc(enveloppe([(x, y, q + e) for x, y, q in a], 44), A_S - s - l, A_S - s + l, .022, "gaine_noire", bas=.022, trous=[enveloppe(a, 44)[::-1]]))
    return p


def demarreur_generateur():
    """Demarreur-generateur, sur la semelle gauche du boitier d'accessoires : il lance la turbine, puis fournit le courant de bord. Devant lui, sur le meme axe, la poulie cannelee de l'alternateur puis la large poulie du compresseur. Bornier a quatre goujons, cloisons isolantes et deux capuchons rouges ; deux prises sur le dessus pour les petites tresses vertes, une au flanc pour le fil de l'alternateur de secours."""
    import pieces_moteur as PM
    M = repere(pe(*AXE_DEM, 0), (0, 0, -1), (0, 1, 0)); g = [(59.60, 1.42), (59.63, 1.47), (59.68, 1.47)]; P_ = PM.plein; X4 = lambda *q: (M @ np.array([*q, 1.0]))[:3]
    for i in range(7):                                                                                                        # sept gorges argent brillant [F] (vue 877)
        g += [(59.725 + .112 * i, 1.375), (59.780 + .112 * i, 1.49)]
    p = P_(g + [(60.50, 1.40), (60.52, 1.50), (60.60, 1.48)], 34, "alu_brut", seuil=20).T(M) + P_([(60.62, 2.55), (60.63, 2.66), (60.65, 2.70), (60.67, 2.70), (60.69, 2.55), (61.66, 2.55), (61.68, 2.70), (61.74, 2.68), (61.80, 2.1), (63.48, 2.0)], 40, "acier_sombre", seuil=30).T(M)
    # collier en V qui serre le demarreur sur son adaptateur : gorge, bande, deux tourillons, vis en T et ecrou
    N = repere(X4(0, 0, 63.95), (0, 0, -1), (.2, 1, 0)); f = "inox"
    p = p + revolution([(-.25, 2.50), (-.25, 2.66), (-.13, 2.84), (.13, 2.84), (.25, 2.66), (.25, 2.50)], 36, f, seuil=25, ferme=True).T(N) + PM.anneau(-.09, .09, 2.83, 2.89, 36, f).T(N)
    p = p + somme([boite((2.80, 3.10), (c * .25 - .05, c * .25 + .05), (-.12, .12), f).T(N) for c in (1, -1)]) + (tige(-.42, 1.05, .06, 7, "acier_usine", 0) + six_pans(.27, .16, fin="visserie", z0=.32) + P_([(-.40, .12), (-.30, .12)], 8, f)).T(N @ tra(3.0, 0, 0) @ rot("X", -90))
    # corps d'acier peint, huit vis de poles, bague avant
    p = p + P_([(63.6, 2.0), (63.75, 2.62), (64.2, 2.72), (64.25, 2.95), (64.5, 3.02), (68.4, 3.02), (68.5, 2.94)], 44, "peinture_noire", seuil=25).T(M)
    for a in (35, 80, 125, 215):
        for e in (65.75, 67.7): p = p + (P_([(-.03, .17), (.045, .16)], 10, "visserie") + boite((-.10, .10), (-.018, .018), (.03, .048), "interieur_noir")).T(repere(X4(*polaire(3.02, a), e), M[:3, :3] @ np.array([*polaire(1, a), 0]), (0, 0, 1)))
    p = p + aux(PM.boulon(.17, tige_=0, rondelle=False).T(rot("X", 180)), [polaire(2.80, 45 * i + 10) for i in range(8)], 64.24).T(M)
    # flasque arriere : douze ouies vraies entre deux couronnes, fond sombre
    al = "alu_brut"; p = p + P_([(68.45, 2.84), (69.35, 2.84)], 20, "interieur_noir").T(M) + revolution([(68.46, 2.80), (68.46, 3.02), (68.50, 3.05), (68.66, 3.05), (68.66, 2.80)], 44, al, seuil=30, ferme=True).T(M) + P_([(69.22, 2.90), (69.23, 3.04), (69.34, 3.05), (69.42, 2.90), (69.45, 2.5), (69.9, 2.2), (70.45, 1.4)], 44, al, seuil=30).T(M)
    s = [polaire(3.035, a) for a in (-6, 0, 6)] + [polaire(2.78, a) for a in (6, 0, -6)]; p = p + somme([extrusion(s, 68.64, 69.26, fin=al).T(M @ rot("Z", 30 * i)) for i in range(12)]) + aux(PM.tete_vis(.14, 6), [polaire(2.70, 45 * i) for i in range(8)], 69.43).T(M)
    # adaptateur vert de la semelle (couronne pleine et ses vis) et petit carter beige, visibles entre l'alternateur et le caisson
    p = p + P_([(57.75, 3.85), (59.10, 3.74), (59.30, 3.62), (59.38, 3.42)], 44, "vert_fonderie", seuil=30).T(M) + aux(PM.creuse(.17), [polaire(3.0, 45 * i + 20) for i in range(8)], 59.37).T(M)
    p = p + bloc(adouci([(6.2, 3.3), (8.35, 3.3), (8.35, 5.15), (6.2, 5.6)], .30, 30), 58.10, 59.62, .12, "boitier_beige").T(np.array([[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, -1, A_E], [0, 0, 0, 1.0]])) + aux(PM.creuse(.13), [(8.05, -3.6), (8.05, -4.85), (6.6, -5.1)], 59.62).T(np.array([[1, 0, 0, 0], [0, -1, 0, 0], [0, 0, -1, A_E], [0, 0, 0, 1.0]]))
    # bornier lateral : socle isolant, cloisons entre les bornes, goujons ; les deux bornes positives ont un capuchon rouge, les deux autres montrent leur ecrou
    N, G = _bornes_demarreur(); n = "noir_satin"; p = p + bloc(rect(3.1, 2.0, .2, pas=45), 2.6, 3.35, .06, n).T(N) + somme([boite((x - .04, x + .04), (-.55, .92), (3.30, 3.76), n).T(N) for x in (-.735, 0, .735)]) + aux(PM.creuse(.11), [(x, -.78) for x in (-1.3, 1.3)], 3.35).T(N)
    for i, K in enumerate(G):
        if i in (0, 2): p = p + PM.capuchon(.35, .66, "silicone_rouge", 14, .23 if i < 2 else .20, 45).T(K @ rot("Z", 90))
        else: p = p + tige(-.05, .66, .13, 9, "cuivre").T(K) + PM.boulon(.25, .20, 0).T(K @ tra(0, 0, .068)) + P_([(.32, .15), (.38, .14)], 9, "rouge_vif").T(K)
    K = _prise_dem_alt(); p = p + PM.fiche(.20, .10, 11, vis=False, coudee=.95, fine=False).T(K)
    return p + bloc(rect(1.9, 1.2, .1), 2.90, 3.05, .015, "plaque_grise").T(repere(X4(0, 0, 66.4), (.98, -.2, 0), (0, 0, -1)))


# ================================================================== durites et harnais du compartiment
def _embase(q, d, r_, f="inox", vis="visserie"):
    """Collerette vissee qui recoit une gaine, axe d : bague fermee, bec a bourrelet sous la gaine, six vis ; vis=None : sans vis, pour les bouts que personne ne voit."""
    p = _anneau([(-.03, r_ - .10), (-.03, r_ + .50), (.09, r_ + .50), (.11, r_ + .48), (.12, r_ + .08), (.17, r_ + .04), (.60, r_ + .04), (.62, r_ - .10)] if vis else [(-.03, r_ - .10), (-.03, r_ + .42), (.10, r_ + .42), (.12, r_ + .04), (.60, r_ + .04), (.62, r_ - .10)], 20 if vis else 16, f)
    return (p + aux(six_pans(.22, .10, fin=vis), [polaire(r_ + .31, 60 * i + 30) for i in range(6)], .10) if vis else p).T(repere(q, d))


def _pres(P, q):
    """Distance, le long de la polyligne P, du sommet le plus proche du point q."""
    return float(longueur(P)[int(np.argmin(np.linalg.norm(P - np.asarray(q), axis=1)))])


def _helice(points, r, pas, saillie, n, fin, crete, lp=.36):
    """Gaine souple presque lisse a spire fine : une helice continue de pas constant ; fin : corps, crete : spire (largeur lp du pas)."""
    P = souple(points, .4); L = longueur(P); k = max(4, int(L[-1] / pas) - 1); pas = L[-1] / (k + 1); f_ = (0.0, 1 - lp, 1 - lp / 2); V_, F, UV, m = [], [], [], []
    T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; x = np.array([0, 1.0, 0]) if abs(T[0][1]) < .9 else np.array([1.0, 0, 0]); X = []
    for t in T:
        x = norme(x - (x @ t) * t); X.append(x)
    X = np.array(X); at = lambda A, d: np.array([np.interp(d, L, A[:, i]) for i in range(3)]); per = 2 * math.pi * r
    for i in range(3 * k + 1):
        for j in range(n):
            d = pas * (i // 3 + f_[i % 3] + j / n); q, t, x = at(P, d), norme(at(T, d)), at(X, d); x = norme(x - (x @ t) * t); y = np.cross(t, x); a = 2 * math.pi * j / n; V_.append(q + (x * math.cos(a) + y * math.sin(a)) * (r + (saillie if i % 3 == 2 else 0)))
    for i in range(3 * k + 1):
        b = i // (3 * max(1, int(9.0 / pas))); w = lambda i_, j_: pas * (i_ // 3 + f_[i_ % 3] + j_ / n) - b * int(9.0 / pas) * pas
        for j in range(n):
            a1, a2 = (i * n + j, i * n + j + 1) if j < n - 1 else (i * n + j, (i + 3) * n); b1, b2 = a1 + n, a2 + n                 # la derniere colonne rejoint la premiere un pas plus loin
            if max(a2, b2, b1) < len(V_):
                F.append((a1, a2, b2, b1)); UV.append([(per * j / n + 100 * b, w(i, j)), (per * (j + 1) / n + 100 * b, w(i, j + 1)), (per * (j + 1) / n + 100 * b, w(i + 1, j + 1)), (per * j / n + 100 * b, w(i + 1, j))]); m.append(fin if i % 3 == 0 else crete)
    p = Piece().ajoute(np.array(V_), F, UV, fin); p.m = m; return p


NAPPE_BOUCHE = (V(13.05, -4.85, 40.25), np.array([-.161, .766, -.625]))      # [V] centre et normale de la levre du pavillon


NAPPE = [V(13.30, -5.92, 40.05), V(13.40, -5.92, 41.0), V(13.48, -5.95, 42.3), V(13.66, -6.18, 43.7), V(14.05, -6.62, 45.5), V(14.9, -7.70, 47.9), V(16.1, -9.4, 50.3), V(17.5, -10.6, 53.2), V(18.8, -10.9, 57.5), V(19.1, -10.9, 64.0), V(19.3, -11.35, 68.0), V(19.3, -11.9, 70.9)]      # [V] axe de la gaine creme du bas a gauche


def tresses_avant():
    """Faisceaux electriques du flanc gauche, chacun d'un connecteur a l'autre : grosse tresse verte (du connecteur tenu a l'arceau, cote droit, jusqu'a la reserve de cable et au manchon etiquete du coin arriere), ses branches (actionneur, vanne carree, alternateur, compresseur), fil de la sonde du clapet, nappe du bas (conduit creme, cables noirs rayes, conduit vert) et leur boitier de jonction. Rend (cables, petites pieces)."""
    import pieces_moteur as PM
    h, n_, vt, H = Piece(), Piece(), "tresse_verte", _struts(1)["haut"]; S_ = lambda s, phi, d: _sur_bras(H, s, phi, d); F = PM.fil_souple; X4 = lambda M, *p: (M @ np.array([*p, 1.0]))[:3]
    # grosse tresse : [V] couchee contre l'arceau puis le bras superieur, prise dans les memes liens ; apres le montant elle se releve d'equerre, entre dans un manchon gris a bague blanche (865) et finit a la cloison
    q, P = F(_grosse_tresse(), R_TRESSE, 14, vt, rmin=.62); h = h + q; d = _depuis(P, V(16.52, 11.80, 65.02))
    h = h + PM.gaine_sur(P, d, d + 1.72, R_TRESSE, "gaine_noire", 14, .045, [(0, .030), (.22, .062), (.38, .040), (.56, .066), (.76, .042), (1, .036)]) + PM.gaine_sur(P, d + .16, d + .28, R_TRESSE + .044, "cable_blanc", 14, .010)
    # bout avant, cote droit : fiche, plaque tenue a l'arceau par un collier, fiche coudee et cable blanc qui rejoint le grand faisceau du moteur [E]
    d = norme(P[0] - P[1]); r = .40; o = P[0] + d * (PM.L_FICHE * r - .04); q, t, _ = _arc(187.5); w = q - o; w = w - (w @ d) * d; K = repere(o, -d, w); K2 = repere(o + d * .09, d, (0, 0, 1)); h = h + PM.fiche(r, R_TRESSE, 16, lien=True).T(K) + PM.fiche(r, .165, 12, coudee=1.55, fine=False).T(K2); a = float(np.linalg.norm(w))
    n_ = n_ + bloc(enveloppe([(0, 0, .56), (a - R_TUBE + .02, 0, .30)], 14), -.09, 0, 0, "inox").T(K) + PM.anneau(-.30, .30, R_TUBE + .003, R_TUBE + .05, 20, "inox").T(repere(q, t)); f = X4(K2, 1.50, 0, 2.85 * r)
    q, W = F([f, f + np.array([0, 0, .7]), V(-11.55, -3.75, 30.6), V(-10.85, -3.75, 28.0), V(-10.30, -3.45, 25.9), V(-10.16, -2.80, 25.08), V(-9.95, -2.10, 24.72), V(-9.94, -1.10, 24.71)], .165, 12, "cable_blanc", .6); h = h + q + balaye(np.array([V(-9.86, -2.42, 24.62), V(-9.87, -2.27, 24.64), V(-9.91, -1.60, 24.68), V(-9.94, -.98, 24.71), V(-9.94, -.82, 24.71)]), [.40, .49, .47, .43, .35], 14, "gaine_noire", lg=10.5)   # il se fond dans le grand faisceau sous un manchon noir
    # branche de l'actionneur : elle sort par le bout de la gaine noire du connecteur, se couche en travers du bras et rejoint la tresse sous un lien noir [V] (865 (655, 510), 892, 906)
    N = _repere_connecteur(); a0 = _l(N, 0, 0, 3.02); a1 = _l(N, 0, .02, 3.75); nd = au_long(P, _pres(P, S_(53.75, 55, 1.0)))
    q, P1 = F([a0, a1, S_(51.15, -90, .85), S_(52.1, -66, .83), S_(52.95, -34, .83), S_(53.45, 2, .88), nd[0] + np.array([.11, .19, -.10])], .13, 12, vt, .35, 7, 6.0); h = h + q + PM.gaine_sur(P1, .0, .55, .13, "gaine_noire", 10, .035)
    c_ = lambda e: enveloppe([(0, 0, R_TRESSE + e), (.24, 0, .15 + e)], 10); n_ = n_ + garde_sens(extrusion(c_(.03), -.11, .11, [c_(.002)], "gaine_noire").T(repere(nd[0], nd[1], P1[-1] - nd[0]))) + boite((-.02, .12), (-.10, .10), (-.10, .10), "gaine_noire").T(repere(nd[0], nd[1], (0, 1, 0)) @ tra(R_TRESSE, 0, 0))
    # branche de la vanne carree : de la tresse, par-dessus le bras, devant puis derriere et sous le boitier de l'actionneur [V] (872, 880, 906) ; gaine noire pres du connecteur
    M, o, d = _cable_vanne_carree(); q = _l(M, *(o + d * .80)); d = _d(M, *d); T_ = au_long(P, _pres(P, S_(43.0, 42, 1.0)))[0]
    q, X = F([q, q + d * .55, V(15.95, 5.32, 41.35), V(15.6, 5.73, 42.65), V(14.7, 5.86, 43.05), V(14.1, 6.45, 42.7), V(13.98, 7.0, 41.75), S_(41.1, -62, .80), S_(41.6, -24, .79), S_(42.25, 8, .80), T_ + np.array([.05, .36, .20]), T_ + np.array([-.05, .34, -.25]), au_long(P, _pres(P, T_) + .85)[0]], .125, 12, vt, .35, 7, 6.0)
    h = h + q + PM.gaine_sur(X, .0, 1.55, .125, "gaine_noire", 12, .05, [(0, .035), (.03, .05), (.36, .05), (.40, .025), (1, .015)]); a, t = au_long(P, _pres(P, T_)); n_ = n_ + _lien_commun(X, a, t, R_TRESSE + .012, .13, tete=20)
    # branche de l'alternateur : elle quitte la tresse sous un lien, descend derriere le bras (qui a recule de 0,5 in vers le moteur) puis file vers la cloison
    a, t = au_long(P, _pres(P, S_(53.05, 75, .9))); a2, _ = au_long(P, _pres(P, S_(53.75, 60, .9)))
    P2 = _branche_alternateur(P); h = h + balaye(P2, .19, 12, vt, lg=10.5)
    n_ = n_ + _lien_commun(P2, a, t, R_TRESSE + .012, .20, tete=-30)
    for q, z in ((V(10.7, -7.5, 62.0), (1, .2, 0)),): a, t = au_long(P2, _pres(P2, q)); n_ = n_ + PM.attache(a, t, .195, z)
    # branche du compresseur : de sa prise a la tresse
    b = V(9.70, 9.80, 53.70); a, t = au_long(P, _pres(P, S_(53.45, 68, .9))); q, X = F([b, b + np.array([.05, -.45, .02]), V(10.4, 9.0, 53.75), V(11.8, 8.8, 53.6), V(13.4, 8.95, 53.45), V(14.55, 9.2, 53.2), a + np.array([-.26, .30, 0]), au_long(P, _pres(P, a) + .7)[0] + np.array([-.20, .30, 0]), au_long(P, _pres(P, a) + 1.1)[0]], .13, 12, vt, .45, 7, 6.0); h = h + q; n_ = n_ + _lien_commun(X, a, t, R_TRESSE + .012, .14, tete=25)
    # boitier de jonction de l'arceau et ses quatre prises [E]
    J = _boitier_jonction(); g = "noir_satin"; n_ = n_ + bloc(rect(1.30, 2.10, .16, pas=45), -1.00, -.075, 0, g).T(J) + bloc(rect(1.38, 2.18, .18, pas=45), -.09, 0, .02, g).T(J) + aux(PM.tete_vis(.085, 6), [(x, y) for x in (-.59, .59) for y in (-.98, 0, .98)]).T(J)
    for th in (-17.8, -24.2):
        q, t, _ = _arc(th); M = repere(q, t, (0, 0, -1)); n_ = n_ + PM.anneau(-.20, .20, R_TUBE + .003, R_TUBE + .05, 20, "inox").T(M) + boite((R_TUBE + .02, R_TUBE + .09), (-.80, .80), (-.20, .20), "inox").T(M)
    PR = {"A": (-.33, .55, .205), "B": (.30, .55, .205), "C": (-.33, -.10, .205), "V": (-.08, -.70, .24)}; sort = lambda c: (X4(J, *PR[c][:2], PM.L_FICHE * PR[c][2] - .03), X4(J, *PR[c][:2], PM.L_FICHE * PR[c][2] + .35))
    for c, rc in (("A", .15), ("B", .15), ("C", .15), ("V", .19)): h = h + PM.fiche(PR[c][2], rc, 12, fine=False).T(J @ tra(*PR[c][:2]))
    # fil de la sonde du clapet : une boucle jusqu'au lien bleu du bras inferieur [V] (877, 906, triangule), puis au dos du bras jusqu'a la branche de l'alternateur
    B = _struts(1)["bas"]; sb = lambda s, dx, dy: _au(B, s)[0] + np.array([dx, dy, 0]); a = SONDE_CLAPET; j = _depuis(P2, V(14.95, 3.1, 52.5)); a2, t2 = au_long(P2, j)
    q, X = F([a + np.array([.30, -.02, .01]), a, V(14.05, -4.30, 43.72), V(13.50, -3.65, 43.72), V(13.54, -2.19, 43.46), sb(43.30, .02, -.765), sb(43.35, -.42, -.64), sb(43.9, -.72, -.20), sb(44.9, -.80, -.12), sb(45.9, -.90, -.10), sb(47.0, -.76, -.05), sb(49.0, -.74, .05), sb(51.0, -.80, .10), a2 + np.array([.16, -.55, .35]), a2 + np.array([.10, .10, .02]), au_long(P2, j - .7)[0] + np.array([.05, 0, 0])], .075, 8, "gaine_noire", .4, 8, 5.0); h = h + q
    h = h + PM.gaine_sur(P2, j - .95, j + .30, .19, "gaine_noire", 14, .06, [(0, .14), (.40, .17), (.62, .12), (1, .05)]); i = _depuis(P2, V(14.85, 8.45, 52.55)); h = h + PM.gaine_sur(P2, i - .50, i + .45, .19, "gaine_noire", 14, .06, [(0, .04), (.40, .15), (1, .14)]); n_ = n_ + PM.lien_groupe([(X, .075, sb(48.4, -.74, .02)), (np.array([_au(B, 47.0)[0], _au(B, 48.4)[0], _au(B, 50.0)[0]]), R_BRAS, _au(B, 48.4)[0])], (-.3, 1, 0))
    # nappe du bas : gaine creme dont le bout se releve et s'evase en pavillon [V] (877, 906 : levre ajustee a 1,6 pixel, tournee vers le haut et l'arriere) ; elle file sous le caisson jusqu'a la cloison
    c, n = NAPPE_BOUCHE; m = "mastic_creme"; d = norme(NAPPE[1] - NAPPE[0]); w = norme(d + n * (d @ -n)); t9 = math.acos(-n @ d); P = np.array([c - n * .50 + .45 * (w * (1 - math.cos(a)) - n * math.sin(a)) for a in np.linspace(0, t9, 7)]); P = np.vstack([P, PM.chemin([P[-1], P[-1] + d * .5] + NAPPE[2:], .47, .045, 15.0, rmin=1.25)[1:]]); L = longueur(P)
    h = h + balaye(P, np.interp(L, [0, 1.5, 3.0, 8, 9], [.37, .37, .47, .47, .43]), 20, m, lg=10.5) + (revolution([(-.40, .44), (-.12, .655), (.008, .760), (0, .79), (-.05, .795), (-.13, .74), (-.30, .595), (-.60, .40)], 28, m, seuil=60) + PM.plein([(-.47, .45), (-.39, .45)], 14, "interieur_noir")).T(repere(c, n))
    # trois cables noirs a filets blancs. Le premier sort de la gaine par la levre ; il passe avec le deuxieme dans un collier noir au bord du pavillon, puis le deuxieme longe la gaine par l'exterieur ; le troisieme longe le conduit vert : les deux groupes sont triangules sur 877 et 906 (a 0,1 in). Boitier de jonction [E]
    I_ = lambda k, dx, dy: np.array(NAPPE[k]) + np.array([dx, dy, 0]); co = V(13.68, -4.66, 39.52)
    W = [*sort("A"), V(12.10, -3.80, 38.75), V(12.75, -3.50, 38.92), V(13.42, -3.36, 38.97), V(13.87, -3.59, 39.16), V(14.30, -3.66, 39.20), V(14.30, -4.08, 39.50), V(13.86, -4.42, 39.52), co + np.array([-.10, .13, .02]), V(13.42, -4.72, 39.78), V(13.20, -5.05, 40.02), c - n * .86]; q = PM.chemin(W, .15, .05, 21.0); h = h + _raye(q, .15); C1 = q
    f = [V(17.98, -12.10, 68.4), V(17.98, -12.22, 70.9)]; W = [*sort("B"), V(11.64, -3.68, 38.84), V(12.30, -3.46, 39.27), V(13.40, -3.58, 39.50), V(14.05, -3.80, 39.58), V(14.50, -3.98, 39.66), V(14.50, -4.36, 39.78), V(14.02, -4.70, 39.66), co + np.array([.12, -.14, -.04]), V(13.84, -5.02, 40.22), V(14.02, -5.45, 40.9), V(14.08, -5.92, 41.8), I_(2, .60, -.20), I_(3, .52, -.38), I_(4, .30, -.62)] + [I_(k, .06, -.72) for k in (5, 6, 7, 8, 9)] + f; q = PM.chemin(W, .15, .05, 21.0); h = h + _raye(q, .15); C2 = q
    W = [*sort("C"), V(11.93, -4.60, 38.74), V(12.60, -4.70, 38.84), V(13.35, -4.76, 38.56), V(13.90, -4.92, 38.56), V(14.02, -5.24, 38.80), V(13.96, -5.72, 39.22), V(14.12, -6.16, 39.85), V(14.40, -6.42, 40.75), V(14.42, -6.72, 41.45), V(14.30, -6.98, 42.2), V(14.22, -7.25, 43.6), V(14.05, -7.62, 45.4), I_(5, -.55, -.62)] + [I_(k, -.50, -.66) for k in (6, 7)] + [I_(8, -.42, -.70), I_(9, -.40, -.70), V(17.72, -12.42, 68.4), V(17.80, -12.54, 70.9)]; q = PM.chemin(W, .15, .05, 21.0); h = h + _raye(q, .15); C3 = q
    M, k_ = PM.groupe([(C1, .15, co + np.array([-.10, .13, .02])), (C2, .15, co + np.array([.12, -.14, -.04]))], 12); n_ = n_ + bloc(k_(.055), -.21, .21, 0, "gaine_noire").T(M) + PM.anneau(-.05, .05, .29, .335, 12, "gaine_noire").T(M)
    for k in (5, 9):                                                                                                           # colliers communs de la gaine et des deux cables
        a, t = au_long(P, _depuis(P, NAPPE[k])); M = repere(a, t, (0, 1, 0)); I = np.linalg.inv(M); dans = lambda X: (*(I @ np.array([*_coupe_axe(X, a, t), 1]))[:2], .16); g = [(0, 0, .44), dans(C2), dans(C3)]; k_ = lambda e: enveloppe([(x, y, w + e) for x, y, w in g], 12)
        n_ = n_ + garde_sens(extrusion(k_(.11), -.34, .34, [k_(.006)], "gaine_noire").T(M)) + garde_sens(extrusion(k_(.14), -.12, .12, [k_(.10)], "inox").T(M))
    # conduit vert a rubans : ecrou et presse-etoupe au bout avant, d'ou sort la tresse qui va au boitier de jonction [E] ; rubans [V]
    q, X = F([V(13.16, -6.86, 40.42), V(13.30, -6.92, 41.4), V(13.5, -7.28, 43.6), V(13.6, -8.4, 46.0), V(13.7, -9.9, 48.5), V(14.0, -11.3, 51.5), V(14.6, -12.15, 55.0), V(15.6, -13.0, 58.5), V(16.2, -13.4, 62.0), V(16.4, -13.5, 66.0), V(16.4, -13.5, 70.9)], .50, 18, "vert_pale", fleche=.045); h = h + q
    a, t = X[0], norme(X[0] - X[1]); M = repere(a, t); h = h + PM.plein([(-.30, .55), (.04, .55)], 20, "nickel").T(M) + six_pans(1.06, .30, fin="nickel", z0=.03, deux_faces=True).T(M) + PM.plein([(.32, .44), (.62, .40), (.95, .26), (1.15, .21)], 14, "gaine_noire").T(M)
    h = h + F([a + t * .95, a + t * 1.35, V(12.72, -6.35, 38.78), V(11.80, -5.52, 38.86), sort("V")[1], sort("V")[0]], .19, 12, vt)[0]
    for d, l, fin in ((1.25, .85, "ruban_brun"), (3.6, 1.5, "manchon_rouge"), (7.5, .8, "ruban_brun")): h = h + PM.gaine_sur(X, d, d + l, .50, fin, 20, .012)
    return h, n_


def _grosse_tresse():
    """Axe de la grosse tresse verte, du connecteur tenu a l'arceau (cote droit) a la cloison. Milieu : _tresse_bras (bati). Bout arriere [V] : 865, pointe au pixel pres (1200, 498), (1275, 487), (1259, 425), (1268, 375), (1330, 362) ; derriere la gaine rouge du montant [E]."""
    def ar(th): q, t, _ = _arc(th); e = norme(np.cross(t, (0, 0, 1))); e = e if e @ q > 0 else -e; return q - e * .35 + np.array([0, 0, R_TUBE + R_TRESSE + .115])
    T0 = [np.asarray(q, float) for q in _tresse_bras()]; k = next(i for i, q in enumerate(T0) if q[2] < A_S - 63.3)
    return [ar(186), ar(179)] + T0[:k] + [V(18.05, 10.66, 64.05), V(17.25, 10.76, 64.68), V(16.55, 10.78, 65.0), V(16.18, 10.92, 65.10), V(16.20, 11.20, 65.06), V(16.45, 11.55, 65.0), V(16.52, 11.86, 65.03), V(16.20, 12.06, 65.17), V(15.55, 12.10, 65.34), V(14.95, 12.20, 65.72), V(14.60, 12.40, 66.6), V(14.48, 12.62, 68.2), V(14.45, 12.90, 70.9)]


def _boitier_jonction():
    """Boitier de jonction, au dos du flanc gauche de l'arceau, derriere la grande gaine rouge [E] (une masse noire s'y voit sur 877 et 906) : repere de sa face arriere (z vers l'arriere, x vers le moteur, y vers le haut le long de l'arceau)."""
    q, t, _ = _arc(-21.0); e = norme(np.cross(t, (0, 0, 1))); e = -e if e @ q > 0 else e; return repere(np.array([q[0], q[1], A_S - 36.98]), (0, 0, -1), e)


SONDE_CLAPET = V(15.08, -4.72, 43.60)              # serre-cable de la sonde du clapet (vannes_prelevement) : le fil noir en part


def _raye(P, r, n=12, filets=(1, 4, 7, 10), fin="gaine_noire", clair="cable_blanc"):
    """Cable noir a fins filets clairs [V] (874, 877, 906) : quelques pans retrecis sur n, sans triangle de plus."""
    P = np.asarray(P, float); p = balaye(P, r, n, fin, lg=10.5); m = (len(P) - 1) * n; v = np.asarray(p.v, float); u = {i: P[int(np.argmin(np.linalg.norm(P - v[i], axis=1)))] for i in {a for f in p.f[:m] for a in f}}; w = v.copy()
    for k in range(m):
        if k % n not in filets: continue
        p.m[k] = clair; f = p.f[k]
        for a, b in ((f[0], f[1]), (f[1], f[0]), (f[2], f[3]), (f[3], f[2])): c = u[a]; d = (v[a] - c) * .72 + (v[b] - c) * .28; w[a] = c + d / np.linalg.norm(d) * np.linalg.norm(v[a] - c)
    p.v = w if isinstance(p.v, np.ndarray) else [tuple(q) for q in w]; return p


def _depuis(P, q):
    """Distance, le long de l'axe P, du point le plus proche de q."""
    return float(longueur(P)[int(np.argmin(np.linalg.norm(np.asarray(P) - np.asarray(q, float), axis=1)))])


def _anneau(prof, n=24, fin="inox", seuil=35, fins=None):
    """Bague FERMEE : contour (z, rayon) boucle sur lui-meme, tourne autour de Z."""
    return revolution(prof, n, fin, ferme=True, seuil=seuil, fins=fins)


def _lien(p, d, r, tete=(0, 1, 0), fin="nylon_bleu", l=.17, n=12):
    """Lien de nylon FERME, bande et tete."""
    return (_anneau([(-l / 2, r - .02), (-l / 2, r + .04), (l / 2, r + .04), (l / 2, r - .02)], n, fin) + boite((r - .01, r + .14), (-.12, .12), (-l * .7, l * .7), fin, 0)).T(repere(p, d, tete))


def _manche(P, d0, d1, r, fin, n=24, ep=.06, ch=.015, ang=12):
    """Manchon, ruban ou bague FERME pose sur la courbe P entre les abscisses d0 et d1 ; r : rayon du dedans, ep : epaisseur."""
    P = np.asarray(P, float); L = longueur(P); D = np.r_[d0, L[(L > d0 + .02) & (L < d1 - .02)], d1]; X = np.array([[np.interp(d, L, P[:, i]) for i in range(3)] for d in D])
    return _coque(X, [(0, r), (0, r + ep - ch), (ch, r + ep), (-ch, r + ep), (-.0, r + ep - ch), (-.0, r)], n, fin, ang)


def _collier_vis(p, d, r, l=.34, tete=(0, 1, 0), fin="inox_poli", n=20, pres=True):
    """Collier a vis tangente FERME : bande, bout libre couche dessus, boitier, vis a tete six pans ; pres=False : sans le bout libre ni le corps de la vis, pour ce que l'on ne voit que de loin."""
    b = l / 2; q = _anneau([(-b, r - .03), (-b, r + .035), (b, r + .035), (b, r - .03)], n, fin) + boite((r - .01, r + .19), (-.23, .19), (-b * 1.08, b * 1.08), fin, .03 if pres else 0)
    if pres:
        A = [math.radians(a) for a in np.linspace(12, 78, 5)]; q = q + extrusion([((r + .062) * math.cos(a), (r + .062) * math.sin(a)) for a in A] + [((r + .022) * math.cos(a), (r + .022) * math.sin(a)) for a in A[::-1]], -b * .84, b * .84, [], fin)
    return (q + (six_pans(.26, .15, fin="acier_usine", z0=.18) + (tige(-.30, .20, .075, 7, "acier_usine", 0) if pres else Piece())).T(repere((r + .115, 0, 0), (0, 1, 0)))).T(repere(p, d, tete))


def _silicone(pts, r, n=22, fin="silicone_gaine", plis=None, ang=11.0, lmax=3.4, gonfle=.03, coupe=None):
    """Gaine anti-feu en silicone, coque FERMEE : lisse, un peu gonflee par endroits, petits plis au creux des coudes entre les abscisses plis [V] (865).
    coupe : (point, cotes), la partie avant ce point, que personne ne voit de pres, a moins de cotes ; la jonction est sous un collier. Rend la piece et son axe."""
    P = souple(pts, .3); L = longueur(P); tot = float(L[-1]); T = np.gradient(P, L, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; K = np.gradient(T, L, axis=0); c = np.linalg.norm(K, axis=1); e = .27; p = Piece()
    for k0, k1, n_ in ((0, len(P) - 1, n),) if coupe is None else (lambda k: ((0, k, coupe[1]), (k, len(P) - 1, n)))(int(np.argmin(np.linalg.norm(P - coupe[0], axis=1)))):
        d0, d1 = float(L[k0]), float(L[k1]); prof = [(0, r - .12), (0, r - .03), (.03, r)] if k0 == 0 else [(0, r)]

        def relief(d, a, U):
            d = d + d0; k = np.array([np.interp(d, L, K[:, i]) for i in range(3)]); w = float(np.linalg.norm(k)); g = r * gonfle * (math.sin(1.55 * d + r * 9) + .7 * math.sin(3.7 * d + 1)) * min(1, d / .5, (tot - d) / .5)
            return g + (.10 * r * min(1, w * r * 2) * np.clip(U @ (k / max(w, 1e-9)), 0, 1) ** 1.5 * math.cos(math.pi * d / e) if plis and plis[0] <= d <= plis[1] and w * r > .19 else 0 * a)
        if plis: prof += [(k * e - d0, r) for k in range(1, int(tot / e)) if max(plis[0], d0 + .1) <= k * e <= min(plis[1], d1 - .15) and np.interp(k * e, L, c) * r > .19]
        p = p + _coque(P[k0:k1 + 1], prof + ([(-.03, r), (-.0, r - .03), (-.0, r - .12)] if k1 == len(P) - 1 else [(-.0, r)]), n_, fin, ang, lmax, relief=relief)
    return p, allege(P, 6.0)


def _annelee(pts, r, pas, creux, vers=(1, .35, 0), fin="gaine_anthracite", zones=((0, 999),), cotes=(12, 5), plat=.58, ang=14, lmax=5.0):
    """Gaine annelee, coque FERMEE : de vraies ondes, creux etroit et cote ronde, dans les zones proches de l'oeil (a, b) ; (a, b, 2) : une cote etroite entre deux larges ; (a, b, 0) : ondes simples ; ailleurs, une section par coude. Cotes serres sur la moitie tournee vers l'oeil, larges derriere."""
    P = souple(pts, .2); tot = float(longueur(P)[-1]); h = math.pi / 2; T_ = np.r_[np.linspace(-h, h, cotes[0] + 1), np.linspace(h, 3 * h, cotes[1] + 1)[1:-1]]; prof = [(0, r - creux), (.02, r - creux * .3)]; k = max(3, int(tot / pas)); pas = tot / k
    for i in range(1, k):
        d = i * pas; z = next((q for q in zones if q[0] <= d <= q[1]), None)
        if z: prof += [(d, r - creux), (d + pas * (1 - plat) / 2, r), (d + pas * (1 + plat) / 2, r)] if len(z) < 3 else [(d, r - creux), (d + pas / 2, r)] if z[2] == 0 else [(d, r - creux), (d + pas * .185, r - .015), (d + pas * .37, r - creux), (d + pas * .52, r), (d + pas * .85, r)]
    return _coque(P, [q for q in prof if q[0] < tot - .02] + [(-.02, r - creux * .3), (-.0, r - creux)], fin=fin, ang=ang, lmax=lmax, vers=vers, tours=T_)


def _spirale(pts, r, pas, saillie, n, fin="gris_boitier", crete="cable_blanc", lp=.20):
    """Gaine souple a fil blanc en helice [V] (874, 906) : la bande blanche, en relief, tourne vraiment ; bouts fermes, caches sous les manchons."""
    P = souple(pts, .2); L = longueur(P); T = np.gradient(P, L, axis=0); k = int(L[-1] / pas) - 1; pas = L[-1] / (k + 1); f_ = (0.0, lp, lp + (1 - lp) / 2); V_, F, UV, m, X = [], [], [], [], []; x = np.array([1.0, 0, 0])
    for t in T:
        x = norme(x - (x @ norme(t)) * norme(t)); X.append(x)
    X = np.array(X); at = lambda A, d: np.array([np.interp(d, L, A[:, i]) for i in range(3)]); per = 2 * math.pi * r; N_ = 3 * k + 1
    for i in range(N_):
        for j in range(n):
            d = pas * (i // 3 + f_[i % 3] + j / n); q, t, x = at(P, d), norme(at(T, d)), at(X, d); x = norme(x - (x @ t) * t); a = 2 * math.pi * j / n; V_.append(q + (x * math.cos(a) + np.cross(t, x) * math.sin(a)) * (r + (saillie if i % 3 < 2 else 0)))
    idx = lambda i, j: i * n + j if j < n else (i + 3) * n + j - n                             # la derniere colonne rejoint la premiere un pas plus loin
    for i in range(N_ - 1):                                                                                             # chaque bande est deroulee droite, en troncons de neuf pouces : couchee de biais, une bande si fine sort en escalier
        g_ = i % 3; y0, y1 = ((0, .17), (2.0, 2.0 + pas * (1 - lp) / 2), (2.0 + pas * (1 - lp) / 2, 2.0 + pas * (1 - lp)))[g_]
        for j in range(n):
            q = (idx(i, j), idx(i, j + 1), idx(i + 1, j + 1), idx(i + 1, j)); a = per * (i // 3 + j / n); b = int(a / 9.0); a += 91.0 * b; c = a + per / n
            if max(q) < len(V_): F.append(q); UV.append([(a, y0), (c, y0), (c, y1), (a, y1)]); m.append(crete if g_ == 0 else fin)
    ar = {}                                                                                                               # bouts : les bords libres se referment sur l'axe
    for f in F:
        for a, b in zip(f, f[1:] + f[:1]): ar[(a, b)] = 1
    libres = {b: a for a, b in ar if (b, a) not in ar}; o = Piece().ajoute(np.array(V_), F, UV, fin); o.m = m
    while libres:
        a0 = next(iter(libres)); c = [a0]; b = libres.pop(a0)
        while b != a0: c.append(b); b = libres.pop(b)
        Q_ = np.array([V_[i] for i in c]); g = Q_.mean(0); s = len(c); o = o + Piece().ajoute(np.vstack([Q_, g]), [(i, (i + 1) % s, s) for i in range(s)], [[(9100 + i, 0), (9101 + i, 0), (9100 + i, 1)] for i in range(s)], fin)
    return o


def gaines_avant():
    """Gaines rouges, annelees et leurs colliers, devant et le long du moteur [V] (865, 873, 874, 877, 906) : grande gaine rouge, air de l'alternateur, ventilation du caisson, gaine a fil blanc."""
    r_, g, n_ = Piece(), Piece(), Piece(); R = .62
    # grande gaine rouge : condenseur (droite), dessous du moteur, flanc gauche par l'exterieur du bras inferieur, sous le bras superieur, entree du compresseur ; [V] a partir de s 44, axe ajuste sur 865, 877 et 906 ; le bout passe a 0,2 in du compresseur
    q, P = _silicone([V(-13.05, -9.3, 54.4), V(-11.95, -9.4, 53.9), V(-11.5, -9.9, 51.0), V(-11.5, -10.9, 46.0), V(-11.6, -11.7, 41.6), V(-11.2, -12.1, 37.6), V(-9.5, -12.0, 34.9), V(-6.4, -11.66, 33.66), V(0, -11.60, 33.62), V(6.4, -11.66, 33.66), V(9.7, -11.3, 33.9), V(12.0, -9.6, 34.3), V(13.35, -7.6, 34.9), V(13.75, -5.4, 36.0),
                      V(14.15, -3.0, 38.7), V(14.75, -.9, 41.9), V(14.95, 2.2, 44.2), V(14.95, 5.0, 46.0), V(14.70, 6.55, 47.8), V(13.75, 7.5, 49.2), V(11.9, 8.25, 49.9), V(9.8, 9.05, 50.55), V(8.15, 9.72, 51.65), V(7.55, 10.18, 52.7), V(7.66, 10.45, 53.2), V(7.90, 10.58, 53.85)], R, 22, plis=(80, 999), coupe=(V(14.72, -.95, 41.75), 14)); r_ = r_ + q; L = float(longueur(P)[-1]); at = lambda d: au_long(P, d)
    r_ = r_ + _manche(P, L - 2.35, L - .85, R + .005, "jaune_vif", 24, .03, .01); d = _pres(P, V(9.82, 9.08, 50.52)); r_ = r_ + _manche(P, d, d + .72, R + .005, "inox_poli", 24, .035, .01)      # [V] bague inox (9,82 ; 9,15 ; s 50,4), une seule bande jaune a partir de (8,18 ; 9,59 ; s 52,1)
    n_ = n_ + _collier_vis(*at(L - .62), R, .30, (-1, .3, 0))
    for d, k in ((_pres(P, V(14.72, -.95, 41.75)), .78), (_pres(P, V(14.0, 7.35, 48.95)), .40)):                         # [V] manchon noir et collier a vis ; petit collier noir juste derriere la double collerette
        r_ = r_ + _manche(P, d - k, d + k, R + .005, "gaine_noire", 24, .125 if k > .5 else .105, .05); n_ = n_ + _collier_vis(*at(d), R + (.125 if k > .5 else .105), .30, (.8, .2, -.5))
    a, t = at(_pres(P, V(14.0, 7.35, 48.95))); b, u = _au(_struts(1)["haut"], 50.95); w = a - b; w = norme(w - (w @ u) * u); b = b + w * (R_BRAS + .02); c = b - a; k = float(np.linalg.norm(c)); M = repere(a, np.cross(c, t), c)
    r_ = r_ + bloc(enveloppe([(R + .20, 0, .24), (k, 0, .20)], 14), -.05, .05, .015, "inox", bas=.015).T(M) + _ecrou_f(.19).T(repere(b + w * .04, w)) + _plein([(-.10, .24), (.045, .24)], 14, "inox").T(repere(b + w * .04, w))
    r_ = r_ + _embase(V(-13.15, -9.3, 54.4), (1, 0, 0), R, vis=None); n_ = n_ + _collier_vis(*at(.42), R, .30, (0, 1, .4), n=16, pres=False)
    for d in (12.0, 24.0): n_ = n_ + _lien(*at(d), R + .02, (0, 1, 0))
    for x in (-6.2, 6.2):                                                                                                  # colliers coussines : la gaine est tenue a l'arceau du bati
        a, t = at(_pres(P, V(x, -11.66, 33.66)) + .01); n_ = n_ + _collier_ferme(a, t, R, (0, .68, -1), "gaine_noire", l=.7, lp=.66, ep=.12, vis=False, n=12)
    # air de refroidissement de l'alternateur, pris au flanc du capot avant : anthracite mat, ondes profondes [V]
    A = [V(16.62, 2.55, 30.30), V(16.45, 2.48, 31.0), V(16.03, 2.31, 33.0), V(15.37, 2.15, 35.0), V(14.70, 1.71, 36.5), V(14.05, 1.27, 38.0), V(13.93, 1.40, 39.3), V(13.71, 2.47, 40.6), V(13.41, 3.42, 42.2), V(13.3, 4.10, 44.2), V(13.45, 4.33, 46.5), V(13.5, 4.15, 48.5), V(13.5, 4.03, 50.0), V(13.45, 4.05, 51.4), V(13.4, 4.45, 52.9), V(13.35, 5.0, 54.0)]; X = souple(A, .2); a_ = float(longueur(X)[-1]); f_ = norme(X[0] - X[2])
    g = g + _annelee(X[longueur(X) < a_ - 2.0], .82, .32, .085, (1, .25, 0), zones=((.7, 8.6), (16.0, 22.0), (0, 999, 0)), cotes=(10, 3)) + _embase(X[0] + f_ * .10, -f_, .82, "noir_satin", "noir_satin") + _collier_vis(*au_long(X, .40), .82, .32, (.7, .7, 0), "noir_satin", pres=False)
    g = g + _coque(X[longueur(X) > a_ - 2.25], [(0, .76), (0, .86), (.03, .89), (.50, .89), (.62, .91), (1.55, .93), (-.02, .93), (-.0, .90)], 26, "gaine_noire", ang=10) + _collier_vis(*au_long(X, a_ - .35), .93, .32, (.8, .5, 0))
    c = adouci([(14.95, .75), (20.02, .75), (19.95, 2.0), (19.78, 3.1), (19.42, 4.35), (14.95, 4.35)], [.5, .08, .5, .5, .08, .5]); E_ = repere(X[0] + f_ * .12, (0, 0, 1), (1, 0, 0)); e_ = E_[:3, 3]      # [E] cloison noire du capot avant ou la gaine disparait (873) : tole composite entre la levre du plenum et la peau
    g = g + bloc([(x - e_[0], y - e_[1]) for x, y in c], -.09, -.01, .02, "composite_noir", bas=.02).T(E_) + aux(_vis_b(.11, "noir_satin"), [(19.55 - e_[0], 1.2 - e_[1]), (19.5 - e_[0], 2.5 - e_[1]), (19.15 - e_[0], 3.9 - e_[1])], -.01).T(E_)
    # grosse gaine annelee grise : ventilation du caisson ; elle remonte derriere la jambe verte et coiffe la premiere bouche ; ondes vraies la ou le regard passe
    B = [V(16.55, -13.05, 27.35), V(15.4, -13.4, 29.3), V(14.4, -13.7, 34.0), V(14.2, -13.7, 40.0), V(14.6, -13.5, 46.0), V(15.7, -13.3, 49.4), V(17.4, -12.7, 51.4), V(19.0, -11.3, 52.35), V(19.75, -9.3, 52.85), V(19.80, -7.0, 53.45), V(19.72, -5.15, 54.20), V(19.70, -4.25, 54.68), V(19.70, -3.60, 55.18), V(19.70, -3.28, 55.70)]; X = souple(B, .2); lb = float(longueur(X)[-1])
    g = g + _annelee(X, .86, .29, .075, (1, .1, .35), zones=((lb - 6.8, lb - .65, 2), (lb - 12, 999, 0)), cotes=(11, 3)) + _embase(V(16.82, -13.0, 27.2), (-.95, -.1, -.3), .82, "alu_brut", None) + _collier_vis(*au_long(X, lb - .30), .86, .30, (.9, .5, 0))
    # gaine basse a fil blanc : bec d'aluminium sur le cadre avant, manchon lisse, passage cote moteur de la jambe verte et par-dessus le tirant dore, deuxieme bouche du caisson [V] entre s 38 et 53 (874, 877, 906) ; les deux bouts sont [E]
    Y = _platine_avant(); C = [_l(Y, -4.1, 4.95, .22), _l(Y, -4.1, 4.95, 1.2), V(16.85, -7.85, 36.6), V(16.9, -7.74, 38.8), V(16.98, -7.50, 41.0), V(17.05, -7.22, 43.0), V(17.10, -6.95, 44.2), V(17.05, -6.60, 45.6), V(16.90, -6.25, 47.0), V(16.62, -5.98, 48.6), V(16.32, -5.80, 50.3), V(16.15, -5.45, 52.0), V(16.42, -4.86, 53.3), V(17.15, -4.44, 54.25), V(17.95, -4.40, 54.95), V(18.25, -4.45, 55.60)]; X = souple(C, .15); L = longueur(X); lc = float(L[-1]); d = _pres(X, V(17.09, -7.02, 43.9))
    g = g + _spirale(X[(L > d - .15) & (L < lc - .05)], .575, .34, .035, 13) + _coque(X[L < d + .2], [(.0, .30), (.0, .33), (d - 1.75, .335), (d - 1.55, .40), (d - .45, .59), (d - .35, .625), (d + .10, .635), (d + .12, .60), (d + .12, .50)], 20, "gaine_noire", ang=11)
    g = g + _embase(_l(Y, -4.1, 4.95, .22), _d(Y, 0, 0, 1), .30, "alu_brut") + _collier_vis(*au_long(X, .45), .335, .26, (1, .3, 0), n=14, pres=False) + _collier_vis(*au_long(X, lc - .30), .60, .30, (-.4, 1, 0), n=16, pres=False)
    return r_, g, n_


def gaines_fluides():
    """Gaines du dessus, du dessous et de l'arriere : deux durites roses de climatisation et leurs coudes, carburant, aller et retour d'huile du radiateur ; chaque bout dans un raccord, sous un collier a vis."""
    r_, n_ = Piece(), Piece()
    # durites roses du circuit de climatisation, sur le dessus, sous la poutre : bout coupe orange, bagues claires a filets noirs, reduction avant la cloison
    for pts, dd in (([V(5.05, 13.32, 58.0), V(4.55, 13.42, 57.75), V(3.70, 13.35, 57.48), V(1.5, 13.0, 57.2), V(-.6, 12.55, 57.3), V(-2.2, 12.2, 57.95), V(-3.0, 12.0, 59.5), V(-2.95, 12.0, 61.5), V(-2.35, 12.0, 63.6), V(-2.1, 12.0, 66.5), V(-2.1, 12.0, 70.9)], (.55, 1.75, 5.2, 11.0)),
                    ([V(4.90, 12.74, 55.38), V(4.50, 12.88, 54.92), V(3.75, 13.08, 54.20), V(3.0, 13.30, 53.45), V(2.0, 13.34, 53.05), V(.5, 13.14, 53.30), V(-1.2, 12.70, 54.70), V(-3.6, 12.12, 57.6), V(-4.45, 12.0, 59.6), V(-4.35, 12.0, 62.2), V(-3.6, 12.0, 65.0), V(-3.4, 12.0, 70.9)], (.55, 1.85, 5.8, 12.0))):
        P = souple(pts, .3); r_ = r_ + _coque(P, [(.10, .45), (.10, .56), (.12, .60), (-5.5, .60), (-4.6, .57), (-3.9, .46), (-3.4, .44), (-.0, .44), (-.0, .36)], 18, "manchon_rose", 14, 4.0, relief=lambda d, a, U: .010 * (math.sin(2.1 * d) + .6 * math.sin(4.7 * d + 1)) * min(1, d / .6) + 0 * a)
        r_ = r_ + _manche(P, -.0 + .001, .13, .45, "silicone_orange", 22, .150, .012); n_ = n_ + _collier_vis(*au_long(P, dd[0]), .60, .34, (.6, .7, 0), n=18, pres=False)
        for i, d in enumerate(dd[1:]):
            c, k = "cable_blanc", "interieur_noir"; r_ = r_ + _anneau([(-.19, .58), (-.19, .635), (-.115, .635), (-.080, .635), (.080, .635), (.115, .635), (.19, .635), (.19, .58)], 16, c, 50, [c, c, k, c, k, c, c, c]).T(repere(*au_long(P, d)))
            if i < 2: n_ = n_ + _lien(*au_long(P, d + .42), .612, (.5, 1, 0), n=16)
    for q in ([V(6.35, 12.35, 57.1), V(5.75, 12.78, 56.40), V(4.99, 12.72, 55.47)], [V(6.2, 12.5, 58.3), V(5.75, 13.1, 58.22), V(4.95, 13.34, 57.95)]):      # coudes d'aluminium entre le compresseur et les deux gaines, bourrelet dans la gaine [E]
        X = souple(q, .12); r_ = r_ + _coque(X, [(0, .20), (0, .27), (-.30, .27), (-.22, .40), (-.16, .47), (.0 - .08, .47), (-.0, .44), (-.0, .30)], 14, "alu_coule", 16)
    # carburant : de la cloison au rechauffeur ; huile : du boitier d'accessoires au radiateur, par-dessus les pattes de la jambe de train
    q, P = _silicone([V(-6.2, -8.6, 70.9), V(-6.0, -8.6, 66.5), V(-4.4, -7.9, 63.8), V(-4.0, -7.75, 62.4)], .46, 16, ang=15); r_ = r_ + q; n_ = n_ + _collier_vis(*au_long(P, float(longueur(P)[-1]) - .35), .46, .30, (-.7, .7, 0), n=16, pres=False)
    (u1, _), (u2, _) = raccords_radiateur(); q, P1 = _silicone([np.array(pe(4.58, -8.8, 64.25)), V(4.45, -10.5, 63.9), V(5.3, -12.2, 62.6), V(7.4, -13.3, 60.6), V(9.7, -14.0, 58.0), V(11.2, -15.3, 55.6), V(12.35, -16.95, 53.7), u1], .52, 16, ang=15); r_ = r_ + q
    q, P2 = _silicone([V(-.6, -8.45, 59.6), V(-.55, -8.95, 59.68), V(.6, -10.15, 60.5), V(2.1, -11.4, 60.4), V(3.8, -12.4, 59.6), V(6.6, -13.4, 57.7), V(9.2, -14.1, 55.6), V(11.1, -15.3, 53.5), V(12.35, -16.95, 52.0), u2], .52, 16, ang=15); r_ = r_ + q
    r_ = r_ + _embase(V(-.6, -8.10, 59.6), (0, -1, 0), .46, "alu_brut", None)                                                     # bossage du retour d'huile sous le boitier d'accessoires [E]
    for P in (P1, P2):
        l_ = float(longueur(P)[-1])
        for d in (.42, l_ - .42): n_ = n_ + _collier_vis(*au_long(P, d), .52, .32, (.8, .5, .2), n=16, pres=False)
    for x in (6.4, 9.6):                                                                                                   # colliers doubles entre les deux tuyaux
        (a, t1), (b, t2) = (au_long(X, float(np.interp(x, np.maximum.accumulate(X[:, 0]), longueur(X)))) for X in (P1, P2)); e_ = float(np.linalg.norm(b - a)) / 2 - .58
        n_ = n_ + _collier_ferme(a, t1, .52, b - a, acier=None, l=.5, lp=max(.30, e_), ep=.10, vis=False, n=12) + _collier_ferme(b, t2, .52, a - b, acier=None, l=.5, lp=max(.30, e_), ep=.10, vis=False, n=12) + _ecrou_f(.15, tige_=.08).T(repere((a + b) / 2, np.cross(t1, b - a)))
    return r_, n_


def durites_avant():
    """Gaines et faisceaux du compartiment devant et le long du moteur (grande gaine rouge, gaines annelees, tresses vertes, nappe du bas), d'apres la video."""
    r_ = Piece(); n_ = Piece(); h = Piece(); f = "manchon_rouge"

    def dur(pts, r, fin=f, pas=.7, n=16):
        P = allege(souple(pts, pas), 6.0); return balaye(P, r, n, fin, lg=10.5), P

    def lien(P, q, r, tete):
        nonlocal n_
        a, t = au_long(P, max(.05, _pres(P, q))); n_ = n_ + ligature(a, t, r, tete)
    r_, g, n_ = gaines_avant(); H = _struts(1)["haut"]                                                                     # gaines rouges et annelees, leurs manchons et leurs colliers
    q, u = tresses_avant(); h = h + q; n_ = n_ + u                                                                               # faisceaux electriques du flanc gauche
    return r_, g, h, n_


PRISES_DOREES = ((12.12, 60.45), (11.36, 60.45))      # y, s des deux prises coudees du boitier dore, sur sa face gauche (x 2,4)


def _plus_pres(P, q): return int(np.argmin(np.linalg.norm(np.asarray(P) - np.asarray(q, float), axis=1)))


def tresses_arriere(HH, A, r):
    """Cables et petites tresses du coin arriere gauche. HH : axes des quatre gaines rouges (H1, H2, H3, H5) ; A, r : axe et rayon de la premiere gaine du montant. Rend (cables, petites pieces).
    Quatre cables noirs du demarreur : manchon etage et feuillard au bout de la gaine rouge, cosse sertie sur leur goujon. Trois petites tresses vertes [F] (865, 872) vers les deux prises du dessus du demarreur [E]. Deux gros cables noirs [F] vers les prises coudees du boitier dore. Petit fil noir et ses deux fils blancs [F], issus de la grosse tresse."""
    import pieces_moteur as PM
    h, n_ = Piece(), Piece(); F = PM.fil_souple; g = "gaine_noire"; N, G = _bornes_demarreur(); X4 = lambda M, *p: (M @ np.array([*p, 1.0]))[:3]; W = []
    SUITE = (([V(3.18, 11.9, 63.82), V(3.35, 10.2, 63.95), V(4.55, 8.45, 64.45)], .23, 0), ([V(13.52, 10.35, 65.0), V(12.75, 9.25, 65.15), V(11.0, 8.35, 65.5), V(9.0, 7.85, 65.85)], .23, 1), ([V(13.50, 9.95, 66.18), V(12.55, 8.75, 66.5), V(10.9, 7.95, 66.75), V(9.0, 7.55, 66.8)], .20, 2), ([V(14.52, 9.05, 66.45), V(13.35, 8.05, 67.1), V(11.2, 7.45, 67.55), V(9.0, 7.15, 67.6)], .20, 3))
    for X, w_, (S_, rc, i) in zip(HH, (.38, .345, .41, .33), SUITE):
        c, q, u = PM.cosse(.13, rc, 45); M = G[i] @ rot("Z", 90); h = h + c.T(M); q = X4(M, *q); u = M[:3, :3] @ u; ax = souple(X, .25); d = longueur(ax); k = ax[np.searchsorted(d, d[-1] - .9):]
        b, P = F([*k[::2], np.asarray(X[-1], float)] + S_ + [q + u * 1.15, q + u * .55, q], rc, 12, g, .5); h = h + b; W.append(P); m = _depuis(P, X[-1]); e = w_ - rc
        h = h + PM.gaine_sur(P, m - .42, m + 1.0, rc, g, 14, .04, [(0, e + .040), (.28, e + .045), (.31, e + .012), (.50, .085), (1, .035)]); a, t = au_long(P, m - .20); M = repere(a, t, (.3, 1, .2)); n_ = n_ + PM.anneau(-.13, .13, w_ + .040, w_ + .072, 16, "inox").T(M) + boite((w_ + .05, w_ + .13), (-.11, .11), (-.15, .15), "inox").T(M)

    # petites tresses vertes : la premiere et la troisieme se reunissent sous un manchon noir ; un lien toutes les deux mains
    vt = "tresse_verte"; K1, K2 = _prises_demarreur(); r1 = .30; L_ = PM.L_FICHE * r1; o1, o2 = (X4(K, 0, 0, L_ - .03) for K in (K1, K2)); u = K1[:3, 2]
    b, T1 = F([V(8.3, 13.55, 70.9), V(7.25, 14.05, 68.2), V(7.20, 14.13, 66.9), V(7.40, 13.99, 65.90), V(7.80, 13.72, 65.45), V(8.60, 13.25, 64.95), V(9.50, 12.75, 64.75), V(9.85, 11.8, 64.62), V(9.35, 10.5, 64.72), V(7.9, 9.35, 64.95), V(6.1, 8.75, 65.3), V(4.75, 8.05, 65.35), o1 + u * .55, o1], .135, 10, vt, .5); h = h + b
    b, T2 = F([V(11.90, 13.50, 67.1), V(12.12, 13.42, 66.72), V(12.45, 13.18, 66.22), V(12.72, 12.86, 65.86), V(12.92, 12.35, 65.66), V(12.88, 11.5, 65.52), V(12.1, 10.45, 65.25), V(10.6, 9.65, 65.25), V(8.8, 9.05, 65.6), V(6.9, 8.75, 66.2), V(5.0, 8.2, 66.9), o2 + u * .55, o2], .13, 10, vt, .5); h = h + b
    j = au_long(T1, _depuis(T1, V(9.2, 10.4, 64.75))); j2 = au_long(T1, _depuis(T1, V(8.6, 9.9, 64.85)))[0]
    b, T3 = F([V(12.35, 13.05, 70.9), V(12.45, 13.18, 67.6), V(12.62, 13.10, 66.85), V(12.78, 12.94, 66.45), V(12.80, 12.60, 66.05), V(12.70, 11.9, 65.93), V(12.45, 11.15, 65.55), V(11.4, 10.75, 65.05), V(10.2, 10.72, 64.80), j[0] + np.array([.18, .20, 0]), j2 + np.array([.02, .06, 0])], .12, 10, vt, .5); h = h + b
    d = _depuis(T1, j[0]); h = h + PM.gaine_sur(T1, d - .22, d + 1.05, .135, g, 12, .10, [(0, .13), (.38, .15), (.78, .05), (1, .025)])
    for K in (K1, K2): h = h + PM.fiche(r1, .135, 12).T(K)
    n_ = n_ + PM.attache(*au_long(T1, _depuis(T1, V(6.4, 8.85, 65.25))), .138, (0, 1, .2), l=.13) + PM.attache(*au_long(T2, _depuis(T2, V(9.6, 9.3, 65.45))), .133, (0, 1, .2), l=.13)
    # manchon gris froisse et sa cosse [F] : la troisieme tresse est mise a la masse sur une tige filetee de la cloison
    b, X = F([V(12.12, 13.42, 66.72), V(11.98, 13.50, 67.05), V(11.88, 13.55, 67.40), V(11.78, 13.60, 67.72)], .13, 12, "gaine_noire", .3); h = h + PM.gaine_sur(X, .001, longueur(X)[-1] - .001, .13, "gaine_noire", 12, .10, [(0, .05), (.22, .125), (.38, .095), (.55, .135), (.72, .105), (.88, .12), (1, .045)])
    N = repere(X[-1], (.35, .92, -.15), X[-1] - X[-2]); c = tra(.40, 0, 0); m = X4(N, .40, 0, 0); e = V(11.62, 13.12, 70.95); t = norme(e - m); M = repere(m, t, (0, 1, 0))
    n_ = n_ + bloc(enveloppe([(.40, 0, .22), (-.10, 0, .13)], 12), -.035, .035, 0, "nickel").T(N) + balaye(np.array([X4(N, -.22, 0, 0), X4(N, -.10, 0, 0), X4(N, .13, 0, 0)]), [.13, .16, .12], 10, "nickel")
    n_ = n_ + (six_pans(.34, .15, fin="visserie", z0=.03) + six_pans(.34, .15, fin="visserie", z0=-.20) + PM.plein([(-.05, .20), (-.02, .20)], 10, "visserie")).T(N @ c) + tige(-.30, .36, .095, 8, "acier_usine", 0).T(N @ c)
    n_ = n_ + balaye(coude([X4(N @ c, 0, 0, .30), X4(N @ c, 0, 0, .75), X4(N @ c, 0, 0, .75) * .3 + e * .7, e], .25, 40), .095, 8, "acier_usine")
    # deux gros cables noirs, de la cloison aux prises coudees du boitier dore ; [V] 865 : (1300, 265) a (1203, 314) et (1300, 299) a (1203, 356)
    for (y, s), D in zip(PRISES_DOREES, ([V(2.68, 13.60, 70.9), V(2.68, 13.60, 67.6), V(2.68, 13.38, 65.0), V(2.76, 12.80, 63.66), V(2.98, 12.36, 62.99), V(3.22, 12.14, 62.42)], [V(2.68, 13.05, 70.9), V(2.68, 13.03, 67.6), V(2.68, 12.82, 65.0), V(2.76, 12.27, 63.72), V(2.98, 11.72, 63.06), V(3.22, 11.42, 62.45)])):
        K = repere(V(2.42, y, s), (1, 0, 0), (0, 0, -1)); f = X4(K, 1.38, 0, 2.85 * .30); b, X = F(D + [f + np.array([0, 0, -.25]), f], .235, 12, g, .5); h = h + b + PM.fiche(.30, .235, 12, embase=1.25, fine=False, coudee=1.40).T(K)
        n_ = n_ + PM.attache(*au_long(X, _depuis(X, V(2.68, y + 1.3, 65.2))), .24, (.4, 1, 0)) if y > 12 else n_
    # petit fil noir : il quitte la grosse tresse sous le lien, longe la gaine rouge et finit par deux fils blancs a la cloison [F]
    T_ = souple(_grosse_tresse(), .3); q0 = T_[_plus_pres(T_, V(16.50, 10.79, 65.0))]
    b, X = F([q0, q0 + np.array([-.42, -.08, -.10]), V(15.55, 10.66, 65.60), V(15.74, 10.99, 66.15), V(16.15, 11.06, 66.62), V(16.55, 11.03, 67.08), V(16.92, 10.99, 67.58), V(17.10, 11.01, 67.97)], .10, 8, g, .3); h = h + b + PM.gaine_sur(X, -.62, -.004, .10, g, 10, .022)
    for D in ([X[-1] + np.array([-.03, .035, .10]), V(17.17, 11.07, 68.4), V(17.3, 11.10, 68.9), V(17.35, 11.0, 70.95)], [X[-1] + np.array([.03, -.035, .10]), V(17.22, 10.96, 68.4), V(17.42, 11.06, 68.9), V(17.62, 11.2, 70.95)]): h = h + F(D, .050, 6, "cable_blanc", .4)[0]
    n_ = n_ + PM.attache(*au_long(X, _depuis(X, V(16.93, 10.99, 67.6))), .125, (.6, .8, 0), l=.15)
    # petite tresse couchee entre la gaine rouge et le haut du bras [V] (865 : (1365, 512) a (1620, 556), puis manchon gris) ; elle quitte la grosse tresse derriere la gaine du montant [E]
    b, X = F([q0 + np.array([-.10, .01, -.02]), V(15.78, 10.50, 65.55), V(15.98, 10.36, 66.18), V(16.95, 10.72, 66.42), V(17.75, 10.88, 66.36), V(18.28, 10.88, 66.75), V(18.26, 10.88, 67.6), V(18.18, 10.92, 68.6), V(17.98, 11.20, 69.7), V(17.95, 11.28, 70.9)], .13, 10, vt, .4); h = h + b; d = _depuis(X, V(18.22, 10.90, 68.05)); h = h + PM.gaine_sur(X, d, d + 1.3, .13, "gaine_noire", 12, .03)
    # lien commun de la grosse tresse et de la gaine rouge du montant, pose de biais [V] : (1225, 475), (1262, 437), (1350, 510)
    n_ = n_ + PM.lien_groupe([(T_, R_TRESSE, V(16.35, 11.38, 65.03)), (A, r, V(17.05, 10.42, 65.60))], (1, -.55, .2))
    return h, n_


def cable_des_gaines(A, B, r):
    """Cable de charge de la batterie, couche dans le creux des deux gaines rouges du montant [F] (877) : diametre .34 en haut, manchons etages jusqu'a .54 au niveau du collier, .38 dessous. Rend son axe, le cable, ses petites pieces."""
    import pieces_moteur as PM
    Y_, R_ = (1.4, 2.70, 2.74, 3.14, 3.18, 5.38, 5.42, 5.92, 5.96, 6.55, 6.60, 12), (.19, .19, .215, .215, .255, .268, .235, .225, .195, .185, .17, .17); K_ = [V(18.3, 10.7, 70.9), V(18.45, 10.55, 69.6), V(18.5, 10.2, 68.3), V(18.3, 9.7, 67.3)]
    for y in (8.75, 8.3, 7.9, 7.1, 6.3, 5.5, 4.7, 3.9, 3.2, 2.5, 1.9, 1.4):
        a, b = (X[int(np.argmin(np.abs(X[:, 1] - y) + 9 * (X[:, 0] < 17.3)))] for X in (souple(A, .1), souple(B, .1))); t = norme(np.array([.62, -.78, 0]) if y > 3 else np.array([.1, -1.0, 0])); e = b - a; n = norme(np.cross(t, e)); n = n if n @ np.array([1, .5, 0]) > 0 else -n
        w = float(np.interp(y, Y_, R_)); K_.append((a + b) / 2 + n * math.sqrt(max(.03, (r + w + (.05 if y > 7 else .015)) ** 2 - float(e @ e) / 4)))
    C = PM.chemin(K_, .2, .03, 16.0, 2.4, .9); C = np.vstack([C[:1]] + [np.array([p + (q - p) * k for k in sorted({(y - p[1]) / (q[1] - p[1]) for y in Y_[1:-1] if q[1] < y < p[1]} | {1.0})]) for p, q in zip(C[:-1], C[1:])]); h = balaye(C, np.interp(C[:, 1], Y_, R_), 14, "gaine_noire", lg=10.5)
    q = V(19.9, 6.95, 66.9); d = _depuis(C, q); n_ = PM.attache(*au_long(C, d), .185, (1, .3, .2)) + PM.gaine_sur(C, d - .20, d - .10, .172, "cable_blanc", 12, .015); return C, h, n_


def _prises_demarreur():
    """Deux petites prises rondes sur le dessus du demarreur (excitation et capteur de tours) : reperes, axe z vers le haut [E]."""
    d = norme((-.10, .995, 0)); return [repere(pe(*AXE_DEM, e) + d * 3.0, d, (0, 0, -1)) for e in (65.05, 67.25)]


def _bornes_demarreur():
    """Bornier du demarreur : repere de son socle (z : axe des goujons, x : arriere) et repere de chacun des quatre goujons, au ras du socle ; les cosses des quatre cables et les ecrous s'y posent."""
    N = repere((repere(pe(*AXE_DEM, 0), (0, 0, -1), (0, 1, 0)) @ np.array([0, 0, 66.6, 1]))[:3], (.80, .60, 0), (0, 0, -1)); return N, [N @ tra(x, .35, 3.35) for x in (-1.1, -.37, .37, 1.1)]


def durites_arriere():
    """Gaines et cables du coin arriere (montant, demarreur, climatisation, carburant, huile). Coin haut : positions triangulees entre les vues 865 et 872 [F], ecart 0 a 2 px ; la suite des trajets, cachee, est estimee."""
    r_ = Piece(); n_ = Piece(); h = Piece(); f = "manchon_rouge"

    def dur(pts, r, fin=f, pas=.7, n=16):
        P = allege(souple(pts, pas), 6.0); return balaye(P, r, n, fin, lg=10.5), P

    def gaine(pts, r, n=18):
        """Gaine silicone lisse et brillante, gonflee par endroits, plissee au creux des coudes [V] (865)."""
        return _silicone(pts, r, n, plis=(0, 99), ang=13)

    def lien(P, q, r, tete):
        nonlocal n_
        a, t = au_long(P, max(.05, _pres(P, q))); n_ = n_ + ligature(a, t, r, tete)

    def autour(L):
        """Repere et contour commun de plusieurs gaines voisines ; L : (ligne, rayon, point voisin)."""
        u = [au_long(X, _pres(X, q)) for X, _, q in L]; M = repere(sum(a for a, _ in u) / len(u), norme(sum(t for _, t in u)), u[0][0] - u[1][0]); I = np.linalg.inv(M); k = []
        for (a, t), w in zip(u, L):                                                                                          # centre de chaque gaine dans le plan commun
            a, t = I[:3, :3] @ a + I[:3, 3], I[:3, :3] @ t; a = a - t * (a[2] / t[2]); k.append((a[:2], w[1]))
        return M, lambda e: enveloppe([(*q, w + e) for q, w in k], 14)

    def lien_commun(L, tete):
        """Lien bleu passe autour de plusieurs gaines, tete du cote donne."""
        nonlocal n_
        M, c = autour(L); C = c(.03); d = np.linalg.inv(M)[:3, :3] @ norme(tete); q = max(C, key=lambda v: v[0] * d[0] + v[1] * d[1])
        n_ = n_ + extrusion(c(.045), -.075, .075, [c(.005)], "nylon_bleu").T(M) + bloc(rect(.22, .20, .03), -.02, .15, .03, "nylon_bleu").T(M @ repere((q[0], q[1], 0), (d[0], d[1], 0), (0, 0, 1)))

    # deux gaines qui descendent derriere le noeud blanc jusque derriere le volet du caisson ; la premiere sort d'un gros manchon noir [F]
    r = .40; q, A = gaine([V(15.55, 12.30, 70.9), V(15.60, 12.32, 68.85), V(15.77, 12.18, 66.90), V(15.93, 11.98, 66.20), V(16.15, 11.45, 65.72), V(16.60, 10.70, 65.58), V(17.70, 9.80, 65.66), V(18.57, 8.30, 65.97), V(20.6, 5.9, 66.45), V(21.72, 4.0, 66.95), V(22.0, 2.6, 67.10), V(22.0, 1.4, 67.12)], r); r_ = r_ + q
    q, B = gaine([V(17.15, 10.38, 70.9), V(17.10, 10.42, 69.0), V(16.85, 10.42, 67.75), V(16.42, 10.28, 67.15), V(16.12, 9.76, 66.98), V(16.48, 8.98, 67.05), V(17.60, 8.40, 67.03), V(18.78, 7.62, 67.15), V(20.3, 5.72, 67.48), V(21.15, 3.80, 67.85), V(21.30, 2.4, 67.95), V(21.30, 1.4, 67.95)], r); r_ = r_ + q
    n_ = n_ + _manche(A, .10, 4.17, r + .005, "gaine_noire", 28, .145, .05, 9)
    C, q, u = cable_des_gaines(A, B, r); h = h + q; n_ = n_ + u                                                                  # cable de charge, dans le creux des deux gaines
    lien_commun([(A, r, V(20.80, 5.60, 66.53)), (B, r, V(20.40, 5.55, 67.5)), (C, .235, V(21.05, 5.45, 67.05))], (-.2, .1, -1))
    M, c = autour([(A, r, V(21.75, 3.85, 66.97)), (B, r, V(21.15, 3.75, 67.86)), (C, .27, V(21.95, 3.6, 67.55))]); n_ = n_ + extrusion(c(.10), -.36, .36, [c(.0)], "gaine_noire").T(M) + extrusion(c(.125), -.14, .14, [c(.08)], "inox").T(M)            # collier commun, coussin noir et feuillard inox
    # faisceau du haut [F] : trois gros cables sous gaine rouge, de la cloison vers le demarreur ; embout metallique cote cloison, cable noir au-dela de la gaine [E]
    H1 = [V(7.33, 14.68, 68.75), V(6.90, 14.67, 67.95), V(5.60, 14.62, 66.90), V(4.50, 14.42, 65.95), V(4.10, 13.90, 64.90), V(3.80, 13.30, 64.35), V(3.45, 12.72, 64.06)]
    H2 = [V(8.60, 14.10, 68.95), V(8.55, 14.02, 68.2), V(8.75, 13.95, 67.47), V(9.59, 13.67, 66.65), V(10.70, 13.28, 65.92), V(11.79, 12.78, 65.47), V(12.75, 12.36, 65.18), V(13.35, 11.85, 65.02), V(13.55, 11.10, 64.98)]
    H3 = [V(13.66, 13.23, 69.0), V(13.55, 13.16, 68.3), V(13.40, 13.02, 67.4), V(13.30, 12.78, 66.6), V(13.42, 12.35, 66.05), V(13.62, 11.60, 65.92), V(13.60, 10.70, 66.02)]
    H5 = [V(14.72, 11.95, 70.9), V(14.85, 11.62, 68.5), V(15.0, 11.33, 68.04), V(15.08, 11.08, 67.45), V(15.04, 11.02, 66.95), V(14.92, 11.0, 66.55), V(14.82, 10.60, 66.25), V(14.70, 9.80, 66.25)]
    T_ = []
    for X, w_, z, suite in ((H1, .38, 70.9, [V(3.35, 11.9, 63.95), V(3.6, 10.4, 64.2), V(4.8, 8.3, 65.0), V(6.7, 6.2, 65.8), V(7.7, 5.1, 66.1)]), (H2, .345, 70.9, [V(13.35, 10.0, 65.15), V(12.4, 8.4, 65.7), V(10.9, 6.6, 66.6), V(9.4, 5.2, 67.2), V(8.0, 4.4, 67.4)]),
                            (H3, .41, 70.9, [V(13.35, 9.5, 66.3), V(12.6, 7.9, 66.9), V(11.0, 5.9, 67.6), V(9.4, 4.5, 68.0), V(8.1, 3.75, 68.1)]), (H5, .33, None, [V(14.4, 8.9, 66.6), V(13.4, 7.3, 67.4), V(11.4, 5.4, 68.3), V(9.6, 4.0, 68.7), V(8.2, 3.2, 68.7)])):
        q, P = gaine(X, w_); T_.append(P); r_ = r_ + q
        if z:                                                                                                                 # feuillard, embout et tige jusqu'a la cloison
            a, t = P[0], norme(P[0] - P[1]); n_ = n_ + _collier_vis(a - t * .24, t, w_, .30, (.6, .7, .1)); b = np.array([a[0], a[1], A_S - z - .05]); n_ = n_ + balaye(np.array([a - t * .1, a + t * .25, b]), [w_ * .78, w_ * .78, w_ * .72], 14, "mastic_creme" if X is H3 else "acier_usine")
    P1, P2, P3, P5 = T_
    q, u = tresses_arriere((H1, H2, H3, H5), A, r); h = h + q; n_ = n_ + u                                                       # cables du demarreur, petites tresses, cables du boitier dore
    lien(A, V(16.32, 11.05, 65.66), r + .02, (.5, .2, 1)); lien(P1, V(4.0, 13.78, 64.72), .40, (.2, .5, -1)); lien(P1, V(7.1, 14.66, 68.35), .40, (.5, 1, 0))
    lien(P2, V(9.62, 13.66, 66.63), .375, (.6, .6, .5)); lien(P2, V(11.79, 12.78, 65.47), .375, (.7, -.3, .6)); lien(P2, V(13.40, 11.7, 65.0), .375, (.8, .2, -.4))
    q, k = gaines_fluides(); r_ = r_ + q; n_ = n_ + k                                                                      # durites roses, carburant, huile
    return r_, Piece(), h, n_


def durites():
    """Gaines anti-feu, gaines annelees, faisceaux tresses et leurs colliers."""
    L = [a + b for a, b in zip(durites_avant(), durites_arriere())]; L[1].angle = 70.0; return tuple(L)      # ondes des gaines annelees : crete ronde, creux vif


def vanne_cloison():
    """Vanne noire verticale fixee a la cloison derriere le montant [V], sa plaque, son raccord a ressort de rappel, sa ferrure verte. Fonction exacte non identifiee ; [E] robinet coupe-feu du carburant."""
    import pieces_moteur as PM
    M = repere(V(17.3, 5.75, 67.95), (0, 1, 0), (0, 0, -1)); f = "noir_brillant"; P_ = PM.plein
    p = P_([(-.35, .34), (-.02, .38), (0, .56), (.06, .62), (1.55, .62), (1.64, .50), (1.66, .40), (1.80, .38)], 26, f, seuil=35).T(M) + six_pans(.62, .28, fin="acier_sombre", z0=1.78).T(M) + six_pans(.42, .20, fin="bronze", z0=2.05).T(M)
    p = p + PM.anneau(.62, .70, .60, .645, 22, "acier_sombre").T(M) + PM.anneau(1.36, 1.44, .60, .645, 22, "acier_sombre").T(M)
    p = p + ressort_simple(M @ tra(0, 0, 2.24), .17, .032, 1.05, 6) + tige(2.22, 3.35, .075, 8, "inox").T(M) + P_([(3.27, .18), (3.44, .20), (3.50, .13)], 14, "inox_poli").T(M)
    p = p + bloc(rect(1.15, .95, .10, 0, -.85), .56, .64, .01, "noir_satin").T(repere(M[:3, 3], (.88, 0, .47), (-.47, 0, .88)))
    # platine creme a l'arriere, ferrure verte vers la cloison
    p = p + boite((16.75, 16.86), (5.6, 8.9), (A_S - 69.2, A_S - 68.0), "boitier_beige", .02) + aux(PM.creuse(.12), [(0, 0), (0, .85)], 0).T(repere(V(16.86, 7.3, 68.35), (1, 0, 0), (0, 0, 1)))
    p = p + PM.bride_coussin(V(17.3, 6.75, 67.95), (0, 1, 0), .62, (-.55, 0, -.83), lp=.10, l=.30, ep=.06, fin="gaine_noire", vis=False, n=20)
    c = adouci([(68.72, 5.6), (70.9, 4.9), (70.9, 9.0), (69.3, 8.2), (68.72, 7.4)], [.30, .05, .05, .5, .3]); p = p + bloc(c, 17.62, 17.72, .02, "primaire_vert").T(np.array([[0, 0, 1, 0], [0, 1, 0, 0], [-1, 0, 0, A_S], [0, 0, 0, 1.0]])) + boite((17.62, 18.5), (5.0, 8.9), (A_S - 70.94, A_S - 70.84), "primaire_vert", .02) + aux(PM.boulon(.17), [(0, -1.2), (0, 0), (0, 1.2)], 0).T(repere(V(18.15, 6.95, 70.84), (0, 0, 1), (1, 0, 0)))
    return p + boite((16.80, 17.68), (6.35, 6.47), (A_S - 69.6, A_S - 68.45), "primaire_vert", .02)


def ressort_simple(M, R, r, h, tours):
    """Ressort helicoidal ferme aux deux bouts, axe z du repere M."""
    t = np.linspace(0, 2 * math.pi * tours, int(tours * 10) + 1); return balaye(np.array([(M @ np.array([R * math.cos(a), R * math.sin(a), r + (h - 2 * r) * a / t[-1], 1]))[:3] for a in t]), r, 6, "acier_usine")


def boitiers_divers():
    """Boitier electronique dore [F], derriere la poulie du compresseur : regulateur de tension de l'alternateur de secours [E], sur deux rails visses a la cloison ; ses deux prises, au flanc gauche, recoivent les gros cables noirs. Petit miroir de lecture du niveau d'huile, tenu a la poutre."""
    import pieces_moteur as PM
    f = "or_verin"; M = repere(ps(.9, 10.95, 60.75), (0, 1, .05), (0, 0, -1)); v = PM.creuse(.12, n=8)                          # x vers l'arriere, y vers la droite, z vers le haut
    p = bloc(rect(3.2, 3.0, .08, pas=45), 0, 2.10, .03, f, bas=.03).T(M) + bloc(rect(3.26, 3.07, .10, pas=45), 1.86, 2.20, .05, f, bas=.012).T(M) + aux(v, [(x, y) for x in (-1.42, 1.38) for y in (-1.30, 1.30)], 2.2).T(M)
    # flasque arriere [F] : tole qui deborde du boitier, coin gauche coupe, quatre vis
    p = p + bloc([(-1.60, .0), (1.60, .0), (1.60, 2.32), (-1.22, 2.32), (-1.60, 1.94)], 1.60, 1.67, .012, f, bas=.012).T(M @ np.array([[0, 0, 1, 0], [1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1.0]])) + aux(PM.tete_vis(.09, 8), [(y, z) for y in (-1.36, 1.36) for z in (.25, 1.70)], 1.67).T(M @ np.array([[0, 0, 1, 0], [1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1.0]]))
    p = p + aux(PM.tete_vis(.075, 8), [(x, 2.04) for x in (-1.3, .0, 1.3)], 1.535).T(M @ np.array([[1, 0, 0, 0], [0, 0, -1, 0], [0, 1, 0, 0], [0, 0, 0, 1.0]]))
    E = repere((M @ np.array([-1.05, -1.5, 1.42, 1]))[:3], (1, 0, 0), M[:3, 2]); p = p + bloc(rect(.80, .42, .02), 0, .02, .003, "interieur_noir").T(E) + somme([boite((-.36, .36), (y - .012, y + .012), (.015, .026), "peinture_blanche").T(E) for y in (-.15, -.07, .10, .16)])
    # deux rails en U, de la cloison jusque sous l'avant du boitier, chacun visse a la cloison par sa semelle
    for x in (.1, 1.8):
        p = p + extrusion([(-.24, 0), (.24, 0), (.24, .17), (.18, .17), (.18, .06), (-.18, .06), (-.18, .17), (-.24, .17)], A_S - 70.95, A_S - 59.25, fin="primaire_vert").T(tra(x, 10.775, 0)) + bloc(rect(.85, .95, .10, 0, 0, pas=45), 0, .07, .012, "primaire_vert").T(repere(V(x, 10.62, 70.97), (0, 0, 1), (1, 0, 0))) + aux(PM.boulon(.15, tige_=.05, n=8), [(-.28, -.30), (.28, -.30)], .07).T(repere(V(x, 10.62, 70.97), (0, 0, 1), (1, 0, 0)))
    # miroir [F] (vues 865 et 872) : languette vert pale a bout rond, glace, deux vis en haut, une en bas ; marquage illisible sur la photo, laisse illisible
    # sa place se lit sur les photos ; l'ame de la poutre descendant ici plus bas que sur l'avion, il est tenu devant elle par deux entretoises [E], la pointe devant le boitier
    k = .93; M = repere(np.array([2.66, 13.90, A_S - 61.14]), (1, 0, 0), norme(np.array([0, -.955, -.297]))); c = adouci([(k * a, k * b) for a, b in ((-1.18, -.68), (-1.18, .68), (.62, .68), (1.18, .40), (1.18, -.40), (.62, -.68))], [.22, .22, .55, .46, .46, .55])
    p = p + bloc(c, -.055, .055, .022, "vert_pale").T(M) + bloc(rect(1.25, .86, .04, -.12, 0), .054, .066, .004, "interieur_noir").T(M) + bloc(rect(1.20, .81, .03, -.12, 0), .06, .074, .004, "acier_poli").T(M) + aux(PM.tete_vis(.085, 9), [(-.91, -.41), (-.91, .41), (.82, 0)], .055).T(M)
    p = p + somme([boite((x - .020, x + .020), (y, y + l), (.050, .058), "interieur_noir").T(M) for x, L in ((-.96, ((-.24, .12), (-.08, .15), (.10, .13))), (-.875, ((-.19, .09), (-.06, .08), (.05, .14)))) for y, l in L])
    return p + aux(PM.plein([(-.43, .12), (-.05, .12)], 10, "visserie"), [(-.91, -.41), (-.91, .41)], 0).T(M)


# ================================================================== poutre centrale
def longeron():
    """Poutre superieure, primaire vert, sous la bande centrale : lame fixe des deux charnieres et ses noeuds, broche, goupilles filetees au pas de 2,745 in, ame pliee, tole presque horizontale a quatre trous ronds a bord tombe, gousset boulonne. Releve sur la video (865, 906, 874, 873), camera recalee."""
    import pieces_capot as PC
    f = "primaire_charniere"; p = Piece(); S0, S1 = 34.60, 69.0; (a, u), (b, _) = PC.charniere(1), PC.charniere(-1); o = (PC.sur_axe(S0, 1) + PC.sur_axe(S0, -1)) / 2; u = np.array([0, u[1], u[2]]); u = norme(u); k = 1 / -u[2]; L = (S1 - S0) * k; h = np.cross(u, (1.0, 0, 0)); h = h if h[1] > 0 else -h
    M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = (1, 0, 0), h, u, o; H = M @ np.array([[0, 1, 0, 0], [0, 0, 1, 0], [1, 0, 0, 0], [0, 0, 0, 1.0]])      # M : (x, hauteur depuis l'axe, longueur vers l'arriere) ; H : (longueur, x, hauteur)
    trous = [((s - S0) * k, 0.0) for s in (42.8, 50.0, 57.2, 64.4)]; p = p + extrusion([(0, -2.20), (L, -2.20), (L, 2.20), (0, 2.20)], -.72, -.66, [cercle(x, y, 1.45, 28) for x, y in trous], f).T(H)
    p = p + somme([revolution([(-.66, 1.49), (-.655, 1.45), (-.72, 1.41), (-.84, 1.41), (-.84, 1.455), (-.74, 1.455)], 28, f, seuil=50).T(H @ tra(x, y, 0)) for x, y in trous])
    p = p + extrusion([(0, -1.4), (0, 1.4), (-1.75, 1.0), (-1.75, -1.0)], -.72, -.66, fin=f).T(H)                                 # patte de l'avant
    x0 = PC.X_CHARN; A = [math.radians(q) for q in (-50, -10, 35, 80, 125, 170, 215, 238)]; S = [(x0 + .085 * math.cos(q), .085 * math.sin(q)) for q in A] + [(x0 + .005, -.215), (x0 + .070, -.215)]      # noeud : cylindre et sa patte jusqu'a la lame
    for c in (-1, 1):
        W = M @ np.diag([float(c), 1.0, 1.0, 1.0]); G = H @ np.diag([1.0, float(c), 1.0, 1.0])
        p = p + extrusion([(2.53, -.20), (2.53, -.50), (2.495, -.60), (2.43, -.675), (2.34, -.72), (2.18, -.72), (2.18, -.66), (2.325, -.66), (2.39, -.625), (2.44, -.57), (2.47, -.49), (2.47, -.20)], 0, L, fin=f).T(W)      # ame pliee
        p = p + bloc(rect(L, x0 + .07 - 2.36, .0, L / 2, (x0 + .07 + 2.36) / 2), -.25, -.19, .0, f).T(G)                           # lame fixe
        for s in PC.NOEUDS_FIXES:
            z = (s - S0) * k; p = p + loft([[(W @ np.array([x, y, z + e, 1]))[:3] for x, y in S] for e in (-.18, .18)], f)
        P = np.array([(W @ np.array([x0, 0, z, 1]))[:3] for z in (.10, L + .02)] + [(W @ np.array([x0 + .02, -.02, L + .14, 1]))[:3], (W @ np.array([x0 + .08, -.10, L + .20, 1]))[:3]]); p = p + balaye(P, .042, 6, "acier_usine", lg=40)      # broche, son bout replie a l'arriere
        N = revolution([(.0, .155), (.10, .155), (.125, .12), (.125, .0)], 6, "visserie") + revolution([(.0, .058), (.235, .058), (.25, .04), (.25, 0)], 7, "acier_poli")
        p = p + somme([N.T(W @ tra(2.80, -.25, (s - S0) * k) @ rot("X", 90)) for s in np.arange(35.37, 68.6, 2.745)])
        p = p + aux(revolution([(0, .062), (.030, .046), (.036, 0)], 6, f, seuil=70), [(y, z) for z in np.arange(.9, L - .4, 1.45) for y in (2.27,)], .0).T(W @ np.array([[1, 0, 0, 0], [0, 0, -1, -.72], [0, 1, 0, 0], [0, 0, 0, 1.0]]))
    # gousset a gauche, sous l'ame : bord avant oblique et plie, quatre rivets, un boulon
    q = lambda s, y: ((s - S0) * k, y - .70); C = adouci([q(37.74, 0), q(41.95, 0), q(41.60, -.18), q(40.25, -.66), q(39.55, -.74), q(39.30, -.62)], [0, 0, .2, .25, .2, .1]); Y = np.array([[0, 0, 1, 0], [0, 1, 0, 0], [1, 0, 0, 0], [0, 0, 0, 1.0]])
    p = p + extrusion(C, 2.36, 2.42, fin=f).T(M @ Y) + extrusion([q(37.74, .0), q(37.86, .0), q(39.42, -.62), q(39.30, -.62)], 2.20, 2.42, fin=f).T(M @ Y) + aux(rivet(.075, f), [q(s, -.09) for s in (39.22, 40.12, 40.93, 41.75)], 2.418).T(M @ Y) + ecrou(.19, tige_=.12).T(M @ Y @ tra(*q(39.85, -.47), 2.418))
    return p


# ================================================================== bati moteur


# ================================================================== plenum d'entree d'air


def _en_u(ext, inte, s0):
    """Anneau (contours exterieur et interieur) ampute de sa partie s < s0 : contour ferme en U."""
    def arc(C):
        C = [tuple(q) for q in C]; C = C if aire(C) > 0 else C[::-1]; n = len(C); i = next(i for i in range(n) if C[i - 1][1] <= s0 < C[i][1]); R = [C[(i + k) % n] for k in range(n) if C[(i + k) % n][1] > s0]; return [(R[0][0], s0)] + R + [(R[-1][0], s0)]
    return arc(ext) + arc(inte)[::-1]


# ================================================================== circuit de prelevement d'air (cote gauche)


# ================================================================== caisson isole


# ================================================================== alternateur de secours, compresseur, demarreur


# ================================================================== durites et harnais du compartiment


PRISES_CLOISON = ((-7.6, -11.2), (-9.8, -10.6))      # x, y des deux grosses prises de la cloison, en bas a droite, en face des connecteurs du moteur


def faisceaux_cloison():
    """Deux gros faisceaux blancs entre le moteur et le calculateur, qui est derriere la cloison : du dos des deux connecteurs du bas aux deux prises de la cloison, tenus ensemble par un collier double [E] ; cables de l'embrayage du compresseur de climatisation."""
    import pieces_moteur as PM
    h, n_, L = Piece(), Piece(), []; z = PM.L_FICHE * PM.R_CONNECTEURS + .05 - .04; r = .50
    for (x0, y0), (x, y) in zip(PM.CONNECTEURS_AR, PRISES_CLOISON):
        a = V(x0, y0, PM.S_CONNECTEURS + z); K = repere(V(x, y, 70.86), (0, 0, 1)); o = V(x, y, 70.86 - PM.L_FICHE * r + .04); q, X = PM.fil_souple([a, a + np.array([0, 0, -.55]), V((x0 + x) / 2, (y0 + y) / 2 - .42, 64.7), o + np.array([0, 0, .6]), o], .33, 16, "cable_blanc", .6, 6.0); h = h + q + PM.fiche(r, .33, 14, fin="acier_usine", fine=False, cannelures=13).T(K); L.append(X)
    (a, t), (b, _) = (au_long(X, _depuis(X, V(-7.6 - 1.1 * i, -11.0, 64.7))) for i, X in enumerate(L)); d = b - a; e = float(np.linalg.norm(d)) / 2
    for p, s_ in ((a, 1), (b, -1)): n_ = n_ + PM.bride(p, t, .33, d * s_, lp=max(.05, e - .42), vis=False)
    return h + n_ + PM.boulon(.15, tige_=.08, rondelle=False).T(repere((a + b) / 2, np.cross(t, d)) @ tra(0, 0, .035)) + cables_clim()


# ================================================================== radiateur d'huile, climatisation
# Radiateur d'huile, a gauche hors du puits du train : faisceau parallele au flanc, sous le caisson isole et a l'exterieur de la patte arriere de la jambe.
RAD = dict(c=(16.7, -19.23), s=56.6, incline=22.0, l=10.4, h=4.4, e=2.9)


def _repere_radiateur():
    """x vers l'arriere, y vers le haut du faisceau, z vers l'exterieur ; origine au centre du faisceau."""
    b = math.radians(RAD["incline"]); return repere(V(*RAD["c"], RAD["s"]), (math.cos(b), -math.sin(b), 0), (0, 0, -1))


def raccords_radiateur():
    """Les deux raccords d'huile du bloc thermostatique, du cote interieur : (point, direction)."""
    M = _repere_radiateur(); P = lambda x, z: (M @ np.array([x, .20, z, 1.0]))[:3]; return [(P(x, -3.30), norme(P(x, -3.5) - P(x, -3.3))) for x in (-3.28, -4.72)]


def radiateur_huile():
    """Radiateur d'huile, son bloc thermostatique, sa boite a air alimentee par l'entree NACA gauche et ses deux bras de reprise vers la cloison (emplacement gauche selon le PIM, position estimee)."""
    from pieces_capot import NACA, pt, abscisse
    f = "gris_radiateur"; M = _repere_radiateur(); l, h, e = RAD["l"], RAD["h"], RAD["e"]; W = lambda x, y, z: (M @ np.array([x, y, z, 1.0]))[:3]
    p = bloc(rect(l, h, .10), -e / 2, e / 2, .06, f, bas=.06).T(M)
    for i in range(10):
        y = -1.90 + i * .42; p = p + boite((-l / 2 + 1.1, l / 2 - 1.1), (y - .07, y + .07), (-e / 2 - .13, -e / 2 + .02), f).T(M)
    for i in range(24):                                                                                                     # ailettes entre les tubes, face visible
        x = -l / 2 + 1.25 + i * (l - 2.5) / 23; p = p + boite((x - .015, x + .015), (-1.95, 1.95), (-e / 2 - .07, -e / 2 + .02), f).T(M)
    for x in (-l / 2 + .45, l / 2 - .45):                                                                                   # boites a huile
        p = p + bloc(rect(1.10, h + .40, .28, x, 0), -e / 2 - .16, e / 2 - .02, .14, "alu_brut", bas=.14).T(M)
    for y in (-h / 2 - .08, h / 2 + .08):                                                                                   # joues
        p = p + boite((-l / 2 + .9, l / 2 - .9), (y - .07, y + .07), (-e / 2 - .10, e / 2 - .05), "alu_brut", .02).T(M)
    # bloc thermostatique, bouchons et raccords
    B = repere(W(-4.0, .20, -e / 2 - .10), W(0, 0, -1) - W(0, 0, 0), (0, 0, -1)); p = p + bloc(rect(2.9, 1.55, .28), 0, 1.28, .10, "alu_brut").T(B)
    p = p + (six_pans(1.05, .30, fin="nickel") + revolution([(.30, .36), (.62, .36), (.66, .30), (.66, 0)], 18, "nickel")).T(repere(W(-5.42, .20, -e / 2 - .74), (0, 0, 1)))
    for q, d in raccords_radiateur():
        p = p + (six_pans(1.05, .34, fin="nickel") + tige(-.6, .1, .5, 14, "alu_brut")).T(repere(q - d * .36, d))
    p = p + aux(chc(.15), [(x, y) for x in (-1.22, 1.22) for y in (-.56, .56)], 1.28).T(B)
    # boite a air : de la bouche NACA a toute la face exterieure du faisceau ; elle se resserre vers l'arriere
    s0 = NACA[0] + NACA[2]; l0 = abscisse(s0, y=NACA[1]); G = []

    def anneau(P, r=.22, m=6):
        """Rectangle a coins arrondis passant par quatre points (interieur bas, exterieur bas, exterieur haut, interieur haut)."""
        P = [np.asarray(q, float) for q in P]; R = []
        for i in range(4):
            a, b, c = P[i - 1], P[i], P[(i + 1) % 4]; ra = min(r, .45 * np.linalg.norm(a - b), .45 * np.linalg.norm(c - b)); u, v = b + norme(a - b) * ra, b + norme(c - b) * ra
            R += [(1 - t) ** 2 * u + 2 * t * (1 - t) * b + t * t * v for t in np.linspace(0, 1, m)]
        return R

    def bouche(s, k=0.0):
        g = NACA[3] / 2 + k; q = lambda m_, d: np.array(pt(s, l0 + m_, 1, d)); return [q(g, 1.27 + k), q(g, .22), q(-g, .22), q(-g, 1.27 + k)]
    z0 = e / 2 - .06; face = lambda x, dh, db: [W(x, -h / 2 + .04, z0), W(x, -h / 2 + .04, e / 2 + db), W(x, h / 2 - .04, e / 2 + dh), W(x, h / 2 - .04, z0)]
    a = bouche(s0 + .16); b = face(-l / 2 + 1.02, 1.62, .26); m_ = [u + (v - u) * .45 for u, v in zip(a, b)]; G = [anneau(a), anneau(bouche(s0 + .75)), anneau(m_), anneau(b, .16), anneau(face(-1.4, 1.30, .26), .16), anneau(face(1.8, .90, .24), .16), anneau(face(l / 2 - 1.02, .48, .22), .16)]
    p = p + loft(G, "composite_noir", bouts=(True, True)) + loft([anneau(bouche(s0 + s, k)) for s, k in ((.30, .02), (.32, .09), (.42, .12), (.52, .09), (.62, .12), (.70, .09), (.72, .02))], "caoutchouc_noir", bouts=(True, True))
    p = p + aux(rivet(.08), [(x, -h / 2 + .20) for x in np.linspace(-3.6, 3.7, 9)], 0).T(M @ tra(0, 0, e / 2 + .24) @ rot("Y", .4))
    # bras de reprise vers la cloison, embouts boulonnes
    for y, z, xf, yf in ((1.75, -1.15, 14.9, -17.0), (-1.75, -1.15, 14.55, -21.2)):
        a, b = W(l / 2 + .10, y, z), V(xf, yf, 70.92); d = norme(b - a); f_ = "primaire_vert"
        p = p + balaye(droite(a - d * .1, b), .26, 20, f_) + _anneau([(-.05, .24), (-.05, .38), (-.03, .40), (.66, .40), (.70, .38), (.78, .24)], 18, f_).T(repere(a, d)) + bloc(rect(1.5, 1.5, .25), 0, .10, .03, f_).T(repere(b + np.array([0, 0, .02]), (0, 0, 1))) + _anneau([(.08, .24), (.08, .44), (.62, .38), (.70, .24)], 18, f_).T(repere(b, -d))
        p = p + aux(ecrou(.17), [(sx * .53, sy * .53) for sx in (-1, 1) for sy in (-1, 1)], .10).T(repere(b + np.array([0, 0, .02]), (0, 0, 1)))
    return p


def grille_condenseur():
    """Pavillon et grille devant le condenseur : l'air vient du compartiment (aucune entree NACA a droite sur les photos)."""
    c = adouci([(-20.6, -17.6), (-13.2, -17.6), (-13.2, -7.4), (-21.6, -7.4)], .3); f = "composite_noir"; p = Piece()
    p = p + loft([[(x, y, A_S - s) for x, y in rentre(c, -k)] for s, k in ((53.04, .10), (52.70, .12), (52.42, .24), (52.24, .46), (52.18, .50), (52.16, .44), (52.34, .20), (52.62, .03), (52.98, -.04), (53.04, .10))], f)
    for y in np.arange(-17.2, -7.5, .48):
        x0 = -20.6 - (y + 17.6) / 10.2; p = p + tige(x0 - .02, -13.18, .035, 6, "inox").T(repere(ps(0, y, 52.66), (1, 0, 0)))
    for x in (-19.4, -17.2, -15.0):
        p = p + tige(-17.62, -7.38, .045, 6, "inox").T(repere(ps(x, 0, 52.73), (0, 1, 0)))
    return p + aux(chc(.12), [(x, y) for x, y in ((-20.3, -17.95), (-17.0, -17.95), (-13.6, -17.95), (-12.85, -14.2), (-12.85, -10.8), (-13.6, -7.05), (-17.2, -7.05), (-21.0, -7.05))], 0).T(repere(ps(0, 0, 52.30), (0, 0, 1), (1, 0, 0)))


def climatisation_droite():
    """Condenseur de climatisation, sa grille et sa soufflante (implantation estimee)."""
    Q = np.array([[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, -1, A_S - 1.0], [0, 0, 0, 1.0]]) @ tra(0, -2.0, 0); f = "gris_radiateur"
    p = bloc(adouci([(-20.6, -15.6), (-13.2, -15.6), (-13.2, -5.4), (-21.6, -5.4)], .3), 52.0, 54.6, .08, f, bas=.08).T(Q)
    for i in range(20):
        y = -15.1 + i * .49; p = p + boite((-20.4, -13.6), (y - .06, y + .06), (51.86, 52.02), f).T(Q)
    p = p + bloc(adouci([(-20.9, -15.9), (-12.9, -15.9), (-12.9, -5.1), (-21.9, -5.1)], .3), 54.6, 56.2, .12, "composite_noir").T(Q)
    M = Q @ tra(-17.2, -10.5, 56.2); p = p + _anneau([(-.2, 3.9), (.4, 3.75), (2.8, 3.75), (2.9, 3.65), (2.9, 3.35), (.6, 3.35), (-.2, 3.45)], 40, "noir_satin").T(M) + revolution([(.4, 0), (.4, 1.3), (3.2, 1.25), (3.4, 1.1), (3.4, 0)], 28, "alu_brut").T(M)
    for i in range(7):
        p = p + bloc(rect(2.2, .16, .05, 2.3, 0), 1.2, 2.3, .02, "gaine_noire").T(M @ rot("Z", 360 / 7 * i))
    for i in range(3):
        p = p + boite((1.1, 3.5), (-.12, .12), (2.7, 2.9), "noir_satin").T(M @ rot("Z", 120 * i + 20))
    p = p + grille_condenseur()
    for x, y in ((-14.0, -16.6), (-19.6, -16.6)):
        p = p + boite((x - .3, x + .3), (y - .1, y + .1), (57.0, 70.95), "primaire_vert", .05).T(np.array([[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, -1, A_S], [0, 0, 0, 1.0]]))
    p = p + balaye(coude([ps(-20.0, -7.2, 54.4), ps(-20.0, -4.6, 54.4), ps(-18.0, -1.0, 60.0), ps(-14.5, 4.4, 66.0), ps(-13.5, 6.0, 70.9)], 1.8, 11), .32, 20, "alu_brut", lg=10.0) + balaye(coude([ps(-14.4, -7.2, 54.4), ps(-14.4, -3.6, 54.6), ps(-14.0, 1.4, 60.0), ps(-10.5, 6.4, 66.0), ps(-9.6, 7.2, 70.9)], 2.0, 11), .42, 24, "alu_brut", lg=10.0)
    return p + _embase(ps(-20.0, -7.15, 54.4), (0, 1, 0), .32) + _embase(ps(-14.4, -7.15, 54.4), (0, 1, 0), .42)


# ================================================================== conduit d'admission et separateur inertiel
def _rect_sup(cx, cy, a, b, s, n=60, ex=.42, sourire=0.0):
    """Contour superelliptique ; sourire : creux du milieu, comme la bouche de la prise d'air."""
    t = np.linspace(0, 2 * math.pi, n, endpoint=False); x = cx + a * np.sign(np.cos(t)) * np.abs(np.cos(t)) ** ex
    return np.stack([x, cy + b * np.sign(np.sin(t)) * np.abs(np.sin(t)) ** ex - sourire * np.maximum(0, 1 - (x / 9.5) ** 2), np.full(n, A_S - s)], 1)


def _regulier(P, n=60):
    """Reechantillonne un contour ferme par quarts (droite, haut, gauche, bas), pour que les coupes se correspondent point a point."""
    P = np.asarray(P, float); i = int(np.argmax(P[:, 0])); P = np.roll(P, -i, 0); Q = np.vstack([P, P[:1]]); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]; g = int(np.argmin(Q[:, 0])); z = lambda a, b: float(np.interp(0, *(np.array(t)[np.argsort(Q[a:b, 0], kind="stable")] for t in (Q[a:b, 0], L[a:b]))))
    c = [0.0, z(0, g + 1), L[g], z(g, len(Q)), L[-1]]; u = np.concatenate([np.linspace(c[k], c[k + 1], n // 4, endpoint=False) for k in range(4)]); return np.stack([np.interp(u, L, Q[:, k]) for k in (0, 1)], 1)


def _coupe_prise(p, s, d=0.0, n=60):
    return np.c_[_regulier(K.contour_prise(p, 720, d), n), np.full(n, A_S - s)]


# Conduit derriere la couronne : station, hauteur du centre, demi-largeur, demi-hauteur ; paroi interieure, d'apres l'ecorche du PIM. Au-dela de s = 23, _forme_conduit().
CONDUIT = [(16.0, -17.35, 8.6, 3.05), (23.0, -17.55, 8.0, 3.55)]
S_BAC = (42.35, 52.62)                             # bac inferieur du plenum : bord avant du toit coupe, paroi arriere
Q_PLAN = np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, A_S], [0, 0, 0, 1.0]])      # contour (x, s) -> repere commun, extrusion suivant y
Q_COUPE = np.array([[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, -1, A_S], [0, 0, 0, 1.0]])     # contour (x, y) -> repere commun, extrusion suivant s


def plancher(s):
    """Plancher interieur du conduit. Il remonte devant le puits du train avant : pour a < -44, rien sous y = -15,2 (tete de jambe, came et leviers de direction) ; sous le plenum il gagne encore 0,4 in, car les galets de direction montent a y -15,03 vers a -53 au braquage de 28 deg."""
    if s > 43.2:
        return -15.03 + .41 * min(1, (s - 43.2) / 5.0)
    s0, y0, p, l1, y3, l2 = 30.0, -21.13, .80, 2.6, -15.03, 3.6; s1, y1, y2 = s0 + l1, y0 + p * l1 / 2, y3 - p * l2 / 2; s2 = s1 + (y2 - y1) / p; s3 = s2 + l2
    return y0 if s <= s0 else y0 + p * (s - s0) ** 2 / (2 * l1) if s < s1 else y1 + p * (s - s1) if s <= s2 else y3 - p * (s3 - s) ** 2 / (2 * l2) if s < s3 else y3


def _doux(s, S, Y):
    """Interpolation cubique monotone (Fritsch et Carlson) : passe par les memes points que la ligne brisee, sans aretes."""
    S, Y = np.asarray(S, float), np.asarray(Y, float)
    if s <= S[0] or s >= S[-1]:
        return float(Y[0] if s <= S[0] else Y[-1])
    h = np.diff(S); m = np.diff(Y) / h; d = np.zeros(len(S)); q = m[:-1] * m[1:] > 0; w1, w2 = 2 * h[1:] + h[:-1], h[1:] + 2 * h[:-1]
    d[1:-1][q] = ((w1 + w2)[q]) / (w1[q] / m[:-1][q] + w2[q] / m[1:][q]); d[0], d[-1] = m[0], m[-1]
    i = int(np.searchsorted(S, s) - 1); t = (s - S[i]) / h[i]; return float(Y[i] * (1 + 2 * t) * (1 - t) ** 2 + h[i] * d[i] * t * (1 - t) ** 2 + Y[i + 1] * t * t * (3 - 2 * t) + h[i] * d[i + 1] * t * t * (t - 1))


def _forme_conduit(s):
    """Demi-largeur, plancher, rayon du toit autour de l'axe du moteur, hauteur minimale du toit sous l'axe, rayons des coins bas et haut."""
    f = lambda S, Y: _doux(s, S, Y)                                                                          # toit : a plat devant l'arceau (la gaine rouge passe dessus), puis en selle sous l'arceau du bati et sous le cone du plenum
    T = [28.0, 31.0, 32.6, 34.5, 35.1, 35.66, 36.15, 36.6, 37.5, 38.6, 40.0, 42.4]
    return f([28, 32, 35.66, 38.6, 40], [7.78, 7.64, 7.62, 7.45, 7.30]), plancher(s), f(T, [13.76, 13.40, 12.74, 12.72, 13.10, 13.12, 12.95, 12.40, 11.40, 10.74, 10.56, 10.58]), f(T, [13.76, 13.40, 12.74, 12.72, 12.10, 10.95, 10.50, 10.0, 9.30, 8.64, 8.42, 8.42]), f([28, 32, 37, 40], [1.7, 1.1, .9, .75]), f([28, 32.6, 38], [1.5, .8, .5])


def toit(x, s, d=0.0):
    _, _, R, m, _, _ = _forme_conduit(s); a, b = math.sqrt(max((R - d) ** 2 - x * x, 0)), m - d; return -(a + b + math.hypot(a - b, .30)) / 2      # plus grand des deux, pli arrondi


def _anneau_conduit(s, d=0.0):
    """Coupe du conduit en 64 points appaires d'une station a l'autre : 4 quarts (milieu du flanc, coin, milieu du toit ou du plancher)."""
    w, yb, R, m, rb, rt = _forme_conduit(s); w, yb, rb, rt = w + d, yb - d, rb + d, rt + d; ym = (yb + toit(w, s, d)) / 2
    bez = lambda a, b, c: [((1 - t) ** 2 * a[0] + 2 * t * (1 - t) * b[0] + t * t * c[0], (1 - t) ** 2 * a[1] + 2 * t * (1 - t) * b[1] + t * t * c[1]) for t in (0, .22, .5, .78, 1)]
    h = toit(w, s, d); q1 = [(w, ym + (h - rt - ym) * k) for k in (0, .4, .8)] + bez((w, h - rt), (w, h), (w - rt, toit(w - rt, s, d))) + [((w - rt) * k, toit((w - rt) * k, s, d)) for k in (.90, .78, .64, .50, .36, .23, .11, 0)]
    q4 = [((w - rb) * k, yb) for k in (0, .11, .23, .36, .50, .64, .78, .90)] + bez((w - rb, yb), (w, yb), (w, yb + rb)) + [(w, ym + (yb + rb - ym) * k) for k in (.8, .4)]
    haut = q1 + [(-x, y) for x, y in q1[:-1][::-1]]; bas = [(-x, y) for x, y in q4[::-1]][:-1] + q4
    return np.array(haut + bas)


def _comme(P, Z):
    """Reechantillonne le contour dense P aux memes fractions de quart que l'anneau Z (64 points)."""
    P = np.asarray(P, float); P = np.roll(P, -int(np.argmax(P[:, 0])), 0); X = np.vstack([P, P[:1]]); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(X, axis=0), axis=1))]; g = int(np.argmin(X[:, 0]))
    z = lambda a, b: float(np.interp(0, *(np.array(t)[np.argsort(X[a:b, 0], kind="stable")] for t in (X[a:b, 0], L[a:b])))); c = [0.0, z(0, g + 1), L[g], z(g, len(X)), L[-1]]; n = len(Z) // 4; W = np.vstack([Z, Z[:1]]); u = []
    for k in range(4):
        l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(W[k * n:(k + 1) * n + 1], axis=0), axis=1))]; u.append(c[k] + (c[k + 1] - c[k]) * l[:-1] / l[-1])
    u = np.concatenate(u); return np.stack([np.interp(u, L, X[:, k]) for k in (0, 1)], 1)


S_CONDUIT = (28.0, 29.9, 30.8, 31.65, 32.15, 32.6, 33.5, 34.5, 34.8, 35.1, 35.66, 35.9, 36.15, 36.38, 36.6, 36.85, 37.1, 37.45, 37.8, 38.2, 38.6, 39.3, 40.0, 40.7, 42.4, 43.2, 48.2)


def gaine_conduit(d, fin, s0, s1):
    """Volume du conduit, paroi interieure grossie de d, de la couronne (s0) au fond du bac du plenum (s1)."""
    Z = _anneau_conduit(28.0, d); x = _comme(_rect_sup(0, CONDUIT[0][1], CONDUIT[0][2] + d, CONDUIT[0][3] + d, 16.0, 720)[:, :2], Z); y = _comme(K.contour_prise(K.COL, 720, .10 + d), Z); n = len(Z)
    S = [np.c_[y, np.full(n, A_S - s0)]] + [np.c_[y + (x - y) * t, np.full(n, A_S - s)] for s, t in ((11.2, .12), (13.0, .5), (14.6, .86))]
    S += [np.c_[_comme(_rect_sup(0, y_, a + d, b + d, s, 720)[:, :2], Z), np.full(n, A_S - s)] for s, y_, a, b in CONDUIT] + [np.c_[_anneau_conduit(s, d), np.full(n, A_S - s)] for s in S_CONDUIT + (s1,)]; return loft(S, fin, bouts=(True, True))


def section_conduit(s):
    P = _anneau_conduit(s); x, y = P[:, 0], P[:, 1]; return abs(float(x @ np.roll(y, -1) - y @ np.roll(x, -1))) / 2


def _rampe(t=0.0, h=0.0):
    """Repere pose sur la partie plane du plancher montant : x en travers, y le long de la montee, z vers l'interieur du conduit ; t : le long de la montee depuis le milieu."""
    s = 34.86; u = norme((0, .80, -1.0)); n = norme((0, 1.0, .80)); return repere(np.array(ps(0, plancher(s), s)) + u * t + n * h, n, (1, 0, 0))


def de_objet(o):
    """Relit un objet booleen comme une Piece (repere H, pouces), avec ses UV et ses finitions, puis le retire de la scene."""
    me = o.data; uv = me.uv_layers.active.data; p = Piece(); M = np.linalg.inv(np.diag([IN, IN, IN, 1.0]) @ VERS_BLENDER); X = np.array([v.co[:] for v in me.vertices])
    p.ajoute((np.c_[X, np.ones(len(X))] @ M.T)[:, :3], [tuple(q.vertices) for q in me.polygons], [[tuple(uv[k].uv) for k in q.loop_indices] for q in me.polygons], [me.materials[q.material_index].name for q in me.polygons]); jette(o); return p


def tuyere():
    """Tuyere d'entree : bague claire au bout de la levre, entonnoir composite tisse, couronne gris bleute."""
    n = 120; b, c, sb, sc = K.BAGUE, K.COL, K.S_BAGUE, K.S_COL; f, m, x = "composite_tisse", "alu_brut", "composite_int"; t = lambda s: min(1.0, max(0.0, (s - sb - .3) / (sc - sb - .5)))
    R = [(b, sb + .02, .03, m), (b, sb - .012, .0, m), (b, sb - .012, -.040, m), (b, sb + .02, -.055, m), (b, sb + .06, -.055, "interieur_noir"), (b, sb + .065, -.045, f), (b, sb + .19, -.045, m), (b, sb + .195, -.058, m), (b, sb + .225, -.058, m), (b, sb + .23, -.042, f)]
    R += [(K.entre(b, c, t(s)), s, -.042 * (1 - t(s)), f) for s in (4.9, 5.8, 6.7, 7.6, 8.5, 9.4)] + [(c, sc - .20, 0, "bord_lavande"), (c, sc - .215, -.13, "bord_lavande"), (c, sc - .16, -.17, "bord_lavande"), (c, sc + .04, -.17, "bord_lavande"), (c, sc + .08, -.12, "interieur_noir"), (c, sc + .09, .10, x), (c, sc + .09, .22, x)]
    R += [(K.entre(b, c, t(s)), s, .13, x) for s in (9.0, 7.7, 6.4, 5.1)] + [(b, sb + .06, .13, x), (b, sb + .02, .03, m)]
    p = loft([_coupe_prise(q, s, d, n) for q, s, d, _ in R], f)
    for i, q in enumerate(R[:-1]):
        for k in range(i * n, (i + 1) * n):
            p.m[k] = q[3]
    return p


def equipements_prise():
    """Details visibles au fond de la bouche : equerre a quatre lumieres, deux pattes et leur tige, deux embouts, rivets lateraux."""
    p = Piece(); f = "primaire_vert"; X = lambda x, y, s: repere(ps(x, y, s), (0, 0, 1), (1, 0, 0))
    q = [(-8.85, -14.86), (-8.95, -15.45), (-8.75, -15.52), (-7.45, -15.05), (-7.42, -14.42), (-8.3, -14.50)]
    p = p + extrusion(adouci(q, .10), -.03, .03, [adouci(rect(.10, .30, .04, x, y), .03)[::-1] for x, y in ((-8.62, -15.10), (-8.30, -14.98), (-7.98, -14.87), (-7.68, -14.76))], f).T(np.array([[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, A_S - 10.9], [0, 0, 0, 1.0]]))
    for c, xp, yp, xs, ys in ((-1, -8.25, -14.85, -6.65, -16.0), (1, 7.45, -15.55, 5.10, -16.75)):                             # pattes et sondes : places relevees sur trois photos (0,4 in pres) [P]
        g = [(-.42, .40), (.42, .40), (.42, -.10), (.26, -.52), (0, -.68), (-.26, -.52), (-.42, -.10)]; M = X(xp, yp, 14.4); p = p + bloc(adouci(g, .12), -.04, .04, .015, f).T(M) + aux(bombee(.10, "visserie"), [(-.18, .12), (.18, .12), (0, -.28)], .04).T(M)
        l = 8.75 - abs(xs); p = p + tige(0, l - .30, .11, 10, "anodise_noir").T(repere(ps(c * 8.75, ys, 15.2), (-c, 0, 0))) + _anneau([(0, .06), (0, .20), (.34, .20), (.42, .14), (.42, .07), (.2, .06)], 14, "cable_blanc").T(repere(ps(xs + c * .30, ys, 15.2), (-c, 0, 0)))      # embout blanc creme
        for s, y in ((11.6, -16.62), (12.6, -16.72), (14.2, -16.95), (16.4, -17.1)):
            p = p + rivet(.13, "visserie").T(repere(ps(c * float(np.interp(s, [10.3, 13, 16, 23], [9.10, 8.90, 8.60, 8.0])), y, s), (-c, 0, 0)))
    a, b = np.array(ps(-8.2, -14.98, 14.4)), np.array(ps(7.4, -15.68, 14.4)); return p + tige(0, float(np.linalg.norm(b - a)), .045, 6, "visserie").T(repere(a, b - a))


def degivrage_levre():
    """Rechauffage permanent de la levre : une prise dans la tubulure d'echappement gauche, un retour dans la droite."""
    p = Piece(); f = "inox"
    for c in (1, -1):
        P = [ps(c * 8.05, -12.98, 4.32), ps(c * 8.05, -12.98, 8.0), ps(c * 8.05, -12.90, 11.4), ps(c * 9.3, -10.6, 13.4), ps(c * 10.7, -7.0, 14.2), ps(c * 12.0, -4.05, 14.75)]
        u = norme(np.array(P[-2]) - np.array(P[-1])); p = p + balaye(coude(P, 1.9, 11), .44, 24, "inox_tube", lg=10.0) + _embase(P[0], (0, 0, -1), .44) + _embase(P[-1], u, .44) + _plein([(-.60, .66), (-.10, .66), (-.02, .60)], 20, f).T(repere(P[-1], u))      # bossage soude sur la tubulure [E]
    return p


def conduit_admission():
    """Conduit d'air sous le moteur, de la couronne jusqu'au plenum : son plancher remonte devant le puits du train avant et son toit epouse le moteur. Rend le conduit et ses brides."""
    from pieces_capot import tole
    f, g = "composite_int", "interieur_noir"; KW = dict(souder=0); sc = K.S_COL + .09
    o = objet(gaine_conduit(.12, f, sc, S_BAC[1]), "CONDUIT_ADMISSION", **KW); i = objet(gaine_conduit(0, f, sc - .3, S_BAC[1] - .12), "dedans", **KW)
    c = objet(boite((-9.0, 9.0), (-13.45, -4.0), (A_S - 54.0, A_S - S_BAC[0]), f), "haut", **KW)                              # au droit du plenum, le conduit n'est plus qu'un bac ouvert
    b = objet(extrusion(rect(12.4, 5.3, .25), -.5, .5, fin=g).T(_rampe()), "volet", **KW)                                       # logement du volet de derivation
    booleen(o, [i, c, b]); jette(i, c, b); nettoie(o, .12)
    p = Piece(); s, y, a, b = CONDUIT[1]                                                                                    # bride avant ; bandeau au bout du toit, contre le plenum
    p = p + loft([_rect_sup(0, y, a + .12 + k, b + .12 + k, s + ds, 60) for k, ds in ((0, -.35), (.35, -.30), (.35, .30), (0, .35), (0, -.35))], f)
    A = lambda s, d: [(x, y_, A_S - s) for x, y_ in _anneau_conduit(s, d)[1:30]]
    p = p + tole([A(41.72, .125), A(41.75, .20), A(42.27, .20), A(42.30, .125)], [A(s, .095) for s in (41.72, 41.75, 42.27, 42.30)], f)
    return o, p


def _derivation():
    """Chambre de derivation du separateur : elle prolonge le conduit tout droit sous le plancher montant ; paroi arriere devant l'ouverture du train."""
    f = "composite_int"; S = []
    for s, e in ((28.75, .05), (28.85, 0), (29.9, 0), (31.0, 0), (32.6, 0), (34.5, 0), (36.0, 0), (37.1, 0), (38.0, 0), (39.0, 0), (40.12, 0), (40.30, .18)):
        w = _forme_conduit(s)[0] + .195 - e; y0, y1 = -21.42 + e, plancher(s) - .12 + (1.05 if s < 36 else 1.05 - .16 * (s - 36)) - e; S.append([(x, y, A_S - s) for x, y in adouci([(w, y0), (w, y1), (-w, y1), (-w, y0)], [.75, .10, .10, .75], 19)])
    o = objet(loft(S, f, bouts=(True, True), lg=60), "derivation", souder=0); d = objet(gaine_conduit(.095, f, K.S_COL + .09, S_BAC[1]), "conduit", souder=0); booleen(o, [d]); jette(d); nettoie(o, .4); return o


CHEMIN_SORTIE = {1: ((7.55, -18.45, 37.6), (9.3, -18.52, 37.75), (11.3, -19.10, 39.2), (12.5, -20.2, 42.0), (12.75, -21.0, 45.5), (12.6, -21.15, 50.0), (12.35, -21.2, 54.0), (12.25, -21.2, 58.2), (11.8, -21.2, 60.9), (11.5, -21.6, 62.8), (11.40, -22.6, 64.05), (11.40, -23.95, 64.50)),
                 -1: ((-7.55, -18.45, 37.6), (-9.4, -18.47, 37.8), (-11.7, -18.80, 39.2), (-13.4, -19.8, 41.8), (-13.85, -20.75, 45.0), (-13.8, -21.0, 51.0), (-13.55, -21.1, 56.6), (-12.7, -21.15, 60.2), (-11.7, -21.6, 62.8), (-11.40, -22.6, 64.05), (-11.40, -23.95, 64.50))}
R_SORTIE = 1.65


def _bague(P, d0, l, r, ep, fin, n=30):
    """Bande d'epaisseur ep serree sur la gaine P (rayon r), de largeur l, centree a l'abscisse d0 : elle suit la courbe de la gaine, memes anneaux inclines."""
    P = np.asarray(P, float); L = longueur(P); d = np.diff(P, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; T = np.vstack([d[:1], d[1:] + d[:-1], d[-1:]]); T /= np.linalg.norm(T, axis=1)[:, None]; a, b = d0 - l / 2, d0 + l / 2; M = [(float(k), r + ep) for k in L if a + .05 < k < b - .05]; c = .02
    D = [(a, r * .985)] + ([(a, r + ep - c), (a + c, r + ep)] + M + [(b - c, r + ep), (b, r + ep - c)] if ep > .1 else [(a, r + ep)] + M + [(b, r + ep)]) + [(b, r * .985)]; S = []
    for k, R in D:
        q = np.array([np.interp(k, L, P[:, m]) for m in range(3)]); t = norme(np.array([np.interp(k, L, T[:, m]) for m in range(3)])); x = norme(np.array([0, 1.0, 0]) - t[1] * t); y = np.cross(t, x); S.append([q + R * (math.cos(w) * x + math.sin(w) * y) for w in np.linspace(0, 2 * math.pi, n, endpoint=False)])
    return loft(S + S[:1], fin, lg=30)                                                                                      # bande fermee : le dedans, cache contre la gaine, ne coute rien en jeu


def _collier_plat(P, d0, r, tete, l=.36, ep=.04):
    """Collier plat a vis tangente : bande et cage de la vis."""
    a, t = au_long(P, d0); h = bloc(rect(l + .06, .52, .04), -.03, .20, .025, "inox").T(repere((r + ep, 0, 0), (1, 0, 0), (0, 0, 1))) + tige(-.40, .36, .105, 12, "inox").T(repere((r + ep + .10, 0, 0), (0, 1, 0))) + six_pans(.27, .13, fin="inox", deux_faces=True).T(repere((r + ep + .10, .36, 0), (0, 1, 0)))
    return _bague(P, d0, l, r, ep, "inox") + h.T(repere(a, t, tete))


def _collier_coussine(P, d0, r, patte, l=.70, lp=.60, ep=.12, dos=0.0):
    """Collier coussine d'une gaine : bande de caoutchouc, feuillard et patte vissee sur un support d'epaisseur dos."""
    a, t = au_long(P, d0); q = _bague(P, d0, l, r, ep, "gaine_noire") + _bague(P, d0, l * .40, r + ep - .02, .055, "inox")
    q = q + (bloc(rect(lp + .12, .14, .03, r + ep + lp / 2 - .04), -l * .30, l * .30, .015, "inox", bas=.015) + ecrou(.17, tige_=.10).T(repere((r + ep + lp * .62, .07, 0), (0, 1, 0))) + tige(0, .10, .15, 10, "inox").T(repere((r + ep + lp * .62, -.07 - dos, 0), (0, -1, 0)))).T(repere(a, t, patte)); return q


def sorties_separateur():
    """Derivation du separateur inertiel : la chambre sous le conduit et ses deux gaines, qui contournent le puits du train et finissent evasees dans les trous ronds du ventre."""
    from pieces_capot import y_bas, tole, SORTIE_X, SORTIE_A, SORTIE_R
    f, g = "composite_int", "interieur_noir"; p = de_objet(_derivation()); X = repere(ps(0, -18.2, 40.30), (0, 0, -1), (1, 0, 0))
    for x in (-5.2, -2.6, 0, 2.6, 5.2):                                                                                     # raidisseurs de la paroi arriere
        p = p + bloc(rect(.30, 5.2, .10, 0, -.15), -.04, .22, .04, f).T(X @ tra(x))
    p = p + aux(rivet(.10), [(x, y) for y in (-2.86, 2.62) for x in np.arange(-6.5, 6.6, 1.3)], 0).T(X)
    for c in (1, -1):
        for s in np.arange(29.6, 36.0, 1.05):                                                                               # rivets du rebord colle contre les flancs du conduit
            w = _forme_conduit(float(s))[0] + .195; p = p + rivet(.10).T(repere(ps(c * w, plancher(float(s)) + .55, s), (c, 0, 0)))
        P = allege(souple([V(*q) for q in CHEMIN_SORTIE[c]], .55), 7.0, 5.0); L = longueur(P); T = np.zeros_like(P); d = np.diff(P, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; T[0], T[-1] = d[0], d[-1]; T[1:-1] = d[1:] + d[:-1]; T /= np.linalg.norm(T, axis=1)[:, None]
        T[0] = (c, 0, 0); T[-1] = (0, -1, 0); n = 40; x = np.array([0, 1.0, 0]); A, B = [], []
        for q, t, l in zip(P, T, L):
            x = norme(x - (x @ t) * t); y = np.cross(t, x); r = R_SORTIE + .40 * max(0, 1 - (L[-1] - l) / 2.4) ** 1.6; C = lambda r: np.array([q + r * (math.cos(a) * x + math.sin(a) * y) for a in np.linspace(0, 2 * math.pi, n, endpoint=False)]); A.append(C(r)); B.append(C(r - .06))
        u = [norme((v[0] - P[-1][0], 0, v[2] - P[-1][2])) for v in A[-1]]                                                   # dernier anneau : suit la peau, dans la bague de la sortie
        for R_, G in ((SORTIE_R - .075, A), (SORTIE_R - .135, B)):
            G.append(np.array([(c * SORTIE_X + R_ * v[0], y_bas(c * SORTIE_X + R_ * v[0], A_S - SORTIE_A - R_ * v[2]) + .20, SORTIE_A + R_ * v[2]) for v in u]))
        p = p + tole(A, B, f, g, f, ferme=True); pte = (_forme_conduit(39.7)[0] - _forme_conduit(35.5)[0]) / 4.2; M = repere(np.array([c * (_forme_conduit(37.6)[0] + .195), *P[0][1:]]), norme((c, 0, pte))); r_ = R_SORTIE + .02      # la paroi se resserre vers l'arriere
        p = p + _anneau([(-.08, r_ - .04), (-.08, r_ + .52), (.08, r_ + .52), (.10, r_ + .50), (.12, r_ + .08), (.62, r_ + .04), (.62, r_ - .04)], 44, f, 30).T(M) + aux(chc(.15), [polaire(r_ + .33, 60 * i + 30) for i in range(6)], .10).T(M)      # collerette vissee
        for d0 in (5.6, 25.2):                                                                                              # manchettes souples, qui suivent la gaine, et leurs colliers
            p = p + _bague(P, d0, 1.9, R_SORTIE, .06, "caoutchouc_noir")
            for k in (-.64, .64):
                p = p + _collier_plat(P, d0 + k, R_SORTIE + .06, (c * .6, -.8, 0))
    # appuis : a droite, patte sous le condenseur ; a gauche, patte contre le radiateur d'huile
    d_ = float(np.interp(55.6, A_S - P[:, 2], L)); a, t = au_long(P, d_); p = p + _collier_coussine(P, d_, R_SORTIE, (0, 1, 0), dos=.08)      # P : gaine droite ; equerre rivetee sous le condenseur
    p = p + boite((a[0] - .15, a[0] - .07), (a[1] + R_SORTIE + .24, -17.90), (a[2] - .24, a[2] + .24), "inox", .015) + boite((a[0] - .15, a[0] + .95), (-17.965, -17.885), (a[2] - .24, a[2] + .24), "inox", .015) + aux(rivet(.09), [(a[0] + .42, a[2]), (a[0] + .75, a[2])], 0).T(np.array([[1, 0, 0, 0], [0, 0, -1, -17.965], [0, 1, 0, 0], [0, 0, 0, 1.0]]))
    P = allege(souple([V(*q) for q in CHEMIN_SORTIE[1]], .55), 7.0, 5.0); d_ = float(np.interp(58.2, A_S - P[:, 2], longueur(P))); a, _ = au_long(P, d_); R_ = _repere_radiateur(); w, v = R_[:3, 2], R_[:3, 1]      # gaine gauche ; w, v : travers et hauteur du radiateur
    yj = float((R_[:3, 3] - a) @ v) - RAD["h"] / 2 - .15; p = p + _collier_coussine(P, d_, R_SORTIE, tuple(w), dos=.08)                                                     # yj : dessous de la joue basse du radiateur
    Z = bloc([(1.96, .07), (2.92, .07), (2.92, yj - .08), (3.62, yj - .08), (3.62, yj), (2.84, yj), (2.84, .15), (1.96, .15)], -.24, .24, .015, "inox", bas=.015); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = w, v, np.cross(w, v), a
    p = p + Z.T(M) + somme([rivet(.09).T(repere(a + w * k + v * (yj - .08), -v)) for k in (3.12, 3.42)])
    p.angle = 38.0; return p


def separateur():
    """Deux volets du separateur inertiel : l'un le long du toit, l'autre couche dans le plancher montant ou il ferme la derivation ; axes, verin electrique et tringlerie, a gauche."""
    f = n_ = "interieur_noir"; X = lambda y, s: repere(ps(0, y, s), (1, 0, 0), (0, 0, -1)); p = Piece(); q = Piece(); xv = 9.0; xc = 7.05      # [V] fond du conduit tout noir ; xc : flanc du conduit, au dela les axes sont en acier nu
    c = [(-.25, .18), (.1, .22), (4.3, .08), (4.3, -.04), (.1, -.10), (-.25, -.06)]; y1, s1 = -13.15, 32.75
    p = p + extrusion(c, -6.95, 6.95, fin=f).T(X(y1, s1) @ rot("Z", -7)) + (tige(-7.9, xc, .16, 10, n_) + tige(xc, xv + .22, .16, 10, "acier_usine")).T(X(y1, s1))
    p = p + bloc(rect(12.24, 5.14, .20), -.085, .02, .02, f, bas=.02).T(_rampe()) + aux(rivet(.08), [(x, -2.25) for x in np.linspace(-5.6, 5.6, 10)] + [(c_ * 5.75, y) for c_ in (-1, 1) for y in np.linspace(-1.3, 2.3, 5)], .02).finition("noir_satin").T(_rampe())
    p = p + (tige(-7.9, -xc, .10, 10, "acier_usine") + tige(xc, xv + .22, .10, 10, "acier_usine")).T(_rampe(-2.62, .12) @ rot("Y", 90))      # charniere noyee dans la rampe : aucun gond visible au fond du conduit [V]
    # verin, le long du flanc gauche du conduit, devant l'arceau du bati
    b, a = V(xv, y1 - 1.9, s1), V(xv, -15.30, 24.35); d = norme(b - a); L = float(np.linalg.norm(b - a))
    q = q + revolution([(0, 0), (0, .72), (.1, .80), (4.2, .80), (4.3, .72), (4.3, .42), (7.0, .40), (7.05, .3), (7.05, .19), (L, .19)], 24, "anodise_noir").T(repere(a, d)) + bloc(rect(2.6, 1.5, .2), .3, 1.5, .08, "anodise_noir").T(repere(a + d * 1.6, (0, 1, 0), d))
    for w in (a, b):
        q = q + (tige(-.5, .5, .22, 12, "acier_usine") + ecrou(.24).T(tra(0, 0, .5))).T(repere(w, (1, 0, 0)))
    q = q + bloc(rect(1.2, 1.4, .3), -1.02, -.45, .05, "alu_brut").T(repere(a, (1, 0, 0), (0, 0, 1))) + connecteur(.32, 1.0, "acier_usine", "gaine_noire", 14, .7).T(repere(a + d * .4 + np.array([0, 1.5, 0]), (0, .3, -1)))
    h = (_rampe(-2.62, .12) @ np.array([0, 0, 0, 1.0]))[:3]; h[0] = xv; m = h + norme((0, 1.0, -.30)) * 1.75
    lev = lambda e, v, l: bloc(enveloppe([(0, 0, .42), (0, l, .30)], 16), -.12, .12, .03, "acier_usine").T(repere(e, (1, 0, 0), np.cross(norme(v), (1, 0, 0))))
    q = q + lev(V(xv, y1, s1), (0, -1, 0), 1.9) + lev(h, m - h, 1.75) + balaye([b + np.array([.24, 0, 0]), m + np.array([.24, 0, 0])], .13, 8, "acier_usine")
    for w in (b, m):
        q = q + (revolution([(-.12, .17), (-.12, .27), (.12, .27), (.12, .17)], 14, "acier_usine", ferme=True) + ecrou(.17, tige_=.08).T(tra(0, 0, .12))).T(repere(w + np.array([.24, 0, 0]), (1, 0, 0)))
    for y_, s_ in ((y1, s1), (h[1], A_S - h[2])):                                                                            # paliers des axes, sur le flanc
        w = _forme_conduit(s_)[0] + .12; q = q + (revolution([(-.05, .42), (.10, .42), (.14, .34), (.30, .30), (.30, .16)], 18, "alu_brut") + aux(ecrou(.12), [polaire(.52, 120 * i + 90) for i in range(3)], .03) + bloc(cercle(0, 0, .66, 20), -.05, .04, .015, "alu_brut")).T(repere(V(w + (.075 if y_ < -16 else 0), y_, s_), (1, 0, 0)))
    return p, q


# ================================================================== cloison pare-feu
# Bord de l'ouverture du train avant dans la cloison pare-feu, de bas en haut a gauche (x > 0) puis de haut en bas a droite. KT.DECOUPE_CLOISON, elargie la ou les pieces mobiles y passent :
# le corps du verin (x -5,70, y -15,07 a la cloison, train rentre), ses tuyaux (y -14,41) et sa durite (x -6,57), le levier de relais au braquage de 28 deg (x -7,11, y -22,95) et les cornieres des charnieres de trappe (x 6,74).
OUV_CLOISON = [(6.95, None), (6.95, -13.00), (4.50, -13.00), (4.50, -8.80), (-4.50, -8.80), (-4.50, -13.70), (-6.75, -13.70), (-6.75, -22.80), (-7.35, -22.80), (-7.35, None)]
PASSAGES_HARNAIS = ((8.55, -8.45), (-8.7, -8.45))                                                         # cables du moteur vers l'EEC : hors de la largeur du puits et au-dessus du raidisseur
TUYAUX_PUITS = ((6.62, -10.84), (-6.50, -10.74))                                                                       # tuyaux des angles du plafond du puits, qui debouchent ici
FLEXIBLES_VERIN = ((-6.62, -12.95), (-6.50, -11.85))                                                                   # flexibles hydrauliques du verin


def _omega(a, b, fin="cloison"):
    """Raidisseur de tole pliee en omega, de a a b dans le plan de la cloison, semelles rivetees."""
    a, b = np.array([*a, 0.0]), np.array([*b, 0.0]); d = norme(b - a); l = float(np.linalg.norm(b - a)); M = np.eye(4); M[:3, 0] = np.cross((0, 0, 1), d); M[:3, 1] = (0, 0, 1); M[:3, 2] = d; M[:3, 3] = a; n = max(2, round(l / 1.35))
    c = [(-.70, -.01), (.70, -.01), (.70, .05), (.42, .05), (.35, .08), (.31, .15), (.25, .46), (.21, .53), (.14, .56), (-.14, .56), (-.21, .53), (-.25, .46), (-.31, .15), (-.35, .08), (-.42, .05), (-.70, .05)]
    return extrusion(c, 0, l, fin=fin).T(M) + somme([_riv(.105).T(tra(*(a + d * (i + .5) / n * l + M[:3, 0] * e)[:2], .05)) for i in range(n) for e in (-.56, .56)])


def _traversees():
    """Plaques de traversee : une par groupe d'arrivees voisines, joint de mastic, rivets sur le pourtour, une bague par tube."""
    G = [[q] for q in PASSAGES]; i = 0
    while i < len(G):                                                                                                         # deux arrivees dont les bagues se toucheraient partagent la meme plaque
        k = next((k for k in range(i + 1, len(G)) if any(math.dist(a[:2], b[:2]) < a[2] + b[2] + .86 for a in G[i] for b in G[k])), None)
        if k is None: i += 1
        else: G[i] += G.pop(k); i = 0
    p = Piece()
    for g in G:
        k = lambda e: enveloppe([(x, y, r + .44 + e) for x, y, r, _ in g], 18 if g[0][2] > .3 else 14); p = p + extrusion(k(.05), -.01, .035, fin="mastic_gris") + bloc(k(0), .02, .075, 0, "inox") + somme([_bague_passage(r, w).T(tra(x, y)) for x, y, r, w in g])
        c = np.array(k(-.13)); c = np.vstack([c, c[:1]]); L = longueur(np.c_[c, np.zeros(len(c))]); m = max(4, round(L[-1] / 1.25)); p = p + aux(_riv(.09), [tuple(au_long(np.c_[c, np.zeros(len(c))], (j + .5) / m * L[-1])[0][:2]) for j in range(m)], .075)
    return p


def _bague_passage(r, genre):
    """Ce qui serre un tube a la cloison, axe z vers l'avant : g manchon de caoutchouc et son collier inox, c presse-etoupe nickele, r ecrou et bague de raccord."""
    import pieces_moteur as PM
    n = 18 if r > .3 else 11
    if genre == "g": return revolution([(.05, r - .012), (.05, r + .27), (.28, r + .10), (.56, r + .07), (.56, r - .012)], n, "gaine_noire", seuil=45, ferme=True) + PM.anneau(.34, .47, r + .06, r + .125, n, "inox") + boite((r + .10, r + .23), (-.13, .13), (.34, .47), "inox")
    if genre == "c": return six_pans(2 * (r + .19), .20, fin="nickel", z0=.06) + PM.plein([(.24, r + .165), (.45, r + .14)], n, "nickel", seuil=40) + PM.plein([(.44, r + .09), (.67, r + .02)], n - 1, "gaine_noire")
    return six_pans(2 * (r + .20), .24, fin="inox", z0=.06) + PM.plein([(.28, r + .135), (.56, r + .11)], n, "inox", seuil=40)


def _riv(d=.10, fin="visserie"):
    """Rivet de la cloison : bombe a huit pans, lisse, huit triangles."""
    return revolution([(0, d), (.42 * d, 0)], 8, fin, seuil=70)


def _cote(P, d):
    """Ligne brisee P decalee de d vers sa droite, angles vifs."""
    P = np.array(P, float); D = np.diff(P, axis=0); D /= np.linalg.norm(D, axis=1)[:, None]; N = np.stack([D[:, 1], -D[:, 0]], 1); Q = [P[0] + d * N[0]] + [P[i] + d * (N[i - 1] + N[i]) / (1 + N[i - 1] @ N[i]) for i in range(1, len(P) - 1)] + [P[-1] + d * N[-1]]; return [tuple(q) for q in Q]


def _entaille(C, e=0.0):
    """Contour ferme C entaille, par le bas, du passage du train avant elargi de e : l'arc qui reste, puis les dix points de l'ouverture, de droite a gauche dans le sens direct."""
    O = OUV_CLOISON; xg, xd = O[0][0] + e, O[-1][0] - e; P = [tuple(q) for q in C]; P = P if aire(P) > 0 else P[::-1]; n = len(P); bas = lambda q: xd < q[0] < xg and q[1] < -15; i = next(k for k in range(n) if bas(P[k]) and not bas(P[k - 1])); G = [P[(i + k) % n] for k in range(n)]; k = next(k for k in range(n) if not bas(G[k])); R = G[k:]
    y = lambda x, a, b: a[1] + (b[1] - a[1]) * (x - a[0]) / (b[0] - a[0]); d, g = R[0], R[-1]                              # sens direct : le bas se parcourt de x < 0 vers x > 0, R commence au bord x > 0 de l'entaille
    M = _cote([(x, -40.0 if y_ is None else y_) for x, y_ in O], e); return R + [(xd, y(xd, g, G[0]))] + M[1:-1][::-1] + [(xg, y(xg, G[k - 1], d))]


def _passe_tube(r_, fin="inox"):
    """Collerette de traversee : flasque visse et ecrou, axe z vers l'avant."""
    from pieces_moteur import plein
    return plein([(.012, r_), (.095, r_ - .02)], 18, fin) + aux(_riv(.10), [polaire(r_ - .10, 45 + 90 * i) for i in range(4)], .093)


def _tube_de_liaison(Q):
    """Tuyau rigide qui relie par-dessus l'ouverture les deux tuyaux des angles du puits : raccords passe-cloison, coudes et colliers."""
    import pieces_moteur as PM
    (xg, yg), (xd, yd) = TUYAUX_PUITS; P = np.array(coude([(xg, yg, .55), (xg, yg, 1.02), (xg, -8.1, 1.02), (5.75, -7.62, .86), (-4.55, -7.62, .86), (-5.22, -8.25, 1.02), (-5.22, -10.1, 1.02), (xd, yd, 1.02), (xd, yd, .55)], .42, 30)); p = balaye(P, .16, 12, "inox_tube"); L = longueur(P)
    for x, y in TUYAUX_PUITS: p = p + (_passe_tube(.50) + six_pans(.62, .24, fin="inox", z0=.09) + PM.bouchon_hex(.52, .26, .20, .40, "inox", 10).T(tra(0, 0, .32))).T(tra(x, y))
    for f in (.24, .42, .62): a, t = au_long(P, f * L[-1]); p = p + PM.bride(a, t, .16, (0, 0, -1), "gaine_noire", lp=.60, ep=.07)
    return p.T(Q)


def _coupleur():
    """Coupleur hydraulique auto-obturant et son capuchon, axe z vers l'avant."""
    from pieces_moteur import plein
    p = _passe_tube(.46) + six_pans(.70, .30, fin="inox", deux_faces=True, z0=.09) + plein([(.36, .32)] + [(z + a, b) for z in (.52, .70) for a, b in ((-.05, .34), (-.03, .37), (.03, .37), (.05, .34))] + [(.90, .33)], 18, "acier_usine")
    return p + plein([(.86, .38), (1.24, .39), (1.29, .34)], 16, "rouge_vif", seuil=30) + plein([(1.27, .13), (1.37, .12)], 8, "inox")


def cloison_pare_feu():
    """Tole inox a l'arriere du compartiment, ouverte au passage du train avant : elle separe le feu possible du moteur de la cabine. Raidisseurs rivetes, plaques de traversee des cables et des gaines, raccords des tuyaux du puits."""
    from pieces_capot import section
    C = section(K.S_CLOISON, 96); c = rentre([tuple(q) for q in C], .30); Q = np.array([[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, A_S - K.S_CLOISON], [0, 0, 0, 1.0]])
    p = extrusion(_entaille(c), -.06, 0, trous=[cercle(x, y, .49, 24)[::-1] for x, y in TUYAUX_PUITS] + [cercle(x, y, .40, 24)[::-1] for x, y in FLEXIBLES_VERIN], fin="cloison").T(Q); r = rentre(c, .10); s = rentre(c, 1.1)
    R, S = _entaille(r, .45), _entaille(s, .45); a, b = len(R) - 9, len(S) - 9                                               # cadre de rive, interrompu par l'ouverture : on garde l'arc, sans les bords de l'entaille
    p = p + extrusion([R[-1]] + R[:a] + (S[:b][::-1] + [S[-1]]), 0, .10, fin="primaire_vert").T(Q)
    # raidisseurs : entre les arrivees, jamais dessous
    for a_, b_ in (((.9, 9.0), (16.1, 9.0)), ((-.9, 9.0), (-16.1, 9.0)), ((9.7, -9.0), (21.6, -9.0)), ((-9.9, -9.0), (-21.6, -9.0)), ((12.76, -18.0), (12.76, -12.2)), ((-12.76, -18.0), (-12.76, -12.2)), ((0, 12.3), (0, 15.1))): p = p + _omega(a_, b_).T(Q)
    # renfort plie autour de l'ouverture du train avant : trois bandes ; il laisse la place aux ferrures des pattes de la jambe et a la semelle du relais de direction
    O = OUV_CLOISON; bf, hf = -16.74, -13.58                                                                                # bas et haut des ferrures A
    for T in ([(O[0][0], -23.35), O[1], O[2], O[3], O[4], (O[4][0], hf)], [(O[6][0], bf), (O[6][0], -21.38)]):
        p = p + extrusion(_cote(T, .62)[::-1] + _cote(T, .02), -.02, .09, fin="primaire_vert").T(Q); M_ = np.array([(*q, 0) for q in _cote(T, .34)]); L = longueur(M_); n = max(2, int(L[-1] / 1.15))
        for i in range(n):
            q = au_long(M_, (i + .5) / n * L[-1])[0]; p = p + _riv(.115).T(Q @ tra(q[0], q[1], .09))
    # caisson d'appui de la semelle du relais de direction, dont la face est a a -74,10
    x, y = KT.RELAIS_P[:2]; e = .10; p = p + bloc(adouci([(x - 1.85 - e, y - .80 - e), (x - .92, y - .80 - e), (x - .92, y + .40), (x + .90 + e, y + .40), (x + .90 + e, y + 1.62 + e), (x - 1.85 - e, y + 1.62 + e)], [.2, .1, .1, .1, .2, .2]), -.02, .745, .05, "cloison").T(Q)
    p = p + _traversees().T(Q) + _tube_de_liaison(Q) + somme([_coupleur().T(Q @ tra(x, y)) for x, y in FLEXIBLES_VERIN])
    P = np.array(r); L = longueur(np.vstack([P, P[:1]])); n = 66
    for i in range(n):
        q, t = au_long(np.vstack([np.c_[P, np.zeros(len(P))], np.r_[P[0], 0][None]]), (i + .5) / n * L[-1]); m = np.array([-t[1], t[0]])
        if not (O[-1][0] - .75 < q[0] < O[0][0] + .75 and q[1] < 0) and not (-10.2 < q[0] < -7.0 and q[1] < 0):
            p = p + _riv(.135).T(Q @ tra(q[0] + m[0] * .5, q[1] + m[1] * .5, .10))
    return p


def _sans_bord(p):
    """Ferme les coques ouvertes d'une piece : deux bords jumeaux sont relies par une bande, un long ruban recoit son dessous, un petit bord seul un fond. Le simulateur ne dessine pas une face vue de dos ; un fond pose contre une tole disparait au tri des faces cachees."""
    V = np.asarray(p.v, float); _, inv = np.unique(np.round(V, 5), axis=0, return_inverse=True); inv = np.asarray(inv).ravel(); E, mat = {}, {}
    for f, m in zip(p.f, p.m):
        for a, b in zip(f, f[1:] + f[:1]):
            k = (int(inv[a]), int(inv[b]))
            if k[0] != k[1]: E.setdefault((min(k), max(k)), []).append((k, a, b, m))
    suite = {}
    for q in E.values():
        if len(q) == 1: (a, b), i, j, m = q[0]; suite.setdefault(b, []).append((a, j, m))                                  # sens inverse du bord : celui du fond
    B = []
    while suite:
        a0 = next(iter(suite)); a, c, m = a0, [], None
        while a in suite:
            L = suite[a]; b, i, m = L.pop()
            if not L: del suite[a]
            c.append(i); a = b
            if a == a0: break
        if a == a0 and len(c) > 2: X = V[c]; g = X.mean(0); B.append(dict(c=c, m=m, g=g, r=float(np.linalg.norm(X - g, axis=1).mean()), n=norme(np.cross(X - g, np.roll(X, -1, 0) - g).sum(0))))
    vus, F, UV, M, u0 = set(), [], [], [], 20000.0
    for i, a in enumerate(B):
        if i in vus: continue
        vus.add(i); L = [(np.linalg.norm(a["g"] - b["g"]), j) for j, b in enumerate(B) if j not in vus and len(b["c"]) == len(a["c"]) and abs(a["n"] @ b["n"]) > .9 and np.linalg.norm(a["g"] - b["g"]) < .5 * min(a["r"], b["r"]) and .01 < abs(a["r"] - b["r"]) < .6 * max(a["r"], b["r"])]
        if L:
            j = min(L)[1]; vus.add(j); c, d = a["c"], B[j]["c"]; n = len(c); k = int(np.argmin([sum(np.linalg.norm(V[c[t]] - V[d[(k - t) % n]]) for t in range(n)) for k in range(n)])); w = float(np.linalg.norm(V[c[0]] - V[d[k]]))
            for t in range(n): e = float(np.linalg.norm(V[c[(t + 1) % n]] - V[c[t]])); F.append((c[t], c[(t + 1) % n], d[(k - t - 1) % n], d[(k - t) % n])); UV.append([(u0, 0), (u0 + e, 0), (u0 + e, w), (u0, w)]); M.append(a["m"]); u0 += e
        elif a["r"] > .6:                                                                                                       # long ruban ouvert dessous (levre, joint) : barreaux d'un bord a l'autre
            c = a["c"]; n = len(c); k = int(np.argmin([sum(np.linalg.norm(V[c[t]] - V[c[(k - t) % n]]) for t in range(n)) for k in range(n)])); t0 = next(t for t in range(n) if (k - 2 * t) % n in (0, 1)); w0 = 0.0
            for t in range(t0 + (1 if (k - 2 * t0) % n == 0 else 0), t0 + n // 2 + 1):
                i0, i1, j1, j0 = c[(t - 1) % n], c[t % n], c[(k - t) % n], c[(k - t + 1) % n]; q = [i0, i1, j1, j0]; q = [v for z, v in enumerate(q) if v != q[z - 1]]
                if len(set(q)) < 3: continue
                e, w = float(np.linalg.norm(V[i1] - V[i0])), float(np.linalg.norm(V[i1] - V[j1])); F.append(tuple(q)); UV.append([(u0 + e * (v in (i1, j1)), w * (v in (j0, j1))) for v in q]); M.append(a["m"]); u0 += e + (.0 if len(F) % 60 else 1.0)
        else:
            x = norme(V[a["c"][0]] - a["g"]); y = np.cross(a["n"], x); X = V[a["c"]] - a["g"]; F.append(tuple(a["c"])); UV.append([(u0 + a["r"] + float(q @ x), float(q @ y)) for q in X]); M.append(a["m"])
        u0 += 3 * a["r"] + 1
    p.f = list(p.f) + F; p.uv = list(p.uv) + UV; p.m = list(p.m) + M
    return p


def _fermees(f, quoi=None):
    """La meme fonction, dont les pieces (toutes, ou celles de rang quoi) sortent sans bord libre."""
    def g(*a, **k):
        q = f(*a, **k)
        return tuple(_sans_bord(x) if isinstance(x, Piece) and (quoi is None or i in quoi) else x for i, x in enumerate(q)) if isinstance(q, tuple) else _sans_bord(q) if isinstance(q, Piece) else q
    g.__name__ = f.__name__; g.__doc__ = f.__doc__
    return g


plenum, colliers_prelevement, radiateur_huile, climatisation_droite, equipements_prise, sorties_separateur = (_fermees(f) for f in (plenum, colliers_prelevement, radiateur_huile, climatisation_droite, equipements_prise, sorties_separateur))
durites = _fermees(durites, (0, 1, 3))                                                                                         # les tresses (rang 2) sont a la zone des cables
