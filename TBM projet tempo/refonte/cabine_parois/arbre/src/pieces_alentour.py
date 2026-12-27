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
C1 = V(15.67, 5.41, 35.31); D1 = norme((.58, -.81, .07)); N1 = norme((.67, .02, -.74)); X1 = norme((.42, -.83, .36))      # vanne carree : centre et sens de l'air ; [V] normale a la face visible et petit cote de la plaque, ajustes sur 865, 877 et 906 (3 pixels)
C2 = V(18.94, 2.46, 49.98); Z2 = norme((.23, .24, -.94)); X2 = norme((-.97, -.03, -.24))                                  # vanne horizontale : croisement avec l'axe vertical, sens de l'air, cote moteur
CLOISON_TUBES = ((15.0, 6.45, 1.05), (15.55, 12.3, .78), (17.15, 10.38, .60), (7.33, 14.68, .46), (8.60, 14.10, .44), (13.66, 13.23, .48), (14.72, 11.95, .50), (18.3, 10.7, .42), (17.2, 9.3, .40), (-17.6, 9.2, .40), (-3.4, 12.0, .52), (-2.1, 12.0, .52),
                 (-6.2, -8.6, .65), (10.7, -7.6, .40), (-13.5, 6.0, .5), (-9.6, 7.2, .6), (19.3, -11.9, .72), (18.0, -12.4, .62), (16.4, -13.5, .72))                      # traversees de la cloison (x, y, rayon)


def _q1():
    """Repere de la vanne carree : x suivant le petit cote de la plaque, y le long du boitier vers l'arriere, z vers l'observateur."""
    return repere(C1, N1, X1)


def _cable_vanne_carree():
    """Depart et sens du cable de la vanne carree : base sur la plaque en (-0,55 ; 2,48), corps coude couche vers le boitier de l'actionneur [V] (865, 877, 906)."""
    M = _q1() @ tra(-.55, 2.48, 1.67); return M, np.array([0, 0, .36]), norme((-.70, .40, .59))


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
    p = p + rev_s([(49.055, R - .026), (49.125, R - .026)], 76, "mastic_noir", ang0=-53, tour=286)
    # raccord inferieur (tole), jonctions, rivets ; derriere la face arriere du plenum, une tole ferme le dessus du bac [E]
    Q = np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, A_S], [0, 0, 0, 1.0]]); g = rect(14.5, 10.7, .85, 0, 47.1); h = rect(14.32, 10.52, .78, 0, 47.1)
    p = p + extrusion(_en_u(g, h, 42.0), -13.9, -9.3, fin=f).T(Q) + extrusion(_en_u(rect(15.20, 11.40, 1.0, 0, 47.1), rect(14.44, 10.64, .80, 0, 47.1), 42.42), -13.47, -13.34, fin=f).T(Q)
    p = p + bloc(adouci([(-7.25, 49.4), (7.25, 49.4), (7.25, 52.45), (-7.25, 52.45)], [0, 0, .85, .85]), -9.36, -9.28, .02, f).T(Q)
    p = p + somme([rivet(.11).T(repere(ps(x, -13.34, 47.1 + y), (0, 1, 0))) for x, y in [(sx * 7.42, y) for sx in (-1, 1) for y in np.linspace(-4.1, 4.7, 8)] + [(x, 5.52) for x in np.linspace(-6.4, 6.4, 8)]])
    # vis laiton du cone [V] (9,05 ; 8,0 ; s 37,5)
    p = p + (revolution([(-.05, .20), (.03, .20), (.04, .15)], 14, "cadmium_jaune") + bombee(.13, "cadmium_jaune").T(tra(0, 0, .03))).T(radial(37.31, 41.5, 12.11) @ rot("Y", 23))
    # sortie de la vanne de decharge du compresseur, cote droit
    M = radial(K.E_VANNE, 180)
    p = p + revolution([(9.05, 2.40), (12.8, 2.40), (12.8, 2.52), (9.05, 2.52)], 40, f, ferme=True).T(M) + revolution([(11.75, 2.5), (11.78, 3.05), (12.14, 3.05), (12.18, 2.5)], 40, f).T(M) + revolution([(12.6, 2.5), (12.6, 2.66), (12.84, 2.66), (12.84, 2.36)], 40, "gaine_noire").T(M)
    p = p + somme([boite((-2.38, 2.38), (y - .04, y + .04), (12.3, 12.75), f).T(M) for y in (-1.4, -.7, 0, .7, 1.4)])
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


def tubes_prelevement():
    f = "inox"; Q = _q2(); L = lambda *p: _l(Q, *p); S = lambda P, pas=.6: allege(souple(P, pas), 6.0, 5.0)
    # sortie P2.5 du moteur, tube superieur jusqu'a la vanne carree
    p = balaye(S([V(4.48, 11.04, 41.9), V(5.47, 11.30, 41.25), V(6.75, 11.35, 40.4), V(8.95, 10.62, 38.0), V(10.2, 10.35, 36.95), V(11.5, 9.9, 35.95), V(12.88, 9.1, 35.38), C1 - D1 * 3.25]), .675, 20, f, lg=10.0)
    p = p + revolution([(-3.15, .675), (-3.12, .74), (-2.55, .74), (-2.35, .80), (-1.95, .80), (-1.86, .92)], 24, f).T(repere(C1, D1))
    # col sous la vanne carree, rotule, coude en U puis montee vers la vanne horizontale
    p = p + revolution([(1.28, .92), (1.34, .80), (1.55, .74), (2.2, .72), (2.45, .80), (2.62, .74)], 24, f).T(repere(C1, D1))
    p = p + balaye(S([C1 + D1 * 3.6, C1 + D1 * 4.5, V(18.80, .75, 34.72), V(18.98, -.20, 34.78), V(18.82, -1.05, 35.35), V(18.35, -1.42, 36.55), V(17.78, -1.08, 38.20), V(17.32, -.38, 40.0), L(0, 0, -9.0), L(0, 0, -8.3)], .45), .69, 20, f, lg=10.0)
    # cylindre d'entree, bulbe, venturi et bride de la vanne horizontale
    p = p + revolution([(-7.55, .72), (-7.45, .84), (-7.28, .84), (-6.62, .84), (-6.50, 1.00), (-6.36, 1.07), (-2.92, 1.07)], 28, f, seuil=40).T(Q)
    p = p + revolution([(.36, 1.12), (.60, 1.21), (1.1, 1.245), (1.7, 1.25), (2.3, 1.19), (3.0, 1.0), (3.7, .78), (4.5, .62), (5.3, .555), (6.0, .555), (6.8, .61), (7.5, .70), (8.1, .77), (8.42, .80), (8.48, .95)], 30, f, seuil=60).T(Q)
    # gros tube jusqu'a la coupelle, puis cloison
    G = S([L(0, 0, 9.18), V(21.12, 4.88, 59.6), V(21.0, 5.22, 60.75), V(20.35, 5.50, 62.35), V(19.0, 5.62, 63.45), V(17.6, 5.62, 63.85), V(16.6, 5.62, 63.95)], .5); r = np.interp(longueur(G), [0, .25, .9], [.95, .90, .775])
    p = p + balaye(G, r, 24, f, bouts=False, lg=10.0)
    p = p + revolution([(-1.15, .77), (-1.05, .84), (-.92, .84), (-.62, 1.16), (-.55, 1.30), (-.48, 1.34), (.06, 1.34), (.16, 1.27), (.22, 1.10), (.42, .84), (.55, .78)], 34, f, seuil=35).T(repere(V(16.75, 5.62, 63.92), (-1, 0, -.09)))
    p = p + balaye(S([V(16.45, 5.62, 63.95), V(15.85, 5.75, 64.35), V(15.25, 6.05, 65.6), V(15.0, 6.35, 67.4), V(15.0, 6.45, 70.9)]), .76, 20, f, lg=10.0)
    # derivation verticale, manchon et ligne basse
    p = p + revolution([(-3.62, .50), (-2.75, .50), (-2.72, .60), (-1.98, .60)], 20, f).T(repere(C2, _d(Q, 0, 1, 0)))
    p = p + balaye(S([L(0, -4.9, 0), V(19.42, -3.0, 51.18), V(19.62, -4.2, 51.25), V(19.82, -5.6, 50.55), V(20.0, -6.62, 49.45), V(20.12, -6.92, 48.3), _bas(47.1)], .45), .50, 18, f, lg=10.0)
    p = p + balaye(droite(_bas(45.9), _bas(44.6)), .52, 18, f, bouts=False)
    p = p + balaye(S([_bas(40.4), _bas(38.6), V(19.30, -3.86, 37.45), V(18.72, -3.62, 36.35), V(18.28, -2.95, 35.45), V(17.85, -2.0, 35.05), V(17.35, -.75, 35.10), V(16.70, .15, 34.92), V(15.55, .60, 34.20), V(14.16, .78, 33.45), V(12.7, .95, 31.2), V(11.75, 1.40, 28.8), V(10.5, 1.90, 27.0), V(9.0, 2.2, 26.2)], .5), .50, 18, f, lg=10.0)
    P = S([V(15.0, .70, 33.88), V(14.16, .78, 33.45), V(12.9, .94, 32.2), V(11.9, 1.25, 31.1)], .4); p = p + balaye(P, .68, 18, "gaine_noire", lg=10.0) + tube(-.2, .2, .60, .72, 20, "inox", .01).T(repere(*au_long(P, .45)))
    d = norme((1, -.30, -.28)); return p + revolution([(-.05, 1.0), (.14, 1.0), (.16, .72), (.7, .64), (.7, .45)], 24, f).T(repere(V(9.05, 2.2, 26.2), d)) + aux(ecrou(.15), [polaire(.86, 60 * i) for i in range(6)], .14).T(repere(V(9.05, 2.2, 26.2), d))


def colliers_prelevement():
    """Colliers en V a goupille rouge, joints a rotule, clapet de la ligne basse."""
    Q = _q2(); L = lambda *p: _l(Q, *p); y = _d(Q, 0, 1, 0); z = _d(Q, 0, 0, 1); f = "inox_poli"
    p = collier_v(C1 - D1 * 2.92, D1, .72, .66, tete=(.45, .45, .77)) + collier_v(C1 + D1 * 1.95, -D1, .66, .50, tete=(-.35, -.15, .9)) + rotule(C1 + D1 * 3.42, D1, .74, 1.95, "inox")
    p = p + rotule(L(0, 0, -8.4), z, .76, 1.95, "inox") + collier_v(L(0, 0, -6.97), z, .84, .72, tete=_d(Q, -.25, .95, -.15))
    p = p + collier_v(L(0, 0, 8.80), -z, .86, .86, tete=(1, .12, 0)) + revolution([(8.42, .98), (8.50, 1.04), (9.10, 1.04), (9.18, .96)], 30, f).T(Q) + revolution([(9.16, 1.13), (9.25, 1.13), (9.31, 1.06), (9.40, .985), (9.50, .94), (9.50, .80)], 30, "inox", seuil=50).T(Q)
    # derivation verticale : collier en V, bague, manchon noir imprime
    p = p + collier_v(L(0, -2.50, 0), y, .55, .60, tete=_d(Q, -.15, 0, -1)) + revolution([(-3.86, .57), (-3.70, .54), (-3.20, .53), (-3.00, .58), (-2.88, .60)], 24, "inox_bleui").T(repere(C2, y)) + revolution([(-4.62, .815), (-4.40, .83), (-3.98, .82), (-3.88, .79), (-3.85, .74), (-3.85, .52)], 28, "acier_sombre", seuil=35).T(repere(C2, y)) + revolution([(-5.12, .55), (-5.12, .66), (-5.06, .70), (-4.86, .77), (-4.62, .816)], 28, "noir_satin", seuil=35).T(repere(C2, y)) + tube(-5.20, -5.11, .49, .57, 24, f, .015).T(repere(C2, y))      # [V] manchon de metal bruni, bande noire en bas (874, 877, 906)
    # ligne basse : raccord coulissant en inox, collier, clapet, collier
    a, b = _bas(44.0), _bas(40.9); d = norme(b - a); p = p + revolution([(0, .51), (.02, .60), (.10, .64), (.16, .73), (.34, .73), (.40, .64), (.92, .63), (.98, .73), (1.16, .73), (1.22, .62), (1.34, .51)], 28, "inox", seuil=30).T(repere(_bas(47.15), d))
    p = p + collier_v(_bas(44.35), d, .54, .56, tete=(1, .10, 0)) + revolution([(-.15, .56), (0, .74), (.25, .80), (.55, .80), (.62, .92), (1.0, .96), (1.75, .96), (1.82, .86), (2.35, .82), (2.45, .70), (2.75, .62), (3.1, .58), (3.2, .52)], 28, "inox", seuil=35).T(repere(a, d)) + collier_v(_bas(40.62), d, .54, .56, tete=(1, .15, 0))
    return p


def _repere_connecteur():
    """Repere du connecteur de l'actionneur : z le long du connecteur (vers l'arriere), y vers le haut ; direction relevee sur 865, 880, 892 et 906."""
    Q = _q2(); return repere(_l(Q, .28, 5.84, -1.47), _d(Q, .16, -.03, .985), _d(Q, 0, 1, 0))


def _connecteur_actionneur():
    """Connecteur visse directement sur le boitier [V] (892, 880) : bague bleue, corps bronze a pans, bague moletee, anneau poli, serre-cable a deux vis, etiquette, lien bleu, gaine a deux etages ; axe z, face du boitier en z = 0."""
    p = revolution([(-.12, .43), (.05, .43), (.07, .40)], 26, "acier_sombre", seuil=40) + tube(.05, .19, .36, .425, 28, "nylon_bleu"); c = []
    for k in range(6):                                                                                                        # six meplats, six secteurs canneles
        c += [(.415 * math.cos(math.radians(60 * k + a)), .415 * math.sin(math.radians(60 * k + a))) for a in (-15, 15)] + [((.425 if i % 2 else .402) * math.cos(math.radians(60 * k + 18.5 + 3.8 * i)), (.425 if i % 2 else .402) * math.sin(math.radians(60 * k + 18.5 + 3.8 * i))) for i in range(7)]
    p = p + bloc(c, .18, .76, .03, "bronze") + revolution([(.74, .385), (.87, .385), (.87, .44)], 28, "acier_usine", seuil=30)
    c = [((.485 if i % 2 else .462) * math.cos(math.pi * i / 26), (.485 if i % 2 else .462) * math.sin(math.pi * i / 26)) for i in range(52)]; p = p + bloc(c, .86, 1.20, .025, "acier_usine", bas=.025)
    p = p + revolution([(1.19, .455), (1.21, .485), (1.38, .485), (1.42, .455), (1.42, .37), (1.36, .345), (1.24, .30), (1.22, .25), (1.22, 0)], 30, "inox_poli", seuil=35) + tige(1.1, 2.15, .155, 12, "gaine_noire")
    for s_ in (-1, 1):                                                                                                        # deux machoires et leurs deux vis
        p = p + bloc(adouci([(-.40, .13), (-.17, .13), (-.10, .165), (.10, .165), (.17, .13), (.40, .13), (.40, .27), (.20, .36), (-.20, .36), (-.40, .27)], .03), 1.46, 1.74, .03, "acier_usine", bas=.03).T(rot("Z", 0 if s_ > 0 else 180))
        p = p + (tige(-.42, .50, .052, 8, "visserie") + chc(.10).T(tra(0, 0, .28))).T(repere((s_ * .29, 0, 1.60), (0, 1, 0)))
    p = p + tube(1.90, 2.08, .15, .205, 16, "cable_blanc") + ligature((0, 0, 2.11), (0, 0, 1), .185, (0, 1, .1), l=.12)
    return p + revolution([(2.08, .15), (2.10, .225), (2.50, .225), (2.55, .195), (2.58, .178), (3.05, .168), (3.10, .15)], 14, "gaine_noire", seuil=45)


def vannes_prelevement():
    """Vanne carree de regulation, vanne horizontale et son actionneur electrique sur sa console."""
    f = "boitier_beige"; g = "alu_coule"; M = _q1(); Q = _q2(); L = lambda *p: _l(Q, *p); H = Q @ np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, 0], [0, 0, 0, 1.0]])      # H : x vers le moteur, y vers l'avant, z vers le haut
    # vanne carree : bloc brosse, mince filet de joint brique, longue coiffe mate a bout plat, trois vis a tete ronde, connecteur coude [V] (865, 877, 906)
    p = bloc(rect(3.16, 5.16, .10, -.685, 1.19), -.92, 1.67, .04, "beige_brosse", bas=.04).T(M); K_ = M @ tra(-.61, .25, 0); p = p + revolution([(1.66, 1.53), (1.71, 1.53), (1.71, 1.48)], 40, "rouge_brique").T(K_)
    p = p + revolution([(1.67, 1.485), (1.735, 1.485), (1.75, 1.46), (1.75, 1.22), (1.80, 1.18), (4.55, 1.03), (4.72, .985), (4.83, .90), (4.87, .78), (4.88, 0)], 36, f, seuil=28).T(K_) + aux(bombee(.115, "visserie"), [polaire(1.33, a) for a in (-100, 37, 158)], 1.75).T(K_)
    B, o, d = _cable_vanne_carree(); p = p + (tube(-.01, .07, .20, .36, 18, "acier_sombre", .015) + aux(chc(.065), [polaire(.29, a) for a in (45, 135, 225, 315)], .07) + revolution([(.06, .235), (.34, .235), (.50, .20), (.58, .10), (.60, 0)], 16, "acier_sombre", seuil=45)).T(B)
    p = p + (tige(0, .30, .235, 16, "acier_sombre") + tube(.27, .40, .22, .265, 18, "nylon_bleu", ch=.01) + bloc([((.255 if i % 2 else .235) * math.cos(math.pi * i / 16), (.255 if i % 2 else .235) * math.sin(math.pi * i / 16)) for i in range(32)], .40, .58, .015, "acier_usine", bas=.015) + tige(.57, .84, .16, 12, "acier_usine") + boite((-.27, .27), (-.10, .10), (.64, .78), "acier_usine", .03) + aux(chc(.06), [(-.20, 0), (.20, 0)], 0).T(tra(0, .10, .71) @ rot("X", -90))).T(B @ repere(o, d))
    for k, x in ((-1, -1.88), (1, 1.28)):                                                                                       # brides rondes et leurs vis, sur les deux chants, dans l'axe des tubes
        p = p + (revolution([(-.95, .98), (0, .98), (0, 1.12), (.16, 1.12), (.20, 1.06), (.20, .7)], 26, "alu_brut", seuil=40) + aux(chc(.12), [polaire(1.0, a) for a in (45, 135, 225, 315)], .18)).T(repere(C1 + D1 * x, D1 * k))
    # vanne horizontale : corps, brides carrees, axes, freins de vis dores
    p = p + revolution([(-2.70, 1.10), (-2.55, 1.19), (-2.2, 1.225), (.05, 1.225)], 30, g, seuil=40).T(Q) + bloc(rect(2.72, 2.72, .42), -2.92, -2.66, .04, g).T(Q) + aux(chc(.13), [(a, b) for a in (-1.06, 1.06) for b in (-1.06, 1.06)], 0).T(Q @ tra(0, 0, -2.92) @ rot("X", 180))
    p = p + bloc(rect(2.74, 2.74, .34), -.02, .19, .03, g).T(Q) + bloc(rect(2.70, 2.70, .34), .20, .36, .02, "inox").T(Q) + aux(ecrou(.19, tige_=.11), [(a, b) for a in (-1.05, 1.05) for b in (-1.05, 1.05)], .36).T(Q) + aux(chc(.15), [(a, b) for a in (-1.05, 1.05) for b in (-1.05, 1.05)], 0).T(Q @ tra(0, 0, -.02) @ rot("X", 180))
    for a in (-1.05, 1.05):
        for b in (-1.05, 1.05):
            p = p + bloc(rect(.46, .30, .06), 0, .035, .01, "cuivre").T(Q @ tra(a * 1.02, b * 1.02, -.32) @ rot("Z", 35 * a * b))
    Y = Q @ np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, 0], [0, 0, 0, 1.0]])
    p = p + revolution([(.95, .76), (1.25, .70), (2.12, .675), (2.24, .60), (2.24, 0)], 26, g, seuil=30).T(Y) + bloc(enveloppe([(0, 0, .34), (.42, -.10, .20)], 14), 2.24, 2.36, .02, "or_anodise").T(Y) + revolution([(.95, .74), (1.2, .69), (1.92, .67), (2.0, .60)], 26, g).T(Y @ rot("X", 180))
    # console en tole : dessus, caisson ouvert vers l'exterieur, joue
    c = "primaire_vert"; p = p + boite((-.46, 1.92), (.95, 5.74), (2.02, 2.10), c, .02).T(H) + boite((-.46, 1.92), (5.66, 5.74), (1.02, 2.04), c, .02).T(H) + boite((-.46, 1.92), (3.24, 3.32), (.86, 2.04), c, .02).T(H) + boite((1.84, 1.92), (.95, 5.74), (.86, 2.04), c, .02).T(H) + boite((-.46, -.38), (1.32, 3.32), (.74, 2.10), c, .02).T(H)
    p = p + aux(chc(.11), [(-.1, 5.45), (1.6, 5.45), (-.1, 3.0), (1.6, 1.3)], 2.10).T(H) + bombee(.13, "or_anodise").T(repere(L(-.47, 1.55, -2.35), _d(Q, -1, 0, 0)))
    # corps de l'actionneur : boitier long, semelle, joue arriere arrondie, moteur
    c = rect(2.79, 5.70, .42, .515, 4.32, 15); p = p + loft([np.array([(*q, z) for q in rentre(c, d)]) for d, z in ((0, 5.03), (0, 6.25), (.03, 6.40), (.12, 6.53), (.25, 6.62), (.40, 6.65))], f, bouts=(False, True)).T(H) + bloc(rect(3.02, 5.86, .20, .52, 4.27), 4.94, 5.035, .02, f).T(H)      # [V] aretes arrondies a 0,4 in
    p = p + bloc(rect(.55, 1.75, .04, 1.10, 6.0), 6.645, 6.665, .008, "alu_brut").T(H)                                       # [V] etiquette argentee du dessus, muette
    u = adouci([(-.70, 5.0), (-.70, 2.40), (1.44, 2.40), (1.44, 5.0)], [.03, 1.04, 1.04, .03]); p = p + bloc(adouci([(-.70, 5.0), (-.70, 2.92), (1.44, 2.92), (1.44, 5.0)], [.03, .85, .85, .03]), -3.55, -1.44, .03, "gris_boitier", bas=.03).T(Q) + bloc(rentre(u, -.03), -1.47, -1.35, .02, f).T(Q)      # [V] corps gris plus court que la joue : les colonnes se voient sur 1,4 in
    B = Q @ tra(.37, 3.45, 0); p = p + revolution([(-1.36, .80), (-1.27, .80), (-1.25, .77), (-1.25, .47)], 32, f, seuil=30).T(B) + revolution([(-1.27, .47), (-1.12, .46), (-1.06, .40), (-1.05, .18), (-.86, .17), (-.84, 0)], 28, "acier_usine", seuil=30).T(B) + aux(bombee(.10, "or_anodise"), [polaire(.64, a) for a in (100, 220, 340)], -1.25).T(B)
    q = L(.62, 3.50, -.80); r = L(.03, 2.32, -.05); p = p + bloc(enveloppe([(0, 0, .20), (.27, .06, .16)], 14), -.98, -.80, .03, "acier_usine").T(B) + revolution([(-.17, 0), (-.17, .12), (-.09, .185), (.09, .185), (.17, .12), (.17, 0)], 14, "acier_usine", seuil=60).T(repere(q, Z2)) + tige(.05, float(np.linalg.norm(r - q)), .10, 12, "acier_usine").T(repere(q, r - q)) + tige(.12, .42, .145, 6, "acier_usine").T(repere(q, r - q)) + bombee(.12, "jaune_vif").T(repere(L(.37, 3.45, -.84), Z2))
    p = p + revolution([(-7.02, 0), (-7.00, .26), (-6.93, .50), (-6.80, .71), (-6.60, .87), (-6.33, .97), (-6.0, 1.0), (-3.95, 1.0)], 34, "soute_kaki", seuil=50).T(Q @ tra(.36, 3.78, 0))      # [V] bout bombe a (17,17 ; 4,49 ; s 42,2)
    p = p + bloc(enveloppe([(-.22, 1.62, .19), (0, .66, .17)], 14), 2.13, 2.23, .02, "acier_usine").T(H) + (revolution([(0, .20), (.04, .20), (.05, .15)], 14, "cadmium_jaune") + ecrou(.20, tige_=.10, fin="cadmium_jaune", rondelle=False).T(tra(0, 0, .04))).T(H @ tra(-.22, 1.62, 2.23))      # [V] levier horizontal et son boulon dore, au sommet de la vanne
    for a in (20, 140, 260):                                                                                                   # [V] trois pattes dorees a vis au pied du moteur (873, 877, 906)
        p = p + (bloc(enveloppe([(.96, 0, .20), (1.17, 0, .13)], 12), -3.80, -3.66, .02, "or_anodise") + chc(.085).T(tra(1.17, 0, -3.80) @ rot("X", 180))).T(Q @ tra(.36, 3.78, 0) @ rot("Z", a))
    for x, y in ((-.47, 3.42), (-.24, 1.92), (1.22, 1.92), (1.22, 3.42)):                                                       # pieds
        p = p + tige(2.10, 3.55, .17, 12, "alu_brut").T(H @ tra(x, y, 0)) + tige(2.10, 2.20, .27, 12, "alu_brut").T(H @ tra(x, y, 0))
    for x, y in ((-.02, 1.55), (1.05, 1.55), (1.05, 7.05), (0, 7.05)):
        p = p + ecrou(.13, tige_=.08).T(H @ tra(x, y, 5.03))
    p = p + aux(chc(.14), [(0, 0)], 0).T(repere(L(-.88, 5.44, -6.86), _d(Q, -1, 0, 0))) + aux(chc(.14), [(0, 0)], 0).T(repere(L(-.88, 5.37, -2.75), _d(Q, -1, 0, 0)))
    # connecteur de l'actionneur, visse sur la face arriere du boitier par quatre vis
    N = _repere_connecteur(); p = p + _connecteur_actionneur().T(N) + aux(chc(.13), [(a, b) for a in (-.47, .47) for b in (-.44, .44)], -1.47).T(Q @ tra(.28, 5.84, 0))
    # tube champagne entre l'avant et la derivation verticale : raccord union a l'avant, bout arriere cintre vers le haut [V] (906, 873)
    a, b = V(17.85, -4.0, 36.9), L(.42, -3.62, -.78); d = norme(b - a); p = p + balaye(allege(souple([a + d * 1.9, a + d * 4.0, b - d * 4.2 - Q[:3, 1] * .10, b - d * 2.2 - Q[:3, 1] * .16, b - d * .9 - Q[:3, 1] * .06, b, L(.78, -3.30, -.25), L(.95, -2.95, .30)], .3), 5), .155, 12, "inox_bleui") + (revolution([(-.6, 0), (-.6, .16), (.75, .16)], 14, "inox_bleui", seuil=35) + six_pans(.40, .34, fin="nickel", z0=.70, deux_faces=True) + revolution([(1.02, .20), (1.20, .20)], 14, "inox") + six_pans(.50, .62, fin="nickel", z0=1.16, deux_faces=True) + revolution([(1.76, .215), (1.98, .205), (2.02, .155)], 14, "inox", seuil=40)).T(repere(a, d)) + tore(0, .53, .10, 22, 8, "visserie").T(repere(L(0, -3.32, 0), Q[:3, 1]))
    # sonde noire a bague bleue tenue par une pince sur le clapet
    a, b = V(18.05, -4.95, 43.25), V(17.0, -3.95, 45.35); d = norme(b - a); p = p + revolution([(0, 0), (0, .34), (.9, .36), (1.0, .30), (1.55, .28), (1.6, .20), (2.2, .16), (2.25, 0)], 18, "gaine_noire", seuil=40).T(repere(a, d)) + tube(1.05, 1.30, .28, .315, 18, "nylon_bleu").T(repere(a, d)) + revolution([(1.6, .27), (2.1, .25), (2.15, .15), (2.6, .13), (2.65, 0)], 14, "acier_usine").T(repere(a, d))
    for k in (-.14, .14):
        p = p + bloc(enveloppe([(0, 0, .22), (1.75, 0, .30)], 14), -.035, .035, .01, "acier_usine").T(repere(a + np.array([0, k, 0]) + d * .15, (0, 1, 0), _bas(43.6) - a))
    return p


def ferrures_vertes():
    """Ferrures en alliage leger, primaire vert : support de la vanne horizontale, sa jambe, gousset avant et carter creme."""
    f = "primaire_vert"; Q = _q2(); L = lambda *p: _l(Q, *p); G = Q @ np.array([[0, 0, 1, 0], [0, -1, 0, 0], [1, 0, 0, 0], [0, 0, 0, 1.0]])      # G : x vers l'arriere, y vers le bas, z vers le moteur
    c = [(-1.70, 2.22), (-.55, 2.20), (.40, 1.52), (1.50, 1.36), (1.92, .62), (3.02, -.84), (3.05, -1.40), (2.10, -1.88), (1.0, -1.97), (-.4, -2.0), (-1.55, -1.80)]; c = adouci([(x, -y) for x, y in c], .22)
    p = bloc(c, 2.12, 2.30, .04, f, bas=.04, trous=[]).T(G) + bloc(adouci([(1.72, .05), (2.95, -.0), (2.95, 1.42), (1.72, 1.62)], .28), 1.62, 2.14, .10, f).T(G) + bloc(adouci([(-1.45, -2.0), (-.75, -2.0), (-.75, 1.7), (-1.45, 1.55)], .15), 1.75, 2.14, .06, f).T(G)
    p = p + bloc(rect(4.2, .16, .04, .7, 1.86), 1.55, 2.14, .04, f).T(G) + aux(ecrou(.17, tige_=.1), [(1.15, 1.10), (.35, .55)], 0).T(G @ tra(0, 0, 2.12) @ rot("X", 180)) + aux(ecrou(.17, tige_=.1), [(2.35, .85)], 0).T(G @ tra(0, 0, 1.62) @ rot("X", 180))
    for z in (-2.35, .05):                                                                                                      # bras qui tiennent les deux brides
        p = p + bloc(adouci([(z - .16, -1.1), (z + .16, -1.1), (z + .16, 1.2), (z - .16, 1.2)], .10), 1.20, 2.14, .04, f).T(G)
    # jambe verte vers le bas, collier noir et tirant dore qui va au caisson
    J = [L(1.95, -1.75, .75), V(18.02, .0, 51.65), V(17.83, -4.6, 50.75), V(17.78, -8.3, 50.05), V(17.84, -10.9, 49.7), V(17.92, -13.6, 49.4)]; J = allege(souple(J, .8), 4, 5); p = p + balaye(J, .29, 14, f) + bloc(enveloppe([(0, 0, .34), (1.2, 0, .30)], 14), -.09, .09, .03, f).T(repere(J[0], _d(Q, 1, 0, 0), J[0] - J[2]))
    p = p + bloc(rect(1.3, 2.0, .2), 0, .10, .03, f).T(repere(J[-1] - np.array([0, .05, 0]), (0, -1, 0), (1, 0, 0))) + aux(rivet(.10), [(a, b) for a in (-.45, .45) for b in (-.75, .75)], 0).T(repere(J[-1] - np.array([0, .05, 0]), (0, 1, 0), (1, 0, 0)))
    k = int(np.argmin(np.abs(J[:, 1] + 4.95))); q = V(17.82, -4.95, 50.68); t = norme(J[min(k + 1, len(J) - 1)] - J[max(k - 1, 0)]); w = V(16.97, -5.45, 50.58); u = norme((w - q) - ((w - q) @ t) * t); v = norme(np.cross(t, u)); p = p + collier(q, t, .29, tuple(u), "gaine_noire", "cadmium_jaune", l=.62, lp=.75, ep=.13); a = w + np.array([.0, .02, -.16]); b = V(17.30, -5.10, 56.1)
    p = p + (revolution([(-.17, .11), (-.17, .29), (.17, .29), (.17, .11)], 18, "bronze", seuil=30) + six_pans(.34, .16, fin="visserie", z0=.17, deux_faces=True)).T(repere(w, v)) + balaye(droite(a, b), .095, 8, "inox_bleui") + (six_pans(.30, .30, fin="inox_bleui", deux_faces=True) + revolution([(-.34, .10), (-.34, .16), (0, .17)], 12, "inox_bleui")).T(repere(a + norme(b - a) * .62, b - a))      # [V] rondelle (16,97 ; -5,45 ; s 50,6) et tige champagne de 0,19 in vers le caisson
    # gousset vertical derriere le coude en U : [V] (874, 906) il monte derriere la gaine de l'alternateur, chant arriere vertical en (13,2 ; s 35,85), lumiere ovale de 0,95 x 1,27 in en (13,6 ; -0,75 ; s 34,25)
    X = repere(V(13.20, 0, 35.85), (.970, 0, -.2425), (-.2425, 0, -.970)); c = adouci([(-3.05, -2.9), (-2.55, -3.6), (-.55, -3.6), (0, -3.05), (0, 3.80), (-1.15, 3.80), (-1.42, 2.3)] + [(-2.50 + 1.02 * math.cos(math.radians(a)), .80 + 1.02 * math.sin(math.radians(a))) for a in (48, 24, 0, -24, -48, -72, -96, -120)] + [(-3.05, -.22)], .16); p = p + bloc(c, 0, .10, .02, f, trous=[[(-1.65 + .475 * math.cos(t), -.75 + .635 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 21)[:-1]][::-1]]).T(X) + boite((-3.05, -2.95), (-2.8, -.28), (-.62, .05), f, .02).T(X)      # grande echancrure : la ligne d'air de l'avant la traverse
    p = p + aux(rivet(.10), [(-2.80, y) for y in (-2.5, -1.6, -.6)] + [(-.30, -3.0), (-.95, -3.4), (-1.9, -3.4)], .10).T(X)
    Y = repere(V(13.5, 0, 37.0), (0, 1, 0), (.35, 0, -.94)); p = p + tige(-2.15, -1.10, .46, 20, f, .05).T(Y) + revolution([(-3.05, 0), (-3.05, .30), (-2.97, .39), (-2.85, .43), (-2.13, .43)], 20, "mastic_creme", seuil=50).T(Y) + bloc(rect(.55, .55, .05), .44, .47, .01, "jaune_vif").T(Y @ tra(0, 0, -1.55) @ rot("Y", 90))      # [V] corps cylindrique clair a etiquette jaune, muette, juste derriere (874, 906)
    # coin avant bas de la baie, derriere le joint : platine verte sur le cadre avant, carter creme moule a deux vis, bouton noir a deux points blancs
    Y = repere(V(20.59, -3.0, 32.0), (.24, -.01, -.97), (.97, -.05, .24)); c = adouci([(-1.55, -2.0), (-4.45, -2.42), (-5.35, -.4), (-6.35, 1.35), (-6.45, 3.3), (-.95, 3.3), (-.95, 1.72), (-1.25, 1.28), (-1.83, .86), (-1.68, -.33)], [.38, .38, .3, .3, .1, .1, .25, .2, .25, .3])      # x vers la peau, y vers le bas, z vers l'arriere
    p = p + bloc(c, .02, .10, .02, f).T(Y) + bloc(adouci([(-1.95, -1.27), (-4.62, -1.72), (-5.10, -.10), (-5.28, 1.0), (-5.98, 1.65), (-6.05, 3.2), (-1.20, 3.2), (-1.24, 2.2), (-1.36, 1.85), (-1.78, 1.32), (-2.02, .62)], [.30, .30, .2, .25, .25, .1, .1, .1, .2, .2, .3]), .10, .26, .05, "mastic_creme", bas=.02).T(Y)
    p = p + bloc(adouci([(-2.24, 1.08), (-3.58, .92), (-3.58, 4.6), (-2.24, 4.6)], .30), .20, 1.75, .30, "mastic_creme", bas=.02).T(Y) + bloc(adouci([(-2.45, -.95), (-4.2, -1.2), (-4.5, .75), (-2.55, .80)], .25), .24, .40, .10, "mastic_creme", bas=.02).T(Y)
    for x, y in ((-2.52, -.90), (-1.83, 1.76), (-4.74, .25)):
        p = p + (revolution([(.20, .27), (.33, .27), (.35, .24), (.35, .1)], 18, "bronze") + bombee(.17, "cadmium_jaune").T(tra(0, 0, .34))).T(Y @ tra(x, y, 0))
    p = p + bloc(rect(.92, 1.86, .455, -.98, -.03), -.02, .34, .09, "gaine_noire", bas=.02).T(Y) + aux(revolution([(.32, .085), (.36, .075), (.37, 0)], 12, "peinture_blanche"), [(-1.05, -.14), (-1.0, .30)], 0).T(Y)
    return p


# ================================================================== caisson isole
def _froisse(u, v, g=0):
    """Bruit de valeur adouci, entre -1 et 1 : froissement d'une feuille."""
    u, v = np.broadcast_arrays(np.asarray(u, float), np.asarray(v, float)); i, j = np.floor(u), np.floor(v); a, b = u - i, v - j; a, b = a * a * (3 - 2 * a), b * b * (3 - 2 * b)
    h = lambda p, q: np.mod(np.sin(p * 127.1 + q * 311.7 + g * 74.7) * 43758.5453, 1.0) * 2 - 1
    return (h(i, j) * (1 - a) + h(i + 1, j) * a) * (1 - b) + (h(i, j + 1) * (1 - a) + h(i + 1, j + 1) * a) * b


CONTOUR_CAISSON = ((11.6, -9.7), (22.75, -9.7), (22.65, 1.62), (17.0, 2.0), (11.6, 1.75))
S_CAISSON = (55.8, 70.7)


S_RELIEF = (59.15, 59.24, 60.0, 60.55, 61.1, 61.55, 61.95, 62.4, 63.2, 64.2, 65.2, 66.0, 66.7, 67.3)                     # [V] bombe du flanc : pente des rangs du gaufrage sur les vues 877, 854, 874 et 846, integree
B_RELIEF = (0, .020, .185, .30, .39, .44, .465, .455, .39, .30, .20, .115, .05, 0)
def _talus_caisson(s):
    """[V] Hauteurs des deux talus du bombe (vues 877, 854, 906) : bas, debut et fin du plat, haut. La tache claire du haut est ce talus, tourne vers le ciel."""
    return -4.62, np.interp(s, (59.15, 60.5, 61.5, 62.1, 62.8, 64.0, 65.0, 66.3, 67.3), (-4.48, -4.27, -4.08, -4.00, -4.02, -4.13, -4.24, -4.42, -4.48)), np.interp(s, (59.15, 59.5, 60.5, 61.45, 62.2, 63.0, 63.6, 64.2, 65.0, 65.5, 66.5, 67.3), (.38, .22, .08, -.04, -.13, -.03, .05, .18, .42, .51, .57, .58)), .67


def _relief_caisson(y, s):
    """Flanc bombe : plat devant, pli franc a s = 59,15, montee jusqu'a .465 in a s = 61,95, puis retour lent a zero vers s = 67."""
    b0, b1, h0, h1 = _talus_caisson(s); return np.interp(s, S_RELIEF, B_RELIEF) * np.clip((h1 - y) / (h1 - h0), 0, 1) * np.clip((y - b0) / (b1 - b0), 0, 1)


def _enveloppe_caisson():
    """Feuille d'inox gaufree qui habille le caisson, repliee par-dessus les aretes (rayon .2) : pas de baguette ni d'agrafe.
    UV en pouces : u suivant l'axe de l'avion, v le long du contour (v = y sur le flanc) ; les rangs passent sans coupure du flanc au dessus et a la face avant."""
    c = adouci(CONTOUR_CAISSON, [.8, .8, .20, 6.0, .8], 22.5); n = len(c); i0 = next(i for i in range(n) if c[i][0] > 22.5 and c[(i + 1) % n][0] > 22.5 and c[(i + 1) % n][1] - c[i][1] > 4); c = c[i0:] + c[:i0]; a, b = np.array(c[0]), np.array(c[1])
    # contour : flanc de bas en haut (hauteurs qui suivent les plis du bombe), pli du dessus, dessus, face cachee, dessous
    fixes = [a[1], -7.6, -5.9]; haut = [.90, 1.06, 1.18, 1.29]; nf = len(fixes) + 14 + len(haut); R = []
    for i in range(1, n):
        p, q = np.array(c[i]), np.array(c[(i + 1) % n]); L = float(np.linalg.norm(q - p)); vu = q[1] > 1 and q[0] > 13; k = max(1, math.ceil(L / (.95 if vu else 4.0))); T = [t / k for t in range(k)]
        if i == 5 or (vu and L > 2 and p[0] > 21.5): T = [0, .10, .22] + [t for t in T if t > .3]                               # points serres pres du pli
        R += [p + (q - p) * t for t in T]
    R = np.array(R); arc = b[1] + np.r_[0, np.cumsum(np.linalg.norm(np.diff(R, axis=0), axis=1))]; fin = arc[-1] + float(np.linalg.norm(a - R[-1])); m = nf + len(R)
    ST = [(55.8, .20), (55.83, .11), (55.91, .03), (56.02, 0)] + [(s, 0) for s in (56.25, 56.55, 56.9, 57.3, 57.7, 58.1, 58.6, 59.08, 59.15, 59.24, 59.6, 60.1, 60.55, 61.0, 61.5, 61.95, 62.4, 62.8, 63.2, 63.7, 64.2, 64.7, 65.2, 65.6, 66.0, 66.35, 66.7, 67.3, 67.9, 68.5, 69.2, 70.0, 70.7)]
    V_, W_ = [], []
    for s, e in ST:
        b0, b1, h0, h1 = _talus_caisson(s); ys = np.array(fixes + [b0 - .05, b0 + .02, b1 - .03, b1 + .02, b1 + .09] + [b1 + (h0 - b1) * t for t in (.33, .67)] + [h0 - .10, h0 - .025, h0 + .02, h0 + .09, h1 - .07, h1 - .01, h1 + .05] + haut); C = np.vstack([np.c_[a[0] + (b[0] - a[0]) * (ys - a[1]) / (b[1] - a[1]), ys], R]); v = np.r_[ys, arc]
        d = np.roll(C, -1, 0) - np.roll(C, 1, 0); N = np.c_[d[:, 1], -d[:, 0]] / np.linalg.norm(d, axis=1)[:, None]; k = min(1.0, max(0.0, (s - 55.8) / .6)); pres = np.clip(1 - np.abs(v - 1.30) / .55, 0, 1) * (.45 + .55 * k) * (1 - .8 * min(1.0, max(0.0, (s - 66.1) / .4)))      # froissement de la feuille : fort pres du pli du dessus, faible ailleurs
        g = pres * (.030 * _froisse(s / .52, v / .24, 2) + .022 * _froisse(s / .31 + 7, v / .17, 4)) + k * .016 * _froisse(s / 1.9, v / 1.7) * (1 - pres); q = C - N * e + N * g[:, None]; q[:nf, 0] += _relief_caisson(ys, s)
        z = s + .021 * (1.6 - q[:, 1]) * max(0.0, min(1.0, (58.1 - s) / 2.1)); V_ += [ps(x, y, c_) for (x, y), c_ in zip(q, z)]; W_ += [(c_ + .11 * w * _froisse(s / .33, t / .21, 8), t + .085 * w * _froisse(s / .29, t / .19, 9)) for c_, t, w in zip(z, v, pres)]      # l'arete avant penche de .021 [F] ; rangs brouilles dans le pli
    V_ = np.array(V_); W_ = np.array(W_); kv = 2.08 / (12 * .168)                                                            # une repetition de l'image fait 12 rangs ; pas des rangs mesure .168 in [V]
    F, UV = [], []
    for i in range(len(ST) - 1):
        for j in range(m):
            f = (i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j); w = W_[list(f)].copy()
            if j == m - 1: w[1:3, 1] = fin
            F.append(f); UV.append([(float(x), float(y) * kv) for x, y in w])
    p = Piece().ajoute(V_, F, UV, "gaufre"); q = V_[:m]; p = p + Piece().ajoute(q, [tuple(range(m))[::-1]], [[(float(x) - 22.72 + 55.75, float(y) * kv) for x, y, _ in q[::-1]]], "gaufre")
    if np.cross(V_[1] - V_[0], V_[m + 1] - V_[1])[0] < 0:                                                                     # normales vers l'exterieur
        p.f = [t[::-1] for t in p.f]; p.uv = [t[::-1] for t in p.uv]
    # bord releve de la feuille devant les deux gaines rouges : pli incline, puis bande droite coupee net a s = 66.55 [V]
    H, K_ = [], [(22.60, 1.26, 1.24), (22.700, 1.42, 1.41), (22.695, 1.60, 1.61), (22.535, 1.84, 1.90), (22.50, 0, 2.30), (22.465, 0, 2.33), (22.455, 1.40, 2.9)]
    for s, h, d in ((66.33, 1.60, .10), (66.44, 1.72, .03), (66.52, 1.80, .005), (66.575, 1.92, 0), (66.605, 2.07, 0), (66.63, 2.18, 0), (66.72, 2.21, 0), (67.0, 2.20, 0), (67.35, 2.22, 0), (67.75, 2.21, 0), (68.2, 2.23, 0), (68.75, 2.21, 0), (69.4, 2.22, 0), (70.1, 2.21, 0), (70.7, 2.22, 0)):
        e = np.array([0, .25, .15, .15, 1, 1, 0]) * .014 * _froisse(s / .45, np.arange(7) * .8, 7); H += [(ps(x - d + t, min(y, h - .02) if y else h, s), (s + .05 * j * float(_froisse(s / .4, w / .3, 3)), w)) for j, ((x, y, w), t) in enumerate(zip(K_, e))]
    n, m = len(K_), len(H) // len(K_); F = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(m - 1) for j in range(n)] + [tuple(range(n))[::-1]]; P_ = np.array([t[0] for t in H])
    p = p + Piece().ajoute(P_, F, [[(H[t][1][0], H[t][1][1] * kv) for t in f] for f in F], "gaufre")
    # arete avant du flanc : la feuille y est rabattue et ecrasee sur deux dixiemes [V]
    H = []
    for i, y in enumerate(np.arange(1.38, -9.3, -.36)):
        d = .021 * (1.6 - y); g = 22.65 + .0088 * (1.62 - y); e = .5 + .5 * _froisse(i * .83, np.arange(5) * 1.7, 12)
        H += [(ps(g + x + a * t, y + .05 * float(_froisse(i * .7, 3.3, 13)), s + d - b * t), (s + d + .16 * float(t - .5), y + .13 * float(_froisse(i * .9, j * 1.3, 14)))) for j, ((x, s, a, b), t) in enumerate(zip(((-.20, 55.83, 0, .02), (-.10, 55.785, .01, .03), (.015, 55.85, .03, .03), (.030, 55.97, .035, 0), (-.045, 56.13, 0, 0)), e))]
    n, m = 5, len(H) // 5; F = [(i * n + j, (i + 1) * n + j, (i + 1) * n + j + 1, i * n + j + 1) for i in range(m - 1) for j in range(n - 1)]; P_ = np.array([t[0] for t in H])
    return p + Piece().ajoute(P_, F, [[(H[t][1][0], H[t][1][1] * kv) for t in f] for f in F], "gaufre")


def caisson():
    """Caisson habille d'une feuille d'inox gaufree, bas arriere gauche de la baie : l'enveloppe, puis ses ferrures."""
    p = Piece()
    # mise a l'air du flanc [V] : bride de 1.72 legerement bombee, deux bourrelets, tube de 1.10 a levre fine, saillie .85 ; deux gouttes de brasure
    M = repere(V(22.68, -.35, 58.52), (1, 0, 0), (0, 0, -1)); p = p + revolution([(-.10, .855), (.020, .860), (.040, .850), (.062, .78), (.085, .66), (.092, .625), (.112, .634), (.130, .625), (.137, .600), (.146, .600), (.156, .618), (.174, .624), (.190, .612), (.197, .575), (.205, .550), (.800, .550), (.835, .546), (.850, .532), (.840, .516), (.800, .512), (.06, .512)], 32, "inox", seuil=60).T(M) + tige(.02, .10, .52, 24, "interieur_noir", 0).T(M)
    p = p + somme([bombee(.035, "inox", 7).T(repere((M @ np.array([.60 * math.cos(t), .60 * math.sin(t), z, 1]))[:3], (1, 0, 0))) for t, z in ((3.02, .10), (3.22, .16))])
    # fond sombre ou plongent les deux gaines rouges, derriere le bord releve de la feuille
    M = repere(V(21.72, 1.715, 67.62), norme((.069, 1, 0)), (0, 0, -1)); p = p + bloc(adouci([(-.92, -.70), (.62, -.70), (.62, 1.05), (-.30, 1.05), (-.92, .55)], .3), -.06, .012, .008, "interieur_noir").T(M)
    # arrivees d'air sur la face avant
    for x, y, r_, e in ((19.95, -3.95, .80, .34), (18.25, -4.45, .50, .22)):
        d = 55.8 + .021 * (1.6 - y); p = p + revolution([(-.05, r_ + e), (.07, r_ + e), (.09, r_ + .06), (d - 54.88, r_ + .03), (d - 54.88, r_ - .08)], 26, "alu_brut").T(repere(V(x, y, d), (0, 0, 1))) + aux(bombee(.10, "visserie"), [polaire(r_ + e * .62, 90 * i + 45) for i in range(4)], .07).T(repere(V(x, y, d), (0, 0, 1))) + feuillard(V(x, y, 54.98), (0, 0, 1), r_ + .055, .30, "inox", (.3, -1, 0))
    p = p + tige(-.1, .99, .19, 10, "or_anodise").T(repere(V(17.45, -5.10, 55.94), (0, 0, 1))) + six_pans(.46, .16, fin="visserie").T(repere(V(17.45, -5.10, 55.92), (0, 0, 1)))
    # patte et fil de retenue : agrafe de tole repliee sur l'arete avant du dessus [V]
    M = repere(V(21.5, 1.79, 55.92), (.067, 1, 0), (0, 0, 1)); p = p + bloc(rect(1.0, .55, .10), -.06, .05, .015, "inox").T(M) + bombee(.13, "visserie").T(M @ tra(-.28, 0, .05)) + tore(0, .10, .035, 14, 6, "inox").T(M @ tra(.46, 0, .10) @ rot("X", 90))
    p = p + balaye(souple([V(21.5, 1.89, 55.42), V(21.45, 1.90, 55.0), V(21.33, 1.74, 54.13), V(21.25, 1.09, 53.06), V(21.25, .10, 52.09), V(21.25, -.70, 51.82), V(21.25, -2.10, 51.98), V(21.25, -3.95, 52.46), V(21.25, -5.71, 53.15), V(21.2, -6.61, 53.88), V(21.2, -6.64, 54.53), V(21.2, -5.95, 54.91), V(21.25, -4.83, 55.25), V(21.5, -4.2, 55.86)], .6), .045, 6, "inox")
    # cornieres vertes qui portent le caisson sur la cloison
    g = "primaire_vert"
    for x in (13.5, 20.6):
        p = p + boite((x - .5, x + .5), (-9.86, -9.72), (A_S - 70.9, A_S - 68.9), g, .03) + boite((x - .5, x + .5), (-11.0, -9.80), (A_S - 70.94, A_S - 70.82), g, .03) + aux(ecrou(.22), [(0, -.30), (0, .22)], 0).T(repere(V(x, -10.45, 70.82), (0, 0, 1), (1, 0, 0)))
    for y in (-7.4, -1.6):
        p = p + boite((22.72, 22.84), (y - .5, y + .5), (A_S - 70.9, A_S - 69.7), g, .03) + boite((22.76, 23.8), (y - .5, y + .5), (A_S - 70.94, A_S - 70.82), g, .03) + aux(ecrou(.22), [(0, 0)], 0).T(repere(V(23.4, y, 70.82), (0, 0, 1)))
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
def _embase(q, d, r_, f="inox"):
    """Collerette vissee qui recoit une gaine, axe d."""
    M = repere(q, d); return revolution([(-.03, r_ + .52), (.10, r_ + .52), (.12, r_ + .08), (.62, r_ + .04), (.62, r_ - .10)], 28, f).T(M) + aux(chc(.15), [polaire(r_ + .33, 60 * i + 30) for i in range(6)], .10).T(M)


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


def durites_avant():
    """Gaines et faisceaux du compartiment devant et le long du moteur (grande gaine rouge, gaines annelees, tresses vertes, nappe du bas), d'apres la video."""
    r_ = Piece(); n_ = Piece(); h = Piece(); f = "manchon_rouge"

    def dur(pts, r, fin=f, pas=.7, n=16):
        P = allege(souple(pts, pas), 6.0); return balaye(P, r, n, fin, lg=10.5), P

    def lien(P, q, r, tete):
        nonlocal n_
        a, t = au_long(P, max(.05, _pres(P, q))); n_ = n_ + ligature(a, t, r, tete)
    # grande gaine rouge : condenseur (droite), dessous du moteur, flanc gauche par l'exterieur du bras inferieur, sous le bras superieur, face avant du compresseur ; [V] a partir de s 44 : axe ajuste sur 865, 877 et 906 (3 pixels)
    R = .62; q, P = dur([V(-13.05, -9.3, 54.4), V(-11.95, -9.4, 53.9), V(-11.5, -9.9, 51.0), V(-11.5, -10.9, 46.0), V(-11.6, -11.7, 41.6), V(-11.2, -12.1, 37.6), V(-9.5, -12.0, 34.9), V(-6.4, -11.66, 33.66), V(0, -11.60, 33.62), V(6.4, -11.66, 33.66), V(9.7, -11.3, 33.9), V(12.0, -9.6, 34.3), V(13.35, -7.6, 34.9), V(13.75, -5.4, 36.0),
                V(14.15, -3.0, 38.7), V(14.75, -.9, 41.9), V(14.95, 2.2, 44.2), V(14.95, 5.0, 46.0), V(14.70, 6.55, 47.8), V(13.75, 7.5, 49.2), V(11.9, 8.25, 49.9), V(9.8, 9.08, 50.6), V(8.3, 9.85, 52.0), V(7.95, 10.6, 53.9)], R); r_ = r_ + q; L = longueur(P)[-1]
    r_ = r_ + manchon(P, L - 1.95, L - .12, R + .03, "jaune_vif", 18, .01); d = _pres(P, V(9.82, 9.10, 50.55)); r_ = r_ + manchon(P, d, d + .72, R + .035, "inox_poli", 18, .01)                                     # [V] bague inox (9,82 ; 9,15 ; s 50,4), une seule bande jaune a partir de (8,18 ; 9,59 ; s 52,1)
    d = _pres(P, V(14.72, -.95, 41.75)); r_ = r_ + manchon(P, d - .78, d + .78, R + .14, "gaine_noire", 18, .07) + manchon(P, d - .14, d + .14, R + .17, "inox", 18, .01)
    d = _pres(P, V(14.0, 7.35, 48.95)); a, t = au_long(P, d); r_ = r_ + manchon(P, d - .40, d + .40, R + .12, "gaine_noire", 18, .05) + manchon(P, d - .11, d + .11, R + .15, "inox", 18, .01)      # [V] petit collier noir juste derriere la double collerette, patte vissee sous le bras superieur
    H = _struts(1)["haut"]; b, u = _au(H, 50.95); w = a - b; w = norme(w - (w @ u) * u); b = b + w * (R_BRAS + .02); c = b - a; k = float(np.linalg.norm(c)); M = repere(a, np.cross(c, t), c)
    r_ = r_ + bloc(enveloppe([(R + .20, 0, .24), (k, 0, .20)], 14), -.05, .05, .015, "inox").T(M) + (revolution([(-.10, .24), (.06, .24), (.08, .18)], 14, "inox") + ecrou(.20, tige_=.10)).T(repere(b + w * .04, w)); r_ = r_ + _embase(V(-13.15, -9.3, 54.4), (1, 0, 0), R)
    for d in (12.0, 24.0):
        a, t = au_long(P, d); n_ = n_ + ligature(a, t, R + .02, (0, 1, 0))
    for x in (-6.2, 6.2):                                                                                                  # colliers coussines : la gaine est tenue a l'arceau du bati
        a, t = au_long(P, _pres(P, V(x, -11.66, 33.66)) + .01); n_ = n_ + collier(a, t, R, (0, .68, -1), "gaine_noire", l=.7, lp=.66, ep=.12)
    # gaine annelee noire : air de refroidissement de l'alternateur, pris au flanc du capot avant ; [V] anthracite mat, presque lisse, spire noire fine au pas de 0,35 in
    g = _helice([V(15.65, -4.0, 27.05), V(15.9, -2.35, 27.55), V(16.5, .4, 28.85), V(16.5, 2.55, 31.0), V(15.45, 2.80, 33.2), V(14.52, 2.12, 35.2), V(13.75, 1.12, 37.6), V(13.35, 3.0, 41.2), V(12.75, 4.25, 46.2), V(13.9, 4.45, 50.4), V(13.55, 4.70, 52.7), V(13.35, 5.0, 54.0)], .855, .355, .045, 16, "gaine_anthracite", "gaine_noire")
    g = g + _embase(V(15.63, -4.25, 26.95), (0, 1, .35), .88, "alu_brut") + feuillard(V(13.35, 5.0, 53.98), (0, 0, 1), .92, .34, "inox", (.8, .5, 0))
    # grosse gaine annelee grise : ventilation du caisson ; elle remonte derriere la jambe verte
    g = g + annelee([V(16.55, -13.05, 27.35), V(15.4, -13.4, 29.3), V(14.4, -13.7, 34.0), V(14.2, -13.7, 40.0), V(14.6, -13.4, 46.0), V(15.7, -13.2, 49.8), V(17.4, -12.6, 51.8), V(19.1, -11.4, 52.5), V(19.85, -9.5, 52.9), V(19.95, -7.6, 53.0), V(19.95, -5.8, 53.35), V(19.95, -4.45, 54.1), V(19.95, -3.95, 55.0)], .785, .34, .085, 18, "tuyau_annele", .5) + _embase(V(16.82, -13.0, 27.2), (-.95, -.1, -.3), .785, "alu_brut")
    # gaine basse : gris mat fonce, fil blanc en helice au pas de 0,29 in ; elle passe cote moteur de la jambe verte [V] (877, 906, 874 ; x 16,5, y -7,0 a s 44,2 et -5,6 a s 50,2)
    g = g + _helice([V(16.55, -7.75, 37.6), V(16.5, -7.6, 39.8), V(16.45, -7.3, 42.2), V(16.45, -7.0, 44.2), V(16.45, -6.6, 45.6), V(16.2, -5.95, 48.2), V(15.95, -5.55, 50.2), V(15.98, -5.20, 52.4), V(16.2, -5.0, 54.0), V(16.2, -4.95, 55.0)], .585, .29, .03, 14, "gaine_anthracite", "cable_blanc", .24)
    g = g + revolution([(-.02, .84), (.10, .84), (.13, .64), (.6, .61), (.6, .50)], 20, "alu_brut").T(repere(V(16.55, -7.80, 37.1), (0, -.06, -.99)))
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

    def gaine(pts, r, fin=f, pas=.6, n=12):
        """Gaine silicone gonflee par endroits, comme sur les photos."""
        P = allege(souple(pts, pas), 6.5); k = np.arange(len(P)); return balaye(P, r * (1 + .025 * np.sin(2.3 * k) + .018 * np.sin(5.1 * k + 1)), n, fin, lg=10.5), P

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
    r = .40; q, A = gaine([V(15.55, 12.30, 70.9), V(15.60, 12.32, 68.85), V(15.77, 12.18, 66.90), V(15.93, 11.98, 66.20), V(16.15, 11.45, 65.72), V(16.60, 10.70, 65.58), V(17.70, 9.80, 65.66), V(18.57, 8.30, 65.97), V(20.6, 5.9, 66.45), V(21.72, 4.0, 66.95), V(22.0, 2.6, 67.10), V(22.0, 1.4, 67.12)], r, n=13); r_ = r_ + q
    q, B = gaine([V(17.15, 10.38, 70.9), V(17.10, 10.42, 69.0), V(16.85, 10.42, 67.75), V(16.42, 10.28, 67.15), V(16.12, 9.76, 66.98), V(16.48, 8.98, 67.05), V(17.60, 8.40, 67.03), V(18.78, 7.62, 67.15), V(20.3, 5.72, 67.48), V(21.15, 3.80, 67.85), V(21.30, 2.4, 67.95), V(21.30, 1.4, 67.95)], r, n=13); r_ = r_ + q
    n_ = n_ + manchon(A, .10, 4.17, .55, "gaine_noire", 24, .04)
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
            a, t = P[0], norme(P[0] - P[1]); n_ = n_ + tube(-.42, -.06, w_ - .02, w_ + .022, 18, "inox", .01).T(repere(a, t)); b = np.array([a[0], a[1], A_S - z - .05]); n_ = n_ + balaye(np.array([a - t * .1, a + t * .25, b]), [w_ * .78, w_ * .78, w_ * .72], 14, "mastic_creme" if X is H3 else "acier_usine")
    P1, P2, P3, P5 = T_
    q, u = tresses_arriere((H1, H2, H3, H5), A, r); h = h + q; n_ = n_ + u                                                       # cables du demarreur, petites tresses, cables du boitier dore
    lien(A, V(16.32, 11.05, 65.66), r + .02, (.5, .2, 1)); lien(P1, V(4.0, 13.78, 64.72), .40, (.2, .5, -1)); lien(P1, V(7.1, 14.66, 68.35), .40, (.5, 1, 0))
    lien(P2, V(9.62, 13.66, 66.63), .375, (.6, .6, .5)); lien(P2, V(11.79, 12.78, 65.47), .375, (.7, -.3, .6)); lien(P2, V(13.40, 11.7, 65.0), .375, (.8, .2, -.4))
    # durites roses du circuit de climatisation, sur le dessus, sous la poutre : grosse gaine mate, bout coupe orange au raccord
    for pts, dd in (([V(5.05, 13.32, 58.0), V(4.55, 13.42, 57.75), V(3.70, 13.35, 57.48), V(1.5, 13.0, 57.2), V(-.6, 12.55, 57.3), V(-2.2, 12.2, 57.95), V(-3.0, 12.0, 59.5), V(-2.95, 12.0, 61.5), V(-2.35, 12.0, 63.6), V(-2.1, 12.0, 66.5), V(-2.1, 12.0, 70.9)], (.55, 1.75, 5.2, 11.0)),
                    ([V(4.90, 12.74, 55.38), V(4.50, 12.88, 54.92), V(3.75, 13.08, 54.20), V(3.0, 13.30, 53.45), V(2.0, 13.34, 53.05), V(.5, 13.14, 53.30), V(-1.2, 12.70, 54.70), V(-3.6, 12.12, 57.6), V(-4.45, 12.0, 59.6), V(-4.35, 12.0, 62.2), V(-3.6, 12.0, 65.0), V(-3.4, 12.0, 70.9)], (.55, 1.85, 5.8, 12.0))):
        P = allege(souple(pts, .6), 6.0); L_ = longueur(P); q = balaye(P, np.interp(L_, [0, L_[-1] - 5.5, L_[-1] - 3.5], [.60, .60, .44]) * (1 + .02 * np.sin(2.1 * np.arange(len(P)))), 14, "manchon_rose", lg=10.5); r_ = r_ + q + revolution([(.02, .60), (-.02, .585), (-.03, .54), (.0, .47), (.10, .44), (.10, 0)], 18, "silicone_orange", seuil=50).T(repere(P[0], P[1] - P[0]))
        for i, d in enumerate(dd):
            a, t = au_long(P, d); r_ = r_ + revolution([(-.19, .59), (-.19, .63), (.19, .63), (.19, .59)], 16, "inox" if i == 0 else "cable_blanc").T(repere(a, t)) + (somme([revolution([(e - .014, .634), (e + .014, .634)], 16, "interieur_noir").T(repere(a, t)) for e in (-.10, 0, .10)]) if i else Piece()); n_ = n_ + (ligature(*au_long(P, d + .42), .618, (.5, 1, 0)) if i in (1, 2) else Piece())
    n_ = n_ + balaye(souple([V(6.35, 12.35, 57.1), V(5.75, 12.78, 56.40), V(4.99, 12.72, 55.47)], .3), .27, 12, "alu_coule") + balaye(souple([V(6.2, 12.5, 58.3), V(5.75, 13.1, 58.22), V(4.95, 13.34, 57.95)], .3), .27, 12, "alu_coule")          # coudes d'aluminium entre le compresseur et les deux gaines [E]
    # carburant : cloison vers rechauffeur, et huile vers le radiateur
    q, _ = dur([V(-6.2, -8.6, 70.9), V(-6.0, -8.6, 66.5), V(-4.4, -7.9, 63.8), V(-4.0, -7.75, 62.4)], .46); r_ = r_ + q
    (u1, _), (u2, _) = raccords_radiateur()                                                                                  # les deux tuyaux d'huile passent au-dessus des pattes de la jambe de train
    q, P1 = dur([np.array(pe(4.58, -8.8, 64.25)), V(4.45, -10.5, 63.9), V(5.3, -12.2, 62.6), V(7.4, -13.3, 60.6), V(9.7, -14.0, 58.0), V(11.2, -15.3, 55.6), V(12.35, -16.95, 53.7), u1], .52); r_ = r_ + q
    q, P2_ = dur([V(-.6, -8.6, 59.6), V(.6, -10.0, 60.8), V(2.1, -11.4, 60.4), V(3.8, -12.4, 59.6), V(6.6, -13.4, 57.7), V(9.2, -14.1, 55.6), V(11.1, -15.3, 53.5), V(12.35, -16.95, 52.0), u2], .52); r_ = r_ + q
    for X_ in (6.4, 9.6):                                                                                                   # colliers doubles entre les deux tuyaux
        (a, t1), (b, t2) = (au_long(X, float(np.interp(X_, np.maximum.accumulate(X[:, 0]), longueur(X)))) for X in (P1, P2_)); e_ = float(np.linalg.norm(b - a)) / 2 - .58
        n_ = n_ + collier(a, t1, .52, b - a, "gaine_noire", l=.5, lp=max(.30, e_), ep=.10, vis=False) + collier(b, t2, .52, a - b, "gaine_noire", l=.5, lp=max(.30, e_), ep=.10, vis=False) + ecrou(.19, tige_=.12).T(repere((a + b) / 2, np.cross(t1, b - a)))
    return r_, Piece(), h, n_


def durites():
    """Gaines anti-feu, gaines annelees, faisceaux tresses et leurs colliers."""
    return tuple(a + b for a, b in zip(durites_avant(), durites_arriere()))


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
    p = p + loft(G, "composite_noir", bouts=(True, True)) + loft([anneau(bouche(s0 + s, k)) for s, k in ((.30, .02), (.32, .09), (.42, .12), (.52, .09), (.62, .12), (.70, .09), (.72, .02))], "caoutchouc_noir")
    p = p + aux(rivet(.08), [(x, -h / 2 + .20) for x in np.linspace(-3.6, 3.7, 9)], 0).T(M @ tra(0, 0, e / 2 + .24) @ rot("Y", .4))
    # bras de reprise vers la cloison, embouts boulonnes
    for y, z, xf, yf in ((1.75, -1.15, 14.9, -17.0), (-1.75, -1.15, 14.55, -21.2)):
        a, b = W(l / 2 + .10, y, z), V(xf, yf, 70.92); d = norme(b - a); f_ = "primaire_vert"
        p = p + balaye(droite(a - d * .1, b), .26, 12, f_) + revolution([(-.05, .27), (-.05, .40), (.70, .40), (.78, .27)], 14, f_).T(repere(a, d)) + bloc(rect(1.5, 1.5, .25), 0, .10, .03, f_).T(repere(b + np.array([0, 0, .02]), (0, 0, 1))) + revolution([(.08, .44), (.62, .38), (.70, .27)], 16, f_).T(repere(b, -d))
        p = p + aux(ecrou(.17), [(sx * .53, sy * .53) for sx in (-1, 1) for sy in (-1, 1)], .10).T(repere(b + np.array([0, 0, .02]), (0, 0, 1)))
    return p


def grille_condenseur():
    """Pavillon et grille devant le condenseur : l'air vient du compartiment (aucune entree NACA a droite sur les photos)."""
    c = adouci([(-20.6, -17.6), (-13.2, -17.6), (-13.2, -7.4), (-21.6, -7.4)], .3); f = "composite_noir"; p = Piece()
    p = p + loft([[(x, y, A_S - s) for x, y in rentre(c, -k)] for s, k in ((53.04, .10), (52.70, .12), (52.42, .24), (52.24, .46), (52.18, .50), (52.16, .44), (52.34, .20), (52.62, .03), (52.98, -.04))], f)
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
    M = Q @ tra(-17.2, -10.5, 56.2); p = p + revolution([(-.2, 3.9), (.4, 3.75), (2.8, 3.75), (2.9, 3.65), (2.9, 3.35), (.6, 3.35)], 44, "noir_satin").T(M) + revolution([(.4, 0), (.4, 1.3), (3.2, 1.25), (3.4, 1.1), (3.4, 0)], 28, "alu_brut").T(M)
    for i in range(7):
        p = p + bloc(rect(2.2, .16, .05, 2.3, 0), 1.2, 2.3, .02, "gaine_noire").T(M @ rot("Z", 360 / 7 * i))
    for i in range(3):
        p = p + boite((1.1, 3.5), (-.12, .12), (2.7, 2.9), "noir_satin").T(M @ rot("Z", 120 * i + 20))
    p = p + grille_condenseur()
    for x, y in ((-14.0, -16.6), (-19.6, -16.6)):
        p = p + boite((x - .3, x + .3), (y - .1, y + .1), (57.0, 70.95), "primaire_vert", .05).T(np.array([[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, -1, A_S], [0, 0, 0, 1.0]]))
    p = p + tuyau([ps(-20.0, -7.2, 54.4), ps(-20.0, -4.6, 54.4), ps(-18.0, -1.0, 60.0), ps(-14.5, 4.4, 66.0), ps(-13.5, 6.0, 70.9)], .32, 1.6, 12, "alu_brut", lg=10.0) + tuyau([ps(-14.4, -7.2, 54.4), ps(-14.4, -3.6, 54.6), ps(-14.0, 1.4, 60.0), ps(-10.5, 6.4, 66.0), ps(-9.6, 7.2, 70.9)], .42, 1.6, 12, "alu_brut", lg=10.0)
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
        l = 8.75 - abs(xs); p = p + tige(0, l - .30, .11, 10, "anodise_noir").T(repere(ps(c * 8.75, ys, 15.2), (-c, 0, 0))) + revolution([(0, .15), (0, .20), (.34, .20), (.42, .14), (.42, .07), (.2, .06)], 14, "cable_blanc").T(repere(ps(xs + c * .30, ys, 15.2), (-c, 0, 0)))      # embout blanc creme
        for s, y in ((11.6, -16.62), (12.6, -16.72), (14.2, -16.95), (16.4, -17.1)):
            p = p + rivet(.13, "visserie").T(repere(ps(c * float(np.interp(s, [10.3, 13, 16, 23], [9.10, 8.90, 8.60, 8.0])), y, s), (-c, 0, 0)))
    a, b = np.array(ps(-8.2, -14.98, 14.4)), np.array(ps(7.4, -15.68, 14.4)); return p + tige(0, float(np.linalg.norm(b - a)), .045, 6, "visserie").T(repere(a, b - a))


def degivrage_levre():
    """Rechauffage permanent de la levre : une prise dans la tubulure d'echappement gauche, un retour dans la droite."""
    p = Piece(); f = "inox"
    for c in (1, -1):
        P = [ps(c * 8.05, -12.98, 4.32), ps(c * 8.05, -12.98, 8.0), ps(c * 8.05, -12.90, 11.4), ps(c * 9.3, -10.6, 13.4), ps(c * 10.7, -7.0, 14.2), ps(c * 12.0, -4.05, 14.75)]
        p = p + tuyau(P, .44, 1.7, 14, f, lg=10.0) + _embase(P[0], (0, 0, -1), .44) + _embase(P[-1], norme(np.array(P[-2]) - np.array(P[-1])), .44)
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
    p = p + loft([_rect_sup(0, y, a + .12 + k, b + .12 + k, s + ds, 60) for k, ds in ((0, -.35), (.35, -.30), (.35, .30), (0, .35))], f)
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


def _bague(P, d0, l, r, ep, fin, n=40):
    """Bande d'epaisseur ep serree sur la gaine P (rayon r), de largeur l, centree a l'abscisse d0 : elle suit la courbe de la gaine, memes anneaux inclines."""
    P = np.asarray(P, float); L = longueur(P); d = np.diff(P, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; T = np.vstack([d[:1], d[1:] + d[:-1], d[-1:]]); T /= np.linalg.norm(T, axis=1)[:, None]; a, b = d0 - l / 2, d0 + l / 2; M = [(float(k), r + ep) for k in L if a + .05 < k < b - .05]; c = .02
    D = [(a, r * .985)] + ([(a, r + ep - c), (a + c, r + ep)] + M + [(b - c, r + ep), (b, r + ep - c)] if ep > .1 else [(a, r + ep)] + M + [(b, r + ep)]) + [(b, r * .985)]; S = []
    for k, R in D:
        q = np.array([np.interp(k, L, P[:, m]) for m in range(3)]); t = norme(np.array([np.interp(k, L, T[:, m]) for m in range(3)])); x = norme(np.array([0, 1.0, 0]) - t[1] * t); y = np.cross(t, x); S.append([q + R * (math.cos(w) * x + math.sin(w) * y) for w in np.linspace(0, 2 * math.pi, n, endpoint=False)])
    return loft(S, fin, lg=30)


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
        p = p + revolution([(-.08, r_ + .52), (.08, r_ + .52), (.10, r_ + .50), (.12, r_ + .08), (.62, r_ + .04), (.62, r_ - .04)], 44, f, seuil=30).T(M) + aux(chc(.15), [polaire(r_ + .33, 60 * i + 30) for i in range(6)], .10).T(M)      # collerette vissee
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


