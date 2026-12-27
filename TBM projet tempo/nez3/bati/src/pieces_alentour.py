# -*- coding: utf-8 -*-
"""Entourage du moteur du TBM 960, d'apres la video de visite avant vol (cote gauche) et le PIM.
Les positions viennent de la video : elles sont approchees a 1 ou 2 pouces. Les pieces du cote droit, que la video ne montre pas, sont estimees."""
import math
import numpy as np
from geo import *
from formes import *
import cotes_moteur as K
import cotes_train as KT                             # volumes du train avant : pattes de la jambe, ouverture de la cloison

BLANC = "peinture_blanche"
S_ARCEAU = 35.25                                   # [V] plan de l'arceau du bati : 34,6 a 35,3 sur 865, 872, 877 et 906 ; il laisse passer le tube inox du haut
R_ARCEAU = 12.2


def V(x, y, s):
    return np.array(ps(x, y, s))


def droite(a, b, pas=9.0):
    a, b = np.array(a, float), np.array(b, float); n = max(1, math.ceil(np.linalg.norm(b - a) / pas))
    return np.array([a + (b - a) * i / n for i in range(n + 1)])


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
AXE_ALT = (13.35, 5.0)                             # alternateur de secours
AXE_CLIM = (7.2, 10.15)                            # compresseur de climatisation
S_COURROIES = (61.85, 59.95)                       # plans des courroies : compresseur ; alternateur, juste derriere le boitier d'accessoires
AXE_DEM = (4.4, 2.1)                               # demarreur-generateur et ses deux poulies
R_TUBE = .68; R_BRAS = .64; R_TRESSE = .25         # tubes du bati : arceau, bras ; [V] grosse tresse verte couchee dessus : 0,45 a 0,55 in de diametre (865, 872)
E_FIXATION = sum(K.E_ANNEAU) / 2                   # milieu de l'anneau de fixation du moteur : les silentblocs suivent le moteur
R_PLENUM = 12.1
C1 = V(15.67, 5.41, 35.31); D1 = norme((.58, -.81, .07)); N1 = norme((.67, .02, -.74)); X1 = norme((.42, -.83, .36))      # vanne carree : centre et sens de l'air ; [V] normale a la face visible et petit cote de la plaque, ajustes sur 865, 877 et 906 (3 pixels)
C2 = V(18.94, 2.46, 49.98); Z2 = norme((.23, .24, -.94)); X2 = norme((-.97, -.03, -.24))                                  # vanne horizontale : croisement avec l'axe vertical, sens de l'air, cote moteur
CLOISON_TUBES = ((15.0, 6.45, 1.05), (15.6, 13.4, .60), (17.6, 12.2, .82), (15.25, 14.45, .40), (13.2, 14.4, .44), (14.3, 13.9, .44), (18.3, 10.7, .42), (17.2, 9.3, .40), (-17.6, 9.2, .40), (-3.4, 12.0, .52), (-2.1, 12.0, .52),
                 (-6.2, -8.6, .65), (10.7, -7.6, .40), (-13.5, 6.0, .5), (-9.6, 7.2, .6), (19.3, -11.9, .72), (18.0, -12.4, .62), (15.0, -12.4, .72))                      # traversees de la cloison (x, y, rayon)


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


# ================================================================== bati moteur
def _struts(c):
    """Axes releves sur la video ; le bras superieur, le bras inferieur et le noeud se rejoignent juste devant la cloison."""
    b = polaire(R_ARCEAU, -36)                                                                                              # [V] bras superieur : anneaux poses sur 865, 872, 877 et 906, a 0,1-0,2 in ; bras inferieur inchange, prolonge jusqu'au nouveau plan de l'arceau
    return dict(haut=(V(c * 11.42, 6.86, S_ARCEAU), V(c * 20.95, 10.40, 68.4)), bas=(V(c * 11.41, -4.19, S_ARCEAU), V(c * 20.98, 10.96, 70.9)), sol=(V(c * b[0], b[1], S_ARCEAU), V(c * 9.5, -12.6, 70.2)), noeud=(V(c * 20.65, 10.60, 65.6), V(c * 21.15, 10.45, 70.9)))


def _au(T, s):
    """Point et tangente d'un bras a la station s."""
    a, b = np.array(T[0]), np.array(T[1]); t = ((A_S - s) - a[2]) / (b[2] - a[2]); return a + (b - a) * t, norme(b - a)


def _contour_arceau():
    """Axe de l'arceau (x, y), ferme, de bas en bas par la gauche : dessus plat, coin en pente jusqu'au te, flancs a peine galbes, bas rond. Releve sur trois images de la video."""
    b = np.array(polaire(R_ARCEAU, -36)); P = [np.array([11.42, 6.86]), np.array([11.62, 2.2]), np.array([13.05, -3.1]), b]
    H = [tuple(q[:2]) for q in souple([(11.42, 6.86, 0), (10.43, 8.80, 0), (9.72, 9.92, 0), (8.86, 10.95, 0), (8.0, 11.52, 0), (7.1, 11.95, 0), (6.1, 12.20, 0), (4.7, 12.30, 0)], 1.1)]                    # [V] te et coin : 865 et 872, a 0,15 in l'une de l'autre
    F_ = [tuple((1 - t) ** 3 * P[3] + 3 * t * (1 - t) ** 2 * P[2] + 3 * t * t * (1 - t) * P[1] + t ** 3 * P[0]) for t in np.linspace(0, 1, 12)[:-1]]
    G = [polaire(R_ARCEAU, a) for a in np.linspace(-90, -36, 13)[:-1]] + F_ + H + [(2.75, 12.28), (0.0, 12.28)]; return np.array(G + [(-x, y) for x, y in G[-2::-1]])


def _arc(th):
    """Point de l'arceau vu du centre sous l'angle th, tangente et distance au centre."""
    C = _contour_arceau(); a = np.unwrap(np.arctan2(C[:, 1], C[:, 0])); a = a - 2 * math.pi * round((a[0] + math.pi / 2) / (2 * math.pi)); t = math.radians((th + 90) % 360 - 90); r = float(np.interp(t, a, np.hypot(C[:, 0], C[:, 1]))); f = lambda u: np.array([math.cos(u), math.sin(u)]) * float(np.interp(u, a, np.hypot(C[:, 0], C[:, 1])))
    d = norme(np.array([*(f(t + .02) - f(t - .02)), 0.0])); return np.array([r * math.cos(t), r * math.sin(t), A_S - S_ARCEAU]), d, r


def _sur_bras(T, s, phi, d):
    """Point a la distance d de l'axe du bras gauche T, station s ; phi : angle compte du dessus, positif vers le moteur."""
    q, t = _au(T, s); m = norme(np.cross((0, 1, 0), t)); m = m if m[0] < 0 else -m; u = np.cross(t, m); u = u if u[1] > 0 else -u; a = math.radians(phi); return q + (u * math.cos(a) + m * math.sin(a)) * d


def _tresse_bras():
    """Axe de la grosse tresse verte : devant l'arceau, par-dessus le te, puis le bras superieur gauche jusqu'a la cloison."""
    H = _struts(1)["haut"]; d = R_BRAS + R_TRESSE + .015; b = lambda s, phi: _sur_bras(H, s, phi, d)

    def a(th, dev, deh):                                                                                                      # contre l'arceau : dev vers le nez, deh vers l'exterieur
        q, t, _ = _arc(th); e = norme(np.cross(t, (0, 0, 1))); e = e if e @ q > 0 else -e; return q + e * deh + np.array([0, 0, dev])
    e = R_TUBE + R_TRESSE + .015                                                                                              # [E] de la droite jusqu'au coin gauche, cachee derriere l'arceau sur toutes les images ; [V] ensuite (865, 872, 873, 880, 906)
    return [a(th, e + (.10 if th > 150 else 0), -.35 if th > 110 else 0) for th in (172, 160, 146, 130, 114, 99, 84, 69, 57)] + [a(47, .72, .76), a(37.5, -.03, e), V(11.88, 8.42, 36.42), V(11.92, 8.22, 37.7), b(40.7, 42), b(43.0, 42), b(45.05, 55), b(46.6, 85), b(48.2, 98), b(50.9, 98), b(52.6, 84), b(53.9, 52), b(55.2, 36), b(57.5, 33), b(61.15, 32), b(63.0, 31),
            V(18.95, 10.98, 64.2), V(17.95, 11.18, 64.95), V(16.75, 11.55, 65.25), V(15.6, 12.2, 65.5), V(15.0, 12.95, 66.1), V(14.92, 13.45, 66.9), V(15.0, 13.95, 68.2), V(15.25, 14.45, 70.9)]


def _coupe_axe(P, q, t):
    """Point ou la polyligne P traverse le plan (q, t), au plus pres de q."""
    P = np.asarray(P, float); h = (P - q) @ t; i = [k for k in range(len(P) - 1) if h[k] * h[k + 1] <= 0 and h[k] != h[k + 1]]
    return min((P[k] + (P[k + 1] - P[k]) * h[k] / (h[k] - h[k + 1]) for k in i), key=lambda x: float(np.linalg.norm(x - q)))


def _lien_commun(P, q, t, r1, r2=None, fin="nylon_bleu", l=.17, ep=.045, tete=35, **k_):
    """Collier de serrage qui prend a la fois un tube (point q, axe t, rayon r1) et la tresse d'axe P posee contre lui."""
    r2 = r2 or R_TRESSE; g = _coupe_axe(P, q, t); w = g - q; w = w - (w @ t) * t; k = float(np.linalg.norm(w)); M = repere(q, t, w); c = lambda e: enveloppe([(0, 0, r1 + e), (k, 0, r2 + e)], 24)
    p = extrusion(c(ep), -l / 2, l / 2, [c(.004)], fin).T(M); return p + boite((-.02, .15), (-.13, .13), (-l * .75, l * .75), fin=fin, chanfrein=.03).T(M @ tra(k, 0, 0) @ rot("Z", tete) @ tra(r2, 0, 0))


def bati_moteur():
    """Berceau en tubes d'acier peints en blanc : arceau, six bras, deux noeuds arriere ouverts vers l'avant, silentblocs."""
    p = balaye(np.array([(x, y, A_S - S_ARCEAU) for x, y in _contour_arceau()]), R_TUBE, 14, BLANC, bouts=False); s_ = Piece()
    for c in (1, -1):
        T = _struts(c)
        p = p + balaye(np.array([T["haut"][0], _au(T["haut"], 67.3)[0], V(c * 21.0, 10.74, 70.9)]), R_BRAS, 18, BLANC, bouts=False) + balaye(droite(*T["bas"]), R_BRAS, 18, BLANC, bouts=False) + balaye(droite(*T["sol"]), .55, 14, BLANC, bouts=False)
        a, b = T["noeud"]; L = float(np.linalg.norm(b - a))                                                                   # tube ouvert a l'avant : le crochet du tirant de porte s'y loge
        p = p + revolution([(1.7, 0), (1.7, .50), (.03, .50), (0, .52), (0, .58), (.03, .60), (L, .60)], 28, BLANC, seuil=50).T(repere(a, b - a))
        q, u = _au(T["bas"], 39.7); p = p + revolution([(-.06, .60), (0, .80), (.16, .80), (.22, .74), (1.35, .66), (1.42, .60)], 24, BLANC, seuil=35).T(repere(q, u))      # manchon a collerette du bras inferieur
        for n_, r0 in (("bas", R_BRAS), ("sol", .55)):                                                                         # manchons coniques soudes sur l'arceau
            q, u = _au(T[n_], S_ARCEAU); p = p + revolution([(.20, r0 + .20), (.55, r0 + .19), (1.9, r0 + .03), (2.0, r0 - .02)], 18, BLANC, seuil=50).T(repere(q, u))
        q, u = _au(T["haut"], S_ARCEAU); p = p + revolution([(.45, .90), (.74, .80), (.96, .71), (1.30, .656), (1.6, .63)], 22, BLANC, seuil=60).T(repere(q, u))           # conge soude du bras superieur sur le te
        q, t, _ = _arc(math.degrees(math.atan2(T["bas"][0][1], T["bas"][0][0]))); p = p + revolution([(-1.05, .67), (-.95, .80), (.95, .80), (1.05, .67)], 18, BLANC).T(repere(q, t))
        C = _contour_arceau(); C = C[(C[:, 0] > 5) & (C[:, 1] > -3)]; C = C[np.argsort(C[:, 1])]; Y = np.array([6.50, 6.56, 7.1, 7.7, 8.17, 8.25])                    # [V] te : fourreau de rayon 0,75, cordon de soudure a y 6,5 sous le bras
        p = p + balaye(np.array([V(c * float(np.interp(y, C[:, 1], C[:, 0])), y, S_ARCEAU) for y in Y]), [.70, .755, .75, .75, .75, .69], 22, BLANC)
        for s in (49.80, 50.33):                                                                                              # double collerette blanche du bras superieur ; [V] fente a s 50,07 (865, 872, 877, 906 : 50,0 a 50,4)
            q, t = _au(T["haut"], s); p = p + revolution([(-.24, .62), (-.24, .70), (-.17, .78), (.17, .78), (.24, .70), (.24, .62)], 24, BLANC, seuil=40).T(repere(q, t))
        q, t = _au(T["haut"], 50.065); p = p + tube(-.20, .20, .60, .69, 24, BLANC).T(repere(q, t))
        q, t = _au(T["bas"], 60.6); p = p + bombee(.13, "visserie").T(repere(q + norme((c * .92, -.38, .085)) * .62, (c * .92, -.38, .085)))      # [V] vis (18,76 ; 6,38 ; s 60,6)
        # ferrures arriere boulonnees sur la cloison
        for q, r in ((T["noeud"][1], .78), (T["sol"][1], .9)):
            M = repere((q[0], q[1], A_S - 70.95), (0, 0, 1)); s_ = s_ + revolution([(0, r * 1.56), (.32, r * 1.56), (.38, r * 1.48), (.38, r * 1.12), (.9, r * 1.04), (1.5, r * .98)], 28, "acier_usine", seuil=30).T(M)
            s_ = s_ + aux(ecrou(.26, tige_=.18), [polaire(r * 1.32, a) for a in (40, 130, 220, 310)], .38).T(M)
    for th in (-2, 182):                                                                                                      # silentblocs : du plat de fixation du moteur a l'arceau, par l'echancrure du cone du plenum ; aucun au-dessus (l'arceau y est lisse sur la video)
        M = radial(E_FIXATION, th); R_ = _arc(th)[2]; k = (R_ - R_TUBE + .16 - 10.08) / 1.72; z = lambda u: 10.08 + (u - 10.08) * k
        s_ = s_ + bloc(rect(2.35, 2.35, .35), 9.63, 9.76, .03, "acier_usine").T(M) + revolution([(9.74, 1.02), (10.02, 1.02), (10.08, .96), (10.08, .7)], 26, "acier_usine").T(M)
        s_ = s_ + revolution([(10.06, .90), (10.06 + .06 * k, 1.20), (z(10.75), 1.20), (z(10.81), .90)], 26, "gaine_noire", seuil=70).T(M) + revolution([(z(10.79), .7), (z(10.79), 1.0), (z(11.05), 1.0), (z(11.12), .9), (z(11.80), .84)], 26, "acier_usine").T(M)
        s_ = s_ + (ecrou(.38, tige_=.15) + revolution([(-.16, .62), (0, .62)], 16, "acier_usine")).T(radial(S_ARCEAU + .19, th, R_ + R_TUBE + .02))
    return p, s_


def rubans_bati():
    """Rubans PTFE bruns, colliers bleus et colliers coussines noirs poses sur les bras ; la ligne inox que porte le bras inferieur."""
    p = Piece(); TV = souple(_tresse_bras(), .5)
    for c in (1, -1):
        T = _struts(c); H, B = T["haut"], T["bas"]

        def ruban(X, s, l, r=R_BRAS + .012, fin="ruban_brun"):
            q, t = _au(X, s - l / 2); p_, _ = _au(X, s + l / 2); return revolution([(0, r * .95), (0, r - .008), (.01, r), (float(np.linalg.norm(p_ - q)) - .01, r), (float(np.linalg.norm(p_ - q)), r - .008), (float(np.linalg.norm(p_ - q)), r * .95)], 18, fin).T(repere(q, t))

        def lien(X, s, tete, r=R_BRAS + .03):
            q, t = _au(X, s); return ligature(q, t, r, tete)
        # [V] stations lues avec des anneaux en trois dimensions sur 865, 872, 877 et 906 (0,2 in) ; la derniere paire est seulement decalee comme sa voisine
        for s, l in ((45.36, .42), (48.70, .72), (50.92, .74), (53.93, .66), (57.62, .72), (61.62, .66), (65.45, 1.1)):
            p = p + ruban(H, s, l)
        for s, tete, b in ((40.7, (0, 1, .2), 20), (45.05, (0, 1, .2), 60), (47.85, (0, 1, .2), 95), (50.95, (-c * .3, .9, 0), 95), (53.35, (-c * .4, .9, 0), 80), (57.5, (-c * .3, 1, 0), 25), (61.15, (-c * .2, 1, 0), 30), (64.7, (c * .9, .25, .3), None)):
            p = p + (_lien_commun(TV, *_au(H, s), R_BRAS + .012, tete=b) if c > 0 and b is not None else lien(H, s, tete, R_BRAS + .045))      # a gauche, le meme lien serre le bras et la grosse tresse [V]
        if c > 0:                                                                                                             # [V] collier a patte et manchon de caoutchouc noir, entre les deux premiers liens (872, 880)
            q, t = _au(H, 43.02); p = p + collier(q, t, R_BRAS, (-.15, -1, .1), "gaine_noire", l=.62, lp=.46, ep=.11)
            q, t = _au(H, 43.76); p = p + revolution([(0, .62), (0, .79), (.05, .84), (.30, .86), (.44, .85), (.48, .80), (.56, .80), (.60, .85), (.80, .86), (1.03, .84), (1.09, .78), (1.09, .62)], 24, "gaine_noire", seuil=40).T(repere(q, t))
        for s, l in ((51.35, .55), (52.35, .95)):
            p = p + ruban(B, s, l)
        p = p + lien(B, 43.4, (c * .7, .5, 0)) + ruban(B, 43.5, .7)
        q, t = _au(B, 45.9); p = p + collier(q, t, R_BRAS, (-c * .5, .8, 0), "gaine_noire", l=.80, lp=.5, ep=.15)
        for th in ((68.0, 88.0, 38.9) if c > 0 else (112.0, 141.1)):                                                          # liens de l'arceau
            q, t, _ = _arc(th); p = p + tube(-.42, .42, R_TUBE * .95, R_TUBE + .012, 16, "ruban_brun", ch=.008).T(repere(q, t)) + _lien_commun(TV, q, t, R_TUBE + .012, tete=10 if th == 38.9 else 60)
        L = [(16.15, 4.75, 55.2), (16.50, 5.42, 56.7), (17.30, 6.42, 58.4), (17.85, 7.10, 59.95), (18.16, 7.90, 61.26), (18.46, 8.42, 62.4), (18.32, 8.62, 63.4), (17.90, 8.70, 64.7), (17.36, 9.0, 66.3), (17.2, 9.3, 68.3), (17.2, 9.3, 70.9)] if c > 0 else [(-16.45, 5.2, 55.2), (-16.93, 5.95, 57.0), (-17.75, 7.03, 59.6), (-18.2, 7.95, 61.5), (-18.4, 8.6, 64.0), (-18.3, 9.1, 67.0), (-17.6, 9.2, 70.9)]
        LI = souple([V(*q) for q in L], .5)                                                                                    # [V] ligne inox : 865, 873, 877 (2 pixels) ; son depart, cache derriere le premier collier, est deduit
        for s, b in ((56.6, (17.01, 5.77, 56.53)), (61.4, (18.56, 7.72, 60.94))):                                              # colliers noirs, feuillard inox au milieu ; [V] boulons de leurs oreilles, qui tiennent la ligne inox
            q, t = _au(B, s); r = R_BRAS; b = V(c * b[0], b[1], b[2]); w = b - q; w = w - (w @ t) * t; k = float(np.linalg.norm(w)); M = repere(q, t, w); f_ = repere(b, M[:3, 1] * c, w)
            p = p + revolution([(-.44, r * .98), (-.44, r + .13), (-.38, r + .19), (-.10, r + .19), (-.08, r + .11), (.08, r + .11), (.10, r + .19), (.38, r + .19), (.44, r + .13), (.44, r * .98)], 26, "gaine_noire", seuil=30).T(M) + tube(-.075, .075, r + .10, r + .14, 26, "inox", ch=.01).T(M)
            p = p + (boite((r + .10, k + .19), (-.10, -.03), (-.17, .17), "inox", .02) + boite((r + .10, k + .19), (.03, .10), (-.17, .17), "inox", .02)).T(M) + (revolution([(.10, .27), (.15, .27), (.16, .24)], 16, "bronze") + ecrou(.25, .22, tige_=.26).T(tra(0, 0, .15)) + six_pans(.36, .15, fin="visserie", z0=-.27, deux_faces=True) + tige(-.2, .2, .11, 8, "visserie")).T(f_)
            g = _coupe_axe(LI, b, norme(LI[int(np.argmin(np.linalg.norm(LI - b, axis=1))) + 1] - LI[int(np.argmin(np.linalg.norm(LI - b, axis=1)))])); u = au_long(LI, max(.05, float(longueur(LI)[int(np.argmin(np.linalg.norm(LI - g, axis=1)))])))[1]
            p = p + tube(-.24, .24, .13, .27, 16, "gaine_noire", ch=.03).T(repere(g, u)) + bloc(enveloppe([(0, 0, .16), (float(np.linalg.norm(g - b)) * .62, 0, .20)], 12), -.215, -.155, .01, "inox").T(repere(b, M[:3, 1] * c, g - b))
        p = p + balaye(allege(LI, 6), .14, 10, "inox") + (six_pans(.40, .5, fin="nickel", deux_faces=True) + revolution([(.45, .2), (.9, .2), (.95, .14)], 12, "nickel")).T(repere(V(*L[0]), V(*L[1]) - V(*L[0])))
    # le goujon vert pendu sous le tube du noeud, son epingle et sa cordelette sont dans pieces_capot (crochet_tirant et tige du tirant)
    return p


# ================================================================== plenum d'entree d'air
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
    r = objet(tige(9.0, 13.6, 2.62, 40, f, 0).T(radial(44.5, 180)), "droite", **KW)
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
    M = radial(44.5, 180)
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
    p = p + balaye(S([_bas(40.4), _bas(38.6), V(19.30, -3.86, 37.45), V(18.72, -3.62, 36.35), V(18.28, -2.95, 35.45), V(17.85, -2.0, 35.05), V(17.35, -.75, 35.10), V(16.70, .15, 34.92), V(15.55, .60, 34.20), V(14.16, .78, 33.45), V(12.5, 1.0, 31.8), V(10.7, 1.75, 29.6), V(9.0, 2.2, 28.6)], .5), .50, 18, f, lg=10.0)
    P = S([V(15.0, .70, 33.88), V(14.16, .78, 33.45), V(12.9, .94, 32.2), V(11.9, 1.25, 31.1)], .4); p = p + balaye(P, .68, 18, "gaine_noire", lg=10.0) + tube(-.2, .2, .60, .72, 20, "inox", .01).T(repere(*au_long(P, .45)))
    d = norme((1, -.30, -.28)); return p + revolution([(-.05, 1.0), (.14, 1.0), (.16, .72), (.7, .64), (.7, .45)], 24, f).T(repere(V(9.05, 2.2, 28.6), d)) + aux(ecrou(.15), [polaire(.86, 60 * i) for i in range(6)], .14).T(repere(V(9.05, 2.2, 28.6), d))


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


CONTOUR_CAISSON = ((11.6, -9.7), (22.75, -9.7), (22.65, 1.55), (17.0, 2.0), (11.6, 1.75))
S_CAISSON = (55.5, 70.7)


def _relief_caisson(y, s):
    """Panneau rapporte du flanc : il ressort d'un demi-pouce, avec un pli franc devant et un rebord incline en haut et en bas."""
    r = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1)); b = -.20 * np.clip((s - 59.4) / 2.4, 0, 1)
    return .55 * r((s - 59.30) / .26) * np.clip((1.05 - y) / .88, 0, 1) * np.clip((y - (-4.95 + b)) / .60, 0, 1)


def _enveloppe_caisson():
    """Feuille d'inox gaufree qui habille le caisson. UV en pouces, projetees face par face : les rangs du motif suivent l'axe de l'avion."""
    c = adouci(CONTOUR_CAISSON, [.8, .8, .35, 6.0, .8], 22.5); C = []
    for i in range(len(c)):
        a, b = np.array(c[i]), np.array(c[(i + 1) % len(c)]); L = float(np.linalg.norm(b - a))
        if a[0] > 22.5 and b[0] > 22.5 and L > 4:                                                                             # flanc : points serres sur les plis du panneau
            ys = [y for y in (-8.2, -7.4, -6.6, -5.8, -5.15, -4.95, -4.65, -4.35, -3.7, -3.0, -2.2, -1.4, -.6, .05, .17, .45, .75, 1.05) if min(a[1], b[1]) + .1 < y < max(a[1], b[1]) - .1]; T = [0.0] + sorted(abs((y - a[1]) / (b[1] - a[1])) for y in ys)
        else:
            n = max(1, math.ceil(L / .95)); T = [k / n for k in range(n)]
        C += [tuple(a + (b - a) * t) for t in T]
    C = np.array(C); d = np.roll(C, -1, 0) - np.roll(C, 1, 0); n_ = np.c_[d[:, 1], -d[:, 0]] / np.linalg.norm(d, axis=1)[:, None]; arc = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]
    ST = [(55.5, .26), (55.54, .13), (55.65, .04), (55.85, 0)] + [(s, 0) for s in (56.5, 57.2, 57.9, 58.6, 59.1, 59.30, 59.43, 59.56, 60.1, 60.8, 61.5, 62.2, 63.0, 63.8, 64.6, 65.4, 66.2, 67.0, 67.8, 68.6, 69.4, 70.1, 70.7)]
    V_ = []
    for s, e in ST:
        k = min(1.0, max(0.0, (s - 55.5) / .8)); q = C - n_ * e + n_ * (k * (.045 * _froisse(s / 1.5, arc / 1.35) + .022 * _froisse(s / .7 + 9, arc / .62, 1)))[:, None]; x = q[:, 0] + np.where(C[:, 0] > 22.5, _relief_caisson(C[:, 1], s), 0)
        V_ += [ps(a, b, s) for a, b in zip(x, q[:, 1])]
    V_ = np.array(V_); m = len(C); F = [(i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j) for i in range(len(ST) - 1) for j in range(m)] + [tuple(range(m)), tuple(range((len(ST) - 1) * m, len(ST) * m))[::-1]]
    G = np.array([17.2, -4.0, A_S - 63.0]); R, UV = [], []
    for f in F:
        q = V_[list(f)]; nf = np.cross(q[1] - q[0], q[2] - q[1]) if len(f) == 4 else np.array([0, 0, float(aire([tuple(p[:2]) for p in q]))])
        if nf @ (q.mean(0) - G) < 0:
            f = f[::-1]; q = q[::-1]; nf = -nf
        k = int(np.argmax(np.abs(nf))); s = A_S - q[:, 2]; R.append(f); UV.append([(float(a), float(b)) for a, b in ((zip(s, q[:, 1])) if k == 0 else (zip(s, q[:, 0])) if k == 1 else (zip(q[:, 0], q[:, 1])))])
    return Piece().ajoute(V_, R, UV, "gaufre")


def caisson():
    """Caisson habille d'une feuille d'inox gaufree, bas arriere gauche de la baie : l'enveloppe, puis ses ferrures."""
    p = Piece(); f = "inox_poli"; xf = lambda y, s: 22.70 + float(_relief_caisson(np.array(y), s))
    # ourlets ecrases et agrafes : arete exterieure du dessus, arete avant du flanc
    H = []
    for i, s in enumerate(np.arange(56.0, 66.2, .60)):
        e = .035 * float(_froisse(i * .9, .3, 3)); H.append([V(22.62, 1.66, s), V(22.80 + e, 1.60, s), V(22.86 + e, 1.34, s), V(22.80 + e, 1.10 + .5 * e, s), V(22.66, 1.12, s)])
    p = p + loft(H, f, bouts=(True, True))
    for s in np.arange(56.6, 66.0, 1.35):
        p = p + tige(-.20, .20, .032, 6, "inox").T(repere(V(22.88, 1.36, s), (.12, 1, 0)))
    H = []
    for i, y in enumerate(np.arange(1.0, -9.0, -.70)):
        e = .03 * float(_froisse(i * .8, 4.3, 5)); H.append([V(22.60, y, 55.62), V(22.80 + e, y, 55.66), V(22.86 + e, y, 55.95), V(22.80 + e, y, 56.18), V(22.66, y, 56.16)])
    p = p + loft(H, f, bouts=(True, True))
    for y in np.arange(.3, -8.6, -1.5):
        p = p + tige(-.18, .18, .032, 6, "inox").T(repere(V(22.88, y, 55.92), (0, 0, 1)))
    # mise a l'air du flanc
    M = repere(V(22.66, -.35, 58.42), (1, 0, 0), (0, 0, -1)); p = p + revolution([(-.10, 1.02), (.10, 1.02), (.13, .98), (.15, .85), (.95, .765), (1.02, .765), (1.04, .74), (1.02, .69), (.10, .70)], 30, "inox", seuil=32).T(M) + tige(.05, .16, .71, 24, "interieur_noir", 0).T(M)
    # platine lisse ou entrent les deux gaines rouges, bagues d'etancheite
    M = repere(V(22.0, 1.70, 67.4), norme((.085, 1, 0)), (0, 0, -1)); p = p + bloc(rect(2.5, 2.25, .16), -.06, .05, .015, f).T(M) + aux(bombee(.13, "visserie"), [(a, b) for a in (-1.08, 1.08) for b in (-.95, .95)], .05).T(M)
    for x, s in ((22.47, 67.3), (21.5, 67.72)):
        p = p + revolution([(-.02, .40), (-.02, .53), (.10, .53), (.16, .48), (.18, .40)], 22, "gaine_noire", seuil=50).T(repere(V(x, 1.78, s), (0, 1, 0)))
    # arrivees d'air sur la face avant
    for x, y, r_, e in ((19.95, -3.95, .80, .34), (18.25, -4.45, .50, .22)):
        p = p + revolution([(-.05, r_ + e), (.07, r_ + e), (.09, r_ + .06), (.62, r_ + .03), (.62, r_ - .08)], 26, "alu_brut").T(repere(V(x, y, 55.5), (0, 0, 1))) + aux(bombee(.10, "visserie"), [polaire(r_ + e * .62, 90 * i + 45) for i in range(4)], .07).T(repere(V(x, y, 55.5), (0, 0, 1))) + feuillard(V(x, y, 54.98), (0, 0, 1), r_ + .055, .30, "inox", (.3, -1, 0))
    p = p + tige(-.1, .55, .19, 10, "or_anodise").T(repere(V(17.45, -5.10, 55.5), (0, 0, 1))) + six_pans(.46, .16, fin="visserie").T(repere(V(17.45, -5.10, 55.48), (0, 0, 1)))
    # patte et fil de retenue
    M = repere(V(20.5, 1.86, 55.62), (.05, 1, 0), (0, 0, 1)); p = p + bloc(rect(1.0, .55, .10), -.06, .05, .015, "inox").T(M) + bombee(.13, "visserie").T(M @ tra(-.28, 0, .05)) + tore(0, .10, .035, 14, 6, "inox").T(M @ tra(.46, 0, .10) @ rot("X", 90))
    p = p + balaye(souple([V(20.5, 1.96, 55.12), V(21.0, 1.90, 54.8), V(21.2, 1.74, 54.13), V(21.25, 1.09, 53.06), V(21.25, .10, 52.09), V(21.25, -.70, 51.82), V(21.25, -2.10, 51.98), V(21.25, -3.95, 52.46), V(21.25, -5.71, 53.15), V(21.2, -6.61, 53.88), V(21.2, -6.64, 54.53), V(21.2, -5.95, 54.91), V(21.25, -4.83, 55.07), V(21.5, -4.2, 55.45)], .6), .045, 6, "inox")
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


def alternateur_secours():
    """Alternateur de secours : carter avant gris a plaque, stator noir, carter arriere a oreilles, deux ventilateurs, poulie doree."""
    M = _axe(AXE_ALT, 0); f = "alu_sable"; l = lambda *q: (M @ np.array([*q, 1.0]))[:3]
    p = revolution([(53.95, .70), (53.95, .81), (54.34, .81), (54.38, 1.35), (54.44, 1.55)], 28, "alu_brut", seuil=30).T(M) + revolution([(54.42, 1.2), (54.42, 1.80), (54.47, 2.25), (54.56, 2.52), (54.68, 2.62), (54.80, 2.655), (55.40, 2.66), (55.42, 2.635), (55.46, 2.635), (55.48, 2.66), (56.16, 2.66), (56.20, 2.55)], 56, f, seuil=24).T(M)
    p = p + revolution([(56.18, 2.585), (57.30, 2.585)], 56, "noir_satin").T(M) + somme([boite((2.57, 2.63), (-.045, .045), (56.2, 57.28), "acier_sombre").T(M @ rot("Z", 30 * i + 8)) for i in range(12)])
    p = p + revolution([(57.27, 2.5), (57.30, 2.70), (57.86, 2.72), (57.90, 2.88), (57.95, 2.92), (58.26, 2.92), (58.32, 2.88), (58.36, 2.60), (58.42, 1.9), (58.42, 1.0)], 56, f, seuil=26).T(M)
    for i in range(12):                                                                                                       # ouies des deux flasques
        p = p + bloc(rect(.62, .30, .12, 1.98, 0), 54.40, 54.52, .02, "interieur_noir").T(M @ rot("Z", 30 * i + 15)) + bloc(rect(.62, .34, .14, 1.75, 0), 58.36, 58.44, .02, "interieur_noir").T(M @ rot("Z", 30 * i))
    for a in (78, 168, 258, 348):                                                                                             # tirants : oreilles, tige, ecrou dore et fil frein
        q = polaire(3.02, a); r = polaire(2.5, a)
        for s0, s1 in ((55.30, 56.30), (57.28, 58.10)):
            p = p + bloc(enveloppe([(*q, .33), (*r, .52)], 16), s0, s1, .05, f, bas=.05).T(M)
        p = p + tige(56.2, 57.4, .115, 8, "visserie").T(M @ tra(*q)) + tige(54.98, 55.32, .10, 8, "visserie").T(M @ tra(*q)) + (ecrou(.23, .24, tige_=.34, fin="or_anodise")).T(M @ tra(*q, 56.30)) + balaye(souple([l(q[0] + .22, q[1], 56.52), l(q[0] + .34, q[1] + .10, 56.40), l(q[0] * .93, q[1] * .93, 56.62)], .15), .018, 5, "visserie")
    # oreille du bras tendeur, trou taraude ; patte coulee vers le boitier d'accessoires
    q = polaire(2.97, 45); c = enveloppe([(*q, .42), (*polaire(2.2, 45), .85)], 18); p = p + bloc(c, 57.36, 58.12, .06, f, bas=.06).T(M) + revolution([(58.13, .30), (58.14, .20), (58.02, .15), (57.9, .15), (57.9, 0)], 16, "acier_sombre", seuil=40).T(M @ tra(*q))
    q = V(8.15, 2.55, 57.95); b = l(*polaire(2.1, 218), 57.8); p = p + bloc(enveloppe([(0, 0, .62), (float(np.linalg.norm(b - q)), 0, .95)], 18), -.30, .30, .06, f, bas=.06).T(repere(q, (0, 0, 1), b - q)) + ecrou(.34).T(repere(q + np.array([.1, .05, .30]), (0, 0, 1)))
    # ventilateur : disque plein a bord clair, pales triangulaires repliees vers le carter
    for k in range(9):
        N = M @ rot("Z", 40 * k + 14); p = p + extrusion([(2.05, 58.52), (2.84, 58.60), (2.86, 59.02), (1.75, 59.02)], -.022, .022, fin="acier_sombre").T(N @ np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, 1, 0, 0], [0, 0, 0, 1.0]]))
    p = p + revolution([(59.00, .8), (59.00, 2.84), (59.02, 2.90), (59.06, 2.92)], 64, "acier_sombre", seuil=30).T(M) + revolution([(59.06, 2.92), (59.09, 2.90), (59.10, 2.82)], 64, "alu_brut").T(M) + revolution([(59.10, 2.82), (59.10, .8)], 64, "acier_sombre").T(M) + revolution([(58.4, .82), (59.70, .82)], 24, "acier_sombre").T(M)
    # poulie doree : deux joues, petite gorge, gorge noire de la courroie, joue et ecrou au fond d'un lamage
    e = S_COURROIES[1]; g = "or_anodise"
    p = p + revolution([(59.12, .6), (59.12, 1.32), (59.16, 1.40), (59.44, 1.40), (59.48, 1.30), (59.54, 1.30), (59.58, 1.40), (59.68, 1.40), (59.72, 1.32)], 44, g, seuil=30).T(M) + revolution([(59.72, 1.32), (59.75, 1.16), (e + .22, 1.16), (e + .26, 1.32)], 44, "gaine_noire").T(M)
    p = p + revolution([(e + .26, 1.32), (e + .32, 1.40), (e + .72, 1.40), (e + .78, 1.34), (e + .78, .74), (e + .60, .70), (e + .60, .40)], 44, g, seuil=30).T(M) + (tige(-.1, .10, .42, 20, "acier_usine") + ecrou(.50, .26, tige_=.10)).T(M @ tra(0, 0, e + .56)) + aux(bombee(.10, "rouge_vif"), [polaire(.95, 35), polaire(.95, 52)], e + .78).T(M)
    # bornes avant : deux goujons, cosses, manchon blanc, capuchon rouge, boucles noires
    q = polaire(2.28, 76); N = M @ tra(*q, 54.60) @ rot("X", 180); p = p + tige(-.1, .72, .10, 8, "visserie").T(N) + ecrou(.20, tige_=0).T(N) + bloc(enveloppe([(0, 0, .17), (.42, .12, .10)], 12), .20, .245, .01, "cuivre").T(N) + ecrou(.20, tige_=0, fin="rouge_vif").T(N @ tra(0, 0, .25))
    w = V(15.85, 6.35, 54.10); p = p + balaye(souple([V(15.1, 8.55, 53.30), V(15.55, 7.5, 53.65), w], .5), .19, 12, "cable_blanc") + balaye(souple([w, V(15.88, 5.95, 54.28), l(q[0] + .12, q[1], 54.36)], .3), .06, 7, "inox") + balaye(souple([w + np.array([.05, 0, .04]), V(15.98, 5.9, 54.05), l(q[0] + .1, q[1] + .12, 54.2)], .3), .045, 6, "cable_blanc")
    q = polaire(2.20, 158); N = M @ tra(*q, 54.55) @ rot("X", 180); p = p + tige(-.1, .30, .16, 10, "acier_usine").T(N) + revolution([(.18, .20), (.20, .25), (.62, .24), (.80, .14), (.82, 0)], 14, "rouge_vif", seuil=50).T(N)
    for z, y in ((0, 0), (.24, .10)):
        p = p + balaye(souple([l(-.6, 1.75, 54.5) + np.array([0, y, 0]), V(14.6 + z, 3.55, 53.4), V(14.2 + z, 2.35, 53.0), V(13.6 + z, 1.95, 53.5), V(12.9 + z, 2.6 + y, 54.0), V(12.5 + z, 3.3 + y, 54.45)], .35), .11, 8, "gaine_noire")
    return p + ligature(V(14.32, 2.40, 53.02), norme((-.55, -.75, -.15)), .24, (.4, 0, 1))


def compresseur_clim():
    """Compresseur de climatisation, son support dore, le connecteur et la borne coiffee de rouge."""
    M = _axe(AXE_CLIM, -1.6); f = "alu_sable"; e = S_COURROIES[0] + 1.6
    p = revolution([(55.4, 0), (55.4, 1.7), (55.6, 1.95), (56.4, 2.02), (56.45, 2.25), (56.85, 2.28), (56.9, 2.05), (59.5, 2.05), (59.55, 2.32), (60.05, 2.32), (60.1, 2.05), (61.2, 1.85), (61.62, 1.55), (61.66, 1.0)], 40, f, seuil=30).T(M)
    for a in (10, 55, 100, 145, 190, 235, 280, 325):
        q = polaire(2.12, a); p = p + tige(56.0, 60.2, .24, 10, f).T(M @ tra(*q)) + chc(.19).T(M @ tra(*q, 60.2)) + (chc(.19).T(rot("X", 180)).T(tra(0, 0, 56.0))).T(M @ tra(*q))
    for s in (57.6, 58.4, 59.1):
        p = p + revolution([(s, 2.0), (s + .02, 2.16), (s + .16, 2.16), (s + .18, 2.0)], 40, f).T(M)
    for x, y, s0, s1 in ((8.78, 12.06, 57.65, 58.95), (9.10, 11.50, 57.55, 58.55)):                                          # bossages et vis du flasque arriere
        p = p + (tige(s0, s1, .235, 14, f, .04) + revolution([(s1, .16), (s1 + .02, .19), (s1 + .05, .19)], 14, "visserie") + six_pans(.30, .20, fin="visserie", z0=s1 + .05, deux_faces=True)).T(_axe((x, y), 0))
    p = p + bloc(rect(1.5, 1.3, .3, 0, 0), 0, .55, .12, f).T(repere(V(6.85, 11.95, 57.6), (0, 1, 0), (0, 0, -1))) + revolution([(.35, .62), (.55, .60), (1.35, .32), (1.42, .24), (1.42, 0)], 24, "alu_brut", seuil=40).T(repere(V(6.75, 12.0, 57.62), (-.06, 1, .10)))      # cone du raccord avant
    p = p + bloc(rect(1.1, 1.0, .25), 0, .60, .10, f).T(repere(V(7.0, 11.9, 58.75), (0, 1, 0), (0, 0, -1))) + (revolution([(0, .36), (.40, .36), (.42, .30)], 18, "alu_brut") + six_pans(.62, .26, fin="nickel", z0=.40, deux_faces=True) + revolution([(.66, .27), (.84, .25), (.86, 0)], 16, "nickel")).T(repere(V(7.0, 12.55, 58.75), (0, 0, -1)))
    p = p + bloc(rect(.52, .44, .10), 0, .34, .06, "nickel").T(repere(V(7.75, 12.35, 56.55), (0, 1, 0))) + tore(0, .20, .07, 16, 6, "nickel").T(repere(V(7.8, 13.05, 56.55), (1, 0, .2))) + balaye(souple([V(7.8, 13.02, 56.58), V(7.7, 13.0, 57.4), V(7.6, 12.86, 58.1), V(7.55, 12.62, 58.75), V(7.5, 12.15, 59.2), V(7.35, 11.75, 59.62)], .3), .085, 7, "gaine_noire")
    p = p + revolution([(-.35, .74), (-.35, .90), (.10, .90), (.12, .74)], 24, "alu_brut").T(repere(V(7.95, 10.6, 53.80), (0, 0, 1)))        # raccord avant, ou arrive la grande gaine rouge
    # embrayage et poulie large
    p = p + revolution([(61.75, .8), (61.75, 2.30), (61.82, 2.42), (62.10, 2.42), (62.16, 2.28), (e + .46, 2.28), (e + .49, 2.42), (e + .62, 2.42), (e + .68, 2.32), (e + .68, 1.95)], 52, "noir_brillant", seuil=30).T(M)
    p = p + revolution([(e + .66, 1.98), (e + .78, 1.9), (e + .82, 1.5), (e + .82, .55), (e + 1.02, .5), (e + 1.07, .3), (e + 1.07, 0)], 36, "noir_satin").T(M) + aux(ecrou(.2, tige_=0), [polaire(1.25, 60 * i) for i in range(6)], e + .82).T(M) + aux(revolution([(e + .74, .28), (e + .90, .24), (e + .93, 0)], 12, "noir_satin"), [polaire(1.6, 60 * i + 30) for i in range(6)]).T(M)
    # support dore a trois nervures ; la chape du milieu tient le bras tendeur vert
    g = "or_anodise"; o = V(AXE_CLIM[0] + 2.7, AXE_CLIM[1] + .75, 56.4); X = repere(o, (0, 1, 0), (0, 0, -1))              # x local = arriere, y local = droite de l'avion
    p = p + bloc(adouci([(-2.75, -.62), (-1.2, -1.15), (2.2, -1.15), (2.2, .9), (-2.75, .50)], .28), 0, .16, .03, g).T(X)
    for x in (-1.0, .52, 1.35):
        p = p + bloc(adouci([(-1.45, -1.1), (.2, -1.1), (1.15, -.62), (1.15, .05), (-1.0, .05)], [.45, .30, .25, .05, .05]), -.09, .09, .02, g).T(repere(o + np.array([.85, 0, -x]), (0, 0, -1), (1, 0, 0)))
    p = p + (tige(-1.35, 1.6, .17, 10, "visserie") + ecrou(.34, fin="or_anodise").T(tra(0, 0, 1.55)) + six_pans(.55, .25, fin="or_anodise").T(tra(0, 0, -1.55))).T(repere(o + np.array([1.55, -.35, -.1]), (0, 0, -1)))
    for x, y in ((-1.9, .15), (1.75, .45)):
        p = p + (ecrou(.36, tige_=0) + tige(-2.0, 0, .34, 12, f)).T(X @ tra(x, y, .16))
    # borne isolee, capuchon rouge et connecteur vertical a bague bleue
    b = V(9.70, 11.42, 53.75); p = p + bloc(rect(1.15, 1.0, .1), -.62 + .60, .10, .02, g).T(repere(b + np.array([0, .10, 0]), (0, 1, 0), (0, 0, 1))) + bloc(rect(1.0, .9, .06), .10, .26, .02, "jaune_vif").T(repere(b + np.array([.12, .10, .12]), (0, 1, 0), (0, 0, 1)))
    p = p + (tige(.2, 1.6, .24, 12, "rouge_vif", .1) + revolution([(-.05, 0), (-.05, .40), (.35, .38), (.45, .25)], 14, "rouge_vif", seuil=50)).T(repere(b + np.array([.15, .55, .10]), (.75, .22, -.35)))
    p = p + connecteur(.34, 1.05, "acier_usine", None, 18).T(repere(b + np.array([0, .02, .05]), (0, -1, 0))) + tube(.12, .27, .30, .375, 18, "nylon_bleu").T(repere(b, (0, -1, 0))) + revolution([(1.0, .30), (1.05, .27), (1.55, .25), (1.6, .14)], 14, "acier_usine").T(repere(b, (0, -1, 0)))
    return p + balaye(souple([b + np.array([1.25, .90, -.45]), V(10.1, 12.62, 53.55), V(9.0, 12.92, 54.0), V(8.3, 13.31, 55.2), V(7.85, 13.66, 56.35), V(7.7, 13.58, 56.82), V(7.66, 13.2, 56.92), V(7.64, 12.55, 56.88)], .35), .115, 9, "gaine_noire")


def bras_tendeur():
    """Bras vert cintre entre le support du compresseur et l'oreille de l'alternateur : il regle la tension de la courroie."""
    f = "primaire_vert"; P = np.array(souple([V(11.45, 10.55, 56.32), V(12.35, 10.15, 56.45), V(13.25, 9.45, 56.65), V(14.05, 8.75, 56.80), V(14.80, 8.0, 56.88), V(15.42, 7.15, 56.92)], .45)); n = len(P)
    T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; S_ = []; e, h = .17, .36
    for q, t in zip(P, T):
        a = norme(np.cross((0, 0, 1), t)); b = np.cross(t, a); S_.append([q + a * u + b * v for u, v in ((-h, -e + .04), (-h + .04, -e), (h - .04, -e), (h, -e + .04), (h, e - .04), (h - .04, e), (-h + .04, e), (-h, e - .04))])
    p = loft(S_, f, bouts=(True, True)); a = P[-1]; t = T[-1]
    p = p + bloc(enveloppe([(0, 0, h), (.05, 0, h)], 24), -e, e, .04, f, bas=.04).T(repere(a, (0, 0, 1), t)) + bloc(enveloppe([(0, 0, h), (-.05, 0, h)], 24), -e, e, .04, f, bas=.04).T(repere(P[0], (0, 0, 1), T[0]))
    return p + (tige(-1.25, .30, .16, 10, "visserie") + six_pans(.46, .20, fin="visserie").T(tra(0, 0, e)) + revolution([(e, .27), (e + .05, .27)], 16, "inox")).T(repere(a, (0, 0, 1))) + boite((P[0][0] - .16, P[0][0] + .10), (P[0][1] + .33, P[0][1] + .40), (P[0][2] - .10, P[0][2] + .10), "rouge_vif", .01)


def courroies():
    """Courroies : large et plate vers le compresseur ; etroite, devant elle, vers l'alternateur."""
    p = Piece()
    for c, r, rd, s, l, e in ((AXE_CLIM, 2.30, 2.57, S_COURROIES[0], .42, .13), (AXE_ALT, 1.18, 1.80, S_COURROIES[1], .20, .15)):
        a = [(*AXE_DEM, rd), (*c, r)]; ext = enveloppe([(x, y, q + e) for x, y, q in a], 48); inn = enveloppe(a, 48)
        p = p + extrusion(ext, A_S - s - l, A_S - s + l, [inn], "gaine_noire")
    return p


def demarreur_generateur():
    """Demarreur-generateur sur la semelle gauche du boitier d'accessoires. Devant lui, sur le meme axe, la poulie cannelee de l'alternateur puis la large poulie du compresseur."""
    M = repere(pe(*AXE_DEM, 0), (0, 0, -1), (0, 1, 0)); g = [(59.70, 1.2), (59.72, 1.72), (59.75, 1.86), (59.78, 1.86)]
    for i in range(15):
        g += [(59.815 + .085 * i, 1.75), (59.855 + .085 * i, 1.86)]
    p = revolution(g + [(61.10, 1.86), (61.13, 1.5), (61.54, 1.5)], 52, "fonte_grise", seuil=20).T(M) + revolution([(61.54, 1.5), (61.55, 2.60), (61.58, 2.70), (61.60, 2.70), (61.62, 2.55), (62.47, 2.55), (62.49, 2.70), (62.53, 2.70), (62.57, 2.58), (62.60, 2.1), (63.48, 2.0), (63.55, 2.1)], 52, "acier_sombre", seuil=30).T(M)
    p = p + collier_v((M @ np.array([0, 0, 63.95, 1]))[:3], (0, 0, -1), 2.55, .5, tete=(.2, 1, 0), fin="inox")
    p = p + revolution([(63.6, 2.0), (63.75, 2.62), (64.2, 2.72), (64.25, 2.95), (64.5, 3.02), (68.4, 3.02), (68.5, 2.94)], 48, "peinture_noire", seuil=25).T(M) + revolution([(68.48, 2.95), (68.6, 3.05), (69.3, 3.05), (69.4, 2.95), (69.45, 2.5), (69.9, 2.2), (70.35, 1.6), (70.45, 1.2), (70.45, 0)], 48, "alu_brut", seuil=30).T(M)
    for i in range(12):
        p = p + bloc(rect(.42, .60, .12), 3.0, 3.07, .01, "interieur_noir").T(repere((M @ np.array([0, 0, 68.95, 1]))[:3], (M[:3, :3] @ np.array([*polaire(1, 30 * i + 15), 0])), (0, 0, 1)))
    for i in range(8):
        p = p + chc(.17).T(M @ tra(*polaire(2.78, 45 * i + 10), 64.2) @ rot("X", 180)) + chc(.17).T(M @ tra(*polaire(2.7, 45 * i), 69.42))
    # adaptateur vert de la semelle et petit carter beige, visibles entre l'alternateur et le caisson
    p = p + revolution([(57.75, 3.80), (57.80, 3.90), (59.10, 3.74), (59.30, 3.62), (59.38, 3.42)], 52, "vert_fonderie", seuil=30).T(M) + bloc(adouci([(6.2, 3.3), (8.35, 3.3), (8.35, 5.15), (6.2, 5.6)], .30), 58.10, 59.62, .12, "boitier_beige").T(np.array([[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, -1, A_E], [0, 0, 0, 1.0]])) + aux(bombee(.13, "visserie"), [(8.05, 3.6), (8.05, 4.85), (6.6, 5.1)], 59.62).T(np.array([[1, 0, 0, 0], [0, -1, 0, 0], [0, 0, -1, A_E], [0, 0, 0, 1.0]]) @ np.diag([1, -1, 1, 1.0]))
    # bornier lateral
    N = repere((M @ np.array([0, 0, 66.6, 1]))[:3], (.80, .60, 0), (0, 0, -1)); p = p + bloc(rect(3.1, 2.0, .2), 2.6, 3.35, .06, "noir_satin").T(N)
    for i, x in enumerate((-1.1, -.37, .37, 1.1)):
        p = p + (tige(3.3, 4.05, .13, 8, "cuivre") + ecrou(.24, tige_=0).T(tra(0, 0, 3.38))).T(N @ tra(x, .35)) + balaye(coude([(N @ np.array([x, .35, 3.62, 1]))[:3], (N @ np.array([x, 1.1, 3.75, 1]))[:3], (N @ np.array([x + .2, 1.9, 2.6, 1]))[:3], (N @ np.array([x + 1.6, 2.6, .8, 1]))[:3]], .4), .17 if i % 3 else .22, 8, "gaine_noire")
    return p + bloc(rect(1.9, 1.2, .1), 3.0, 3.05, .015, "plaque_grise").T(repere((M @ np.array([0, 0, 66.4, 1]))[:3], (.98, -.2, 0), (0, 0, -1)))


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
    g = _helice([V(15.65, -4.6, 26.5), V(15.9, -2.6, 27.35), V(16.5, .4, 28.85), V(16.5, 2.55, 31.0), V(15.45, 2.80, 33.2), V(14.52, 2.12, 35.2), V(13.75, 1.12, 37.6), V(13.35, 3.0, 41.2), V(12.75, 4.25, 46.2), V(13.9, 4.45, 50.4), V(13.55, 4.70, 52.7), V(13.35, 5.0, 54.0)], .855, .355, .045, 16, "gaine_anthracite", "gaine_noire")
    g = g + _embase(V(15.63, -4.85, 26.4), (0, 1, .35), .88, "alu_brut") + feuillard(V(13.35, 5.0, 53.98), (0, 0, 1), .92, .34, "inox", (.8, .5, 0))
    # grosse gaine annelee grise : ventilation du caisson ; elle remonte derriere la jambe verte
    g = g + annelee([V(16.55, -13.05, 27.35), V(15.4, -13.4, 29.3), V(14.4, -13.7, 34.0), V(14.2, -13.7, 40.0), V(14.6, -13.4, 46.0), V(15.7, -13.2, 49.8), V(17.4, -12.6, 51.8), V(19.1, -11.4, 52.5), V(19.85, -9.5, 52.9), V(19.95, -7.6, 53.0), V(19.95, -5.8, 53.35), V(19.95, -4.45, 54.1), V(19.95, -3.95, 55.0)], .785, .34, .085, 18, "tuyau_annele", .5) + _embase(V(16.82, -13.0, 27.2), (-.95, -.1, -.3), .785, "alu_brut")
    # gaine basse : gris mat fonce, fil blanc en helice au pas de 0,29 in ; elle passe cote moteur de la jambe verte [V] (877, 906, 874 ; x 16,5, y -7,0 a s 44,2 et -5,6 a s 50,2)
    g = g + _helice([V(16.55, -7.75, 37.6), V(16.5, -7.6, 39.8), V(16.45, -7.3, 42.2), V(16.45, -7.0, 44.2), V(16.45, -6.6, 45.6), V(16.2, -5.95, 48.2), V(15.95, -5.55, 50.2), V(15.98, -5.20, 52.4), V(16.2, -5.0, 54.0), V(16.2, -4.95, 55.0)], .585, .29, .03, 14, "gaine_anthracite", "cable_blanc", .24)
    g = g + revolution([(-.02, .84), (.10, .84), (.13, .64), (.6, .61), (.6, .50)], 20, "alu_brut").T(repere(V(16.55, -7.80, 37.1), (0, -.06, -.99)))
    # grosse tresse verte : arceau, te, bras superieur gauche, cloison ; [V] couchee contre les tubes et prise dans les memes liens
    vt = "tresse_verte"; Q = _q2(); q, P = dur(_tresse_bras(), R_TRESSE, vt, .6, 14); h = h + q; d = _pres(P, V(16.75, 11.55, 65.25)); h = h + manchon(P, d - .55, d + .45, R_TRESSE + .022, "gaine_noire", 14, .02)
    # branche de l'actionneur : elle sort par le bout de la gaine noire du connecteur, se couche en travers du bras et rejoint la tresse sous un lien noir [V] (865 (655, 510), 892, 906)
    N = _repere_connecteur(); a0 = _l(N, 0, 0, 3.06); a1 = _l(N, 0, .02, 3.75); S_ = lambda s, phi, d: _sur_bras(H, s, phi, d); nd = au_long(P, _pres(P, S_(53.75, 55, 1.0)))
    q, P1 = dur([a0, a1, S_(51.15, -90, .85), S_(52.1, -66, .83), S_(52.95, -34, .83), S_(53.45, 2, .88), nd[0] + np.array([.11, .19, -.10])], .13, vt, .35, 10); h = h + q
    c_ = lambda e: enveloppe([(0, 0, R_TRESSE + e), (.24, 0, .15 + e)], 18); n_ = n_ + extrusion(c_(.03), -.11, .11, [c_(.002)], "gaine_noire").T(repere(nd[0], nd[1], P1[-1] - nd[0])) + boite((-.02, .12), (-.10, .10), (-.10, .10), "gaine_noire", .03).T(repere(nd[0], nd[1], (0, 1, 0)) @ tra(R_TRESSE, 0, 0))
    # branche de la vanne carree : de la tresse, par-dessus le bras, devant puis derriere et sous le boitier de l'actionneur [V] (872, 880, 906) ; gaine noire pres du connecteur
    M, o, d = _cable_vanne_carree(); q = _l(M, *(o + d * .80)); d = _d(M, *d); T_ = au_long(P, _pres(P, S_(43.0, 42, 1.0)))[0]; W_ = [q, q + d * .55, V(15.95, 5.32, 41.35), V(15.6, 5.73, 42.65), V(14.7, 5.86, 43.05), V(14.1, 6.45, 42.7), V(13.98, 7.0, 41.75), S_(41.1, -62, .80), S_(41.6, -24, .79), S_(42.25, 8, .80), T_ + np.array([.05, .36, .20]), T_ + np.array([-.05, .34, -.25]), au_long(P, _pres(P, T_) + .85)[0]]
    q, X = dur(W_, .125, vt, .35, 9); h = h + q + manchon(X, 0, .62, .175, "gaine_noire", 10, .02) + manchon(X, .60, 1.55, .15, "gaine_noire", 10, .01); a, t = au_long(P, _pres(P, T_)); n_ = n_ + _lien_commun(X, a, t, R_TRESSE + .012, .13, tete=20)
    q, P2 = dur([V(16.0, 9.45, 53.35), V(15.35, 9.4, 53.0), V(14.92, 8.7, 52.75), V(14.98, 7.7, 52.75), V(15.3, 6.6, 52.85), V(15.35, 5.4, 52.85), V(15.0, 3.9, 52.55), V(14.9, 1.8, 52.45), V(14.2, .2, 53.0), V(12.6, -.9, 53.9), V(11.2, -2.4, 55.2), V(10.75, -5.0, 57.0), V(10.7, -7.2, 60.0), V(10.7, -7.6, 64.0), V(10.7, -7.6, 70.9)], .19, vt, .6, 12); h = h + q
    lien(P2, V(15.3, 6.4, 52.85), .205, (1, 0, .3)); lien(P2, V(10.7, -7.5, 62.0), .205, (1, .2, 0))
    B_ = V(9.70, 9.80, 53.70); h = h + balaye(allege(souple([B_, B_ + np.array([.05, -.45, .02]), V(10.4, 9.0, 53.75), V(11.8, 8.9, 53.6), V(13.6, 9.2, 53.45), V(15.2, 9.6, 53.3), V(16.0, 9.50, 53.4)], .45), 6), .13, 10, vt)
    # cable de la sonde jusqu'au bras inferieur
    h = h + balaye(allege(souple([V(16.98, -3.93, 45.40), V(16.35, -3.25, 46.3), V(15.5, -2.1, 46.6), V(14.80, -1.10, 45.7), V(14.52, -1.12, 44.2), V(14.0, -1.75, 42.4), V(13.35, -2.70, 40.8), V(12.98, -3.10, 39.7), V(12.67, -3.43, 38.6), V(12.35, -3.94, 37.4), V(12.08, -4.36, 36.4)], .5), 6), .08, 7, "gaine_noire")
    # nappe du bas : conduit creme a bouche ouverte, trois tresses, gros tube vert a rubans ; elle file sous le caisson jusqu'a la cloison
    N_ = [V(13.45, -4.45, 40.75), V(13.5, -5.05, 42.1), V(13.7, -5.8, 43.7), V(14.1, -6.7, 45.6), V(14.9, -7.75, 47.9), V(16.1, -9.4, 50.3), V(17.5, -10.6, 53.2), V(18.8, -10.9, 57.5), V(19.1, -10.9, 64.0), V(19.3, -11.35, 68.0), V(19.3, -11.9, 70.9)]
    P = allege(souple(N_, .7), 6.0); L = longueur(P); a, t = P[0], norme(P[1] - P[0]); h = h + balaye(P, np.interp(L, [0, .5, 1.0], [.50, .48, .43]), 18, "mastic_creme", lg=10.5, bouts=False) + (revolution([(1.5, .0), (1.5, .40), (.10, .425), (-.02, .44), (-.05, .48), (-.02, .53), (.12, .53), (.16, .49)], 24, "mastic_creme", seuil=60)).T(repere(a, t))
    for dx, dy, rr, fin in ((-.10, -.72, .17, "gaine_anthracite"), (-.47, -.66, .17, "gaine_anthracite"), (-.72, -.34, .15, "gaine_anthracite")):
        W_ = [V(12.5 + dx, -6.4 + dy * .5, 36.7), V(12.75 + dx, -5.15 + dy * .6, 37.4), V(13.05 + dx * .6, -4.35 + dy * .6, 38.5), V(13.3 + dx * .8, -4.5 + dy * .95, 39.8)] + [np.array(z) + np.array([dx, dy, 0]) for z in N_[1:-2]] + [V(18.1 + dx * .55, -12.0 + dy * .5, 68.4), V(18.1 + dx * .55, -12.1 + dy * .5, 70.9)]; q, X = dur(W_, rr, fin, .7, 9); h = h + q
        for an in (22, 58):                                                                                                   # [V] deux filets blancs (874)
            h = h + balaye(X + np.array([math.sin(math.radians(an)), math.cos(math.radians(an)), 0]) * rr, .024, 3, "cable_blanc", bouts=False)
    q, X = dur([V(13.0, -6.55, 38.6), V(13.35, -6.75, 41.0), V(13.5, -7.25, 43.6), V(13.6, -8.4, 46.0), V(13.7, -9.9, 48.5), V(14.0, -11.3, 51.5), V(14.6, -12.15, 55.0), V(15.0, -12.4, 58.5), V(15.0, -12.4, 70.9)], .50, "primaire_vert", .8, 16); h = h + q + revolution([(-.12, .30), (-.10, .56), (.35, .56), (.38, .50)], 20, "nickel", seuil=40).T(repere(X[0], X[1] - X[0]))
    for d, l, fin in ((3.35, .85, "ruban_brun"), (5.6, 1.5, "manchon_rouge"), (9.5, .8, "ruban_brun")):
        h = h + manchon(X, d, d + l, .515, fin, 18, .01)
    for q in (N_[4], N_[8]):
        d = _pres(P, q); a, t = au_long(P, d); M = repere(a, t, (0, 1, 0)); I = np.linalg.inv(M); k = [(0, 0, .44)] + [(*(I @ np.array([*(a + np.array([dx, dy, 0])), 1]))[:2], w) for dx, dy, w in ((-.10, -.72, .19), (-.72, -.34, .17))]; c = lambda e: enveloppe([(x, y, w + e) for x, y, w in k], 14)
        n_ = n_ + extrusion(c(.11), -.34, .34, [c(.02)], "gaine_noire").T(M) + extrusion(c(.14), -.12, .12, [c(.10)], "inox").T(M)
    return r_, g, h, n_


def durites_arriere():
    """Gaines et cables du coin arriere (montant, demarreur, climatisation, carburant, huile), d'apres la video."""
    r_ = Piece(); n_ = Piece(); h = Piece(); f = "manchon_rouge"

    def dur(pts, r, fin=f, pas=.7, n=16):
        P = allege(souple(pts, pas), 6.0); return balaye(P, r, n, fin, lg=10.5), P

    def lien(P, q, r, tete):
        nonlocal n_
        a, t = au_long(P, max(.05, _pres(P, q))); n_ = n_ + ligature(a, t, r, tete)
    # deux gaines du montant arriere : sortent de la cloison, passent derriere le noeud blanc et entrent dans le dessus du caisson ; cable noir entre les deux
    r = .385; q, A = dur([V(15.6, 13.4, 70.9), V(15.7, 13.45, 68.5), V(15.9, 13.2, 67.4), V(16.25, 12.6, 66.45), V(17.0, 11.2, 65.80), V(17.8, 9.7, 65.75), V(18.6, 8.2, 65.95), V(20.6, 5.9, 66.5), V(22.0, 4.0, 67.0), V(22.45, 2.6, 67.25), V(22.47, 1.4, 67.3)], r); r_ = r_ + q
    q, B = dur([V(17.6, 12.2, 70.9), V(17.6, 12.2, 67.7), V(17.65, 11.9, 66.95), V(17.95, 10.8, 66.60), V(18.4, 9.3, 66.80), V(18.75, 8.3, 67.05), V(20.4, 5.72, 67.5), V(21.35, 3.62, 67.7), V(21.5, 2.4, 67.72), V(21.5, 1.4, 67.72)], r); r_ = r_ + q
    n_ = n_ + manchon(B, .05, 3.55, .60, "gaine_noire", 22, .05)
    K_ = [V(18.3, 10.7, 70.9), V(18.75, 10.25, 69.5), V(19.45, 9.2, 68.3), V(20.0, 7.7, 67.45)]                              # cable noir : il descend de la cloison derriere le bras inferieur, puis se couche dans le creux des deux gaines, cote exterieur
    for y in (6.3, 5.5, 4.7, 3.9, 3.2, 2.5, 1.9, 1.4):
        a, b = (X[int(np.argmin(np.abs(X[:, 1] - y) + 9 * (X[:, 0] < 18.9)))] for X in (A, B)); t = norme(np.array([.62, -.78, 0]) if y > 3 else np.array([.1, -1.0, 0])); e = b - a; n = norme(np.cross(t, e)); n = n if n @ np.array([1, .5, 0]) > 0 else -n
        K_.append((a + b) / 2 + n * math.sqrt(max(.02, (r + .25) ** 2 - float(e @ e) / 4)))
    q, C = dur(K_, .21, "gaine_noire", .5, 12); h = h + q
    lien(C, V(20.8, 5.5, 67.05), .245, (1, .3, .2)); lien(A, V(20.5, 6.0, 66.5), r + .015, (.6, .3, .8)); lien(B, V(18.4, 9.3, 66.8), r + .015, (.9, .2, .5))
    a, b, c_ = (au_long(X, _pres(X, Y)) for X, Y in ((A, V(22.0, 4.0, 67.0)), (B, V(21.35, 3.62, 67.7)), (C, V(22.0, 3.7, 67.4)))); m = (a[0] + b[0]) / 2; t = norme(a[1] + b[1]); M = repere(m, t, a[0] - b[0]); I = np.linalg.inv(M); k = [((I @ np.array([*q[0], 1]))[:2], w) for q, w in ((a, r), (b, r), (c_, .23))]; c = lambda e: enveloppe([(*q, w + e) for q, w in k], 16)      # collier commun, coussin noir et feuillard inox
    n_ = n_ + extrusion(c(.09), -.32, .32, [c(.0)], "gaine_noire").T(M) + extrusion(c(.12), -.13, .13, [c(.08)], "inox").T(M)
    # cables de puissance du demarreur, sous gaine rouge
    for pts, k, r2 in (([V(13.2, 14.4, 70.9), V(13.1, 14.45, 68.4), V(12.95, 14.35, 67.1), V(12.75, 14.2, 66.1), V(12.5, 13.8, 65.35), V(12.2, 13.2, 65.0), V(11.9, 12.55, 64.85), V(11.2, 11.7, 64.65), V(10.3, 10.6, 64.6), V(9.6, 9.0, 64.9), V(9.0, 7.2, 65.6), V(8.3, 5.9, 66.0), V(7.7, 5.1, 66.1)], V(11.9, 12.55, 64.85), .245),
                       ([V(14.3, 13.9, 70.9), V(14.2, 13.92, 68.4), V(14.05, 13.75, 67.4), V(13.85, 13.45, 66.6), V(13.55, 12.95, 65.95), V(13.2, 12.35, 65.5), V(12.9, 11.95, 65.3), V(12.2, 11.1, 65.25), V(11.3, 9.8, 65.4), V(10.5, 8.0, 66.1), V(9.5, 6.0, 67.0), V(8.0, 4.4, 67.4)], V(12.9, 11.95, 65.3), .245)):
        P = allege(souple(pts, .55), 6.0); d = _pres(P, k); i = int(np.searchsorted(longueur(P), d)); a, _ = au_long(P, d); r_ = r_ + balaye(np.vstack([P[:i], a]), r2, 14, f, lg=10.5); h = h + balaye(np.vstack([a, P[i:]]), .15, 10, "gaine_noire") + manchon(P, d - .35, d + .45, r2 + .015, "gaine_noire", 14, .03)      # gaine rouge pres de la cloison, cable noir nu ensuite
        for e in (3.4, d - 1.3):
            a, t = au_long(P, e); n_ = n_ + ligature(a, t, r2 + .02, (.4, 1, 0))
    # durites roses du circuit de climatisation, sur le dessus, sous la poutre
    for pts, dd in (([V(7.0, 12.50, 58.80), V(6.98, 13.20, 58.72), V(6.85, 13.62, 58.45), V(6.6, 13.81, 58.03), V(6.3, 13.82, 57.55), V(5.9, 13.70, 57.12), V(5.2, 13.42, 56.75), V(3.8, 12.95, 56.55), V(1.8, 12.5, 56.7), V(-.2, 12.2, 57.5), V(-1.7, 12.0, 59.2), V(-2.1, 11.95, 61.5), V(-2.1, 12.0, 70.9)], (.55, 2.05, 6.0, 12.5)),
                    ([V(6.72, 12.95, 57.55), V(6.62, 13.28, 57.15), V(6.5, 13.24, 56.45), V(6.3, 13.08, 55.6), V(5.7, 12.95, 54.95), V(4.4, 12.88, 54.62), V(2.4, 12.72, 54.55), V(.2, 12.52, 54.9), V(-1.7, 12.32, 56.0), V(-3.0, 12.12, 57.9), V(-3.4, 12.0, 60.6), V(-3.4, 12.0, 70.9)], (.95, 2.0, 6.5, 13.0))):
        q, P = dur(pts, .37, "manchon_rose", .55); r_ = r_ + q
        for i, d in enumerate(dd):
            a, t = au_long(P, d); r_ = r_ + tube(-.13, .13, .36, .405, 16, "inox" if i == 0 else "cable_blanc", .01).T(repere(a, t)); n_ = n_ + (ligature(*au_long(P, d + .35), .385, (.5, 1, 0)) if i in (1, 2) else Piece())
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
    """Vanne noire verticale fixee a la cloison derriere le montant, sa plaque, son raccord a ressort, sa ferrure verte."""
    M = repere(V(17.3, 5.75, 67.95), (0, 1, 0), (0, 0, -1)); f = "noir_brillant"
    p = revolution([(-.35, 0), (-.35, .30), (-.30, .36), (-.02, .38), (0, .52), (.06, .62), (1.55, .62), (1.62, .55), (1.66, .40), (1.80, .38)], 28, f, seuil=35).T(M) + six_pans(.62, .28, fin="acier_sombre", z0=1.78, deux_faces=True).T(M) + six_pans(.42, .20, fin="bronze", z0=2.08, deux_faces=True).T(M)
    p = p + ressort_simple(M @ tra(0, 0, 2.28), .17, .03, 1.0, 7) + tige(2.25, 3.35, .075, 8, "inox").T(M) + revolution([(3.30, 0), (3.30, .16), (3.36, .20), (3.44, .20), (3.50, .13), (3.52, 0)], 16, "inox_poli").T(M)
    p = p + bloc(rect(1.15, .95, .10, 0, -.85), .60, .64, .01, "noir_satin").T(repere(M[:3, 3], (.88, 0, .47), (-.47, 0, .88)))
    # platine creme a l'arriere, ferrure verte vers la cloison
    p = p + boite((16.75, 16.86), (5.6, 8.9), (A_S - 69.2, A_S - 68.0), "boitier_beige", .02) + aux(bombee(.12, "visserie"), [(0, 0), (0, .85)], 0).T(repere(V(16.86, 7.3, 68.35), (1, 0, 0), (0, 0, 1)))
    c = adouci([(68.72, 5.6), (70.9, 4.9), (70.9, 9.0), (69.3, 8.2), (68.72, 7.4)], [.30, .05, .05, .5, .3]); p = p + bloc(c, 17.62, 17.72, .02, "primaire_vert").T(np.array([[0, 0, 1, 0], [0, 1, 0, 0], [-1, 0, 0, A_S], [0, 0, 0, 1.0]])) + boite((17.62, 18.5), (5.0, 8.9), (A_S - 70.94, A_S - 70.84), "primaire_vert", .02) + aux(ecrou(.17), [(0, -1.2), (0, 0), (0, 1.2)], 0).T(repere(V(18.15, 6.95, 70.84), (0, 0, 1), (1, 0, 0)))
    p = p + boite((16.86, 17.64), (6.35, 6.47), (A_S - 69.6, A_S - 68.45), "primaire_vert", .02)
    return p


def ressort_simple(M, R, r, h, tours):
    """Petit ressort helicoidal, axe z du repere M."""
    t = np.linspace(0, 2 * math.pi * tours, int(tours * 12) + 1); return balaye(np.array([(M @ np.array([R * math.cos(a), R * math.sin(a), r + (h - 2 * r) * a / t[-1], 1]))[:3] for a in t]), r, 6, "inox")


def boitiers_divers():
    """Boitier electronique dore derriere la poulie du compresseur, petit miroir de lecture du niveau d'huile."""
    M = repere(ps(.9, 10.95, 60.75), (0, 1, .05), (0, 0, -1)); p = bloc(rect(3.3, 3.0, .10), 0, 2.2, .05, "ruban_brun").T(M) + aux(chc(.13), [(-1.4, -1.25), (1.4, -1.25), (-1.4, 1.25), (1.4, 1.25)], 2.2).T(M)
    E = repere((M @ np.array([-1.05, -1.5, 1.62, 1]))[:3], (1, 0, 0), M[:3, 2]); p = p + bloc(rect(.92, .42, .02), 0, .02, .003, "interieur_noir").T(E) + somme([boite((-.42, .42), (y - .012, y + .012), (.015, .026), "peinture_blanche").T(E) for y in (-.15, -.07, .10, .16)])
    p = p + somme([boite((x - .22, x + .22), (10.78, 10.95), (A_S - 70.95, A_S - 62.2), "primaire_vert", .04) for x in (.1, 1.8)]) + aux(connecteur(.42, 1.0, "acier_usine", "gaine_noire", 18, .7), [(-.05, -.75), (-.05, .75)], 0).T(repere(ps(.9, 12.0, 62.38), (0, 0, -1), (0, 1, 0)))
    M = repere(ps(4.0, 13.86, 61.45), (.80, -.28, .53), (0, 1, 0)); c = adouci([(-1.0, -.62), (1.0, -1.08), (1.0, 1.08), (-1.0, .62)], [.42, .16, .16, .42])
    p = p + bloc(c, 0, .10, .02, "primaire_vert").T(M) + bloc(adouci([(-.60, -.50), (.50, -.76), (.50, .76), (-.60, .50)], .10), .09, .125, .01, "acier_poli").T(M) + aux(rivet(.09), [(.78, -.80), (.78, .80), (-.78, -.40), (-.78, .40)], .10).T(M)
    a = (M @ np.array([.95, 0, .02, 1]))[:3]; return p + balaye(coude([a, a + np.array([-.35, .12, -.15]), np.array(ps(2.75, float(K.hauteur(61.9)) - 1.25, 61.9))], .15), .10, 8, "primaire_vert")


# ================================================================== poutre centrale
def longeron():
    """Poutre superieure en omega, primaire vert : ames percees de trous oblongs, semelle, charnieres des deux portes."""
    f = "primaire_vert"; h = K.hauteur; p = Piece()
    a = math.atan2(float(h(69.0) - h(32.6)), 69.0 - 32.6); L = 36.4 / math.cos(a); o = np.array(ps(0, float(h(32.6)) - 1.25, 32.6)); M = repere(o, (0, math.cos(a), math.sin(a)), (0, math.sin(a), -math.cos(a)))      # x local = arriere, z local = haut
    trous = [rect(4.4, 2.0, 1.0, x, 0) for x in np.linspace(4.2, L - 4.2, 5)]; obl = [rect(2.75, .80, .40, x, .78) for x in (5.6, 12.1, 18.6, 25.1, 31.6)]
    p = p + extrusion([(0, -2.24), (L, -2.24), (L, 2.24), (0, 2.24)], .10, .18, trous, f).T(M)
    for c in (-1, 1):
        W = M @ np.array([[1, 0, 0, 0], [0, 0, c, c * 2.52], [0, 1, 0, 0], [0, 0, 0, 1.0]]); p = p + extrusion([(0, .30), (L, .30), (L, .78), (0, .78)], 0, .08, fin=f).T(W)                                   # ame verticale courte sous la charniere
        p = p + extrusion([(0, 0), (L, 0), (L, 1.56), (0, 1.56)], -.04, .04, obl, f).T(M @ np.array([[1, 0, 0, 0], [0, c * .783, c * .621, c * 1.35], [0, .621, -.783, -.62], [0, 0, 0, 1.0]]))      # face inclinee percee de lumieres ovales
        p = p + extrusion([(0, c * .88), (L, c * .88), (L, c * 1.38), (0, c * 1.38)], -.70, -.62, fin=f).T(M) + extrusion([(0, c * 2.50), (L, c * 2.50), (L, c * 3.30), (0, c * 3.30)], .69, .78, fin=f).T(M)
        p = p + somme([rivet(.10, "primaire_vert").T(M @ tra(x, c * 2.85, .78)) for x in np.arange(.8, L, 1.75)]) + somme([rivet(.10, "primaire_vert").T(W @ tra(x, .50, .08)) for x in np.arange(1.2, L, 1.75)])
        for x in np.arange(.3, L - .4, 1.0):                                                                                  # noeuds de charniere
            p = p + tige(0, .48, .085, 7, "alu_brut").T(M @ tra(x, c * 3.30, .76) @ rot("Y", 90))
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


def faisceaux_cloison():
    """Deux gros faisceaux entre les connecteurs arriere du moteur et la cloison pare-feu, vers le calculateur."""
    c, q = Piece(), Piece(); n_ = Piece()
    for th, R0, e, x, y in ((238.2, 12.45, 58.8, -7.6, -11.2), (231.2, 12.8, 57.8, -9.8, -10.6)):
        a = np.array(pol(R0, th, e)) + np.array([0, 0, -3.0]); S = allege(souple([a, a + np.array([-.1, -.1, -1.4]), V(x + .2, y, 65.5), V(x, y, 69.4)], .6), 5.5); c = c + balaye(S, .33, 12, "cable_blanc")
        for f in (.22, .62):
            b, t = au_long(S, f * longueur(S)[-1]); n_ = n_ + collier(b, t, .33, (0, -1, 0), l=.42, lp=.42)
        q = q + connecteur(.62, 1.5, "acier_usine", "gaine_noire", 20, .7).T(repere(V(x, y, 71.0), (0, 0, 1)))
    return c + n_ + q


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
    for c in (-1, 1):
        g = [(-.42, .40), (.42, .40), (.42, -.10), (.26, -.52), (0, -.68), (-.26, -.52), (-.42, -.10)]; M = X(c * 7.45, -14.85, 14.4); p = p + bloc(adouci(g, .12), -.04, .04, .015, f).T(M) + aux(bombee(.10, "visserie"), [(-.18, .12), (.18, .12), (0, -.28)], .04).T(M)
        p = p + tige(0, 3.4, .11, 10, "anodise_noir").T(repere(ps(c * 8.75, -16.35, 15.2), (-c, 0, 0))) + revolution([(0, .15), (0, .19), (.30, .19), (.36, .13), (.36, .07), (.2, .06)], 12, "visserie").T(repere(ps(c * 5.35, -16.35, 15.2), (-c, 0, 0)))
        for s, y in ((11.6, -16.62), (12.6, -16.72), (14.2, -16.95), (16.4, -17.1)):
            p = p + rivet(.13, "visserie").T(repere(ps(c * float(np.interp(s, [10.3, 13, 16, 23], [9.10, 8.90, 8.60, 8.0])), y, s), (-c, 0, 0)))
    return p + tige(-7.4, 7.4, .045, 6, "visserie").T(repere(ps(0, -14.98, 14.4), (1, 0, 0)))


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
    f = "alu_brut"; X = lambda y, s: repere(ps(0, y, s), (1, 0, 0), (0, 0, -1)); p = Piece(); q = Piece(); xv = 9.0
    c = [(-.25, .18), (.1, .22), (4.3, .08), (4.3, -.04), (.1, -.10), (-.25, -.06)]; y1, s1 = -13.15, 32.75
    p = p + extrusion(c, -6.95, 6.95, fin=f).T(X(y1, s1) @ rot("Z", -7)) + tige(-7.9, xv + .22, .16, 10, "acier_usine").T(X(y1, s1))
    p = p + bloc(rect(12.24, 5.14, .20), -.085, .02, .02, f, bas=.02).T(_rampe()) + aux(rivet(.09), [(x, y) for y in (-2.25, 2.35) for x in np.arange(-5.6, 5.7, 1.4)], .02).T(_rampe())
    p = p + somme([tige(x - .55, x + .55, .17, 10, "acier_usine").T(_rampe(-2.62, .12) @ rot("Y", 90)) for x in (-5.0, -1.7, 1.7, 5.0)]) + tige(-7.9, xv + .22, .10, 10, "acier_usine").T(_rampe(-2.62, .12) @ rot("Y", 90))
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
# le corps du verin (x -6,19, y -16,79 train rentre), le levier de relais au braquage de 28 deg (x -7,11, y -22,95) et les cornieres des charnieres de trappe (x 6,74).
OUV_CLOISON = [(6.95, None), (6.95, -13.00), (4.50, -13.00), (4.50, -8.80), (-4.50, -8.80), (-4.50, -16.62), (-6.42, -16.62), (-6.42, -22.80), (-7.35, -22.80), (-7.35, None)]
PASSAGES_HARNAIS = ((8.55, -8.45), (10.0, -8.0), (-8.7, -8.45))                                                         # cables du moteur vers l'EEC : hors de la largeur du puits et au-dessus du raidisseur
TUYAUX_PUITS = ((6.62, -10.84), (-6.50, -10.74))                                                                       # tuyaux des angles du plafond du puits, qui debouchent ici
FLEXIBLES_VERIN = ((-6.62, -12.95), (-6.50, -11.85))                                                                   # flexibles hydrauliques du verin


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
    return revolution([(.012, 0), (.012, r_), (.075, r_), (.095, r_ - .03), (.095, 0)], 24, fin) + aux(rivet(.10), [polaire(r_ - .10, 45 + 90 * i) for i in range(4)], .095)


def _tube_de_liaison(Q):
    """Tuyau rigide qui relie par-dessus l'ouverture les deux tuyaux des angles du puits : raccords passe-cloison, coudes et colliers."""
    (xg, yg), (xd, yd) = TUYAUX_PUITS; P = coude([(xg, yg, .55), (xg, yg, 1.02), (xg, -8.1, 1.02), (5.75, -7.62, .86), (-4.55, -7.62, .86), (-5.22, -8.25, 1.02), (-5.22, -10.1, 1.02), (xd, yd, 1.02), (xd, yd, .55)], .42); P = np.array(P); p = balaye(P, .16, 12, "inox"); L = longueur(P)
    for x, y in TUYAUX_PUITS:
        p = p + (_passe_tube(.50) + six_pans(.62, .24, fin="inox", deux_faces=True).T(tra(0, 0, .09)) + raccord(.175, "inox", .55).T(tra(0, 0, .30))).T(tra(x, y))
    for f in (.24, .42, .62):
        a, t = au_long(P, f * L[-1]); p = p + collier(a, t, .16, (0, 0, -1), "gaine_noire", l=.40, lp=.60, ep=.07)
    return p.T(Q)


def _coupleur():
    """Coupleur hydraulique auto-obturant et son capuchon, axe z vers l'avant."""
    p = _passe_tube(.46) + six_pans(.70, .30, fin="inox", deux_faces=True).T(tra(0, 0, .09)) + revolution([(.36, 0), (.36, .30), (.40, .34), (.86, .34), (.90, .30), (.90, 0)], 24, "acier_usine")
    p = p + somme([revolution([(z - .03, .33), (z - .02, .365), (z + .02, .365), (z + .03, .33)], 24, "acier_usine", ferme=True) for z in (.50, .62, .74)])
    return p + revolution([(.86, 0), (.86, .36), (.89, .39), (1.24, .39), (1.29, .34), (1.29, 0)], 20, "rouge_vif", seuil=30) + revolution([(1.27, 0), (1.27, .13), (1.36, .13), (1.38, .11), (1.38, 0)], 12, "inox")


def cloison_pare_feu():
    """Tole inox a l'arriere du compartiment, ouverte au passage du train avant ; raidisseurs, passages de cables et raccords des tuyaux du puits."""
    from pieces_capot import section
    C = section(K.S_CLOISON, 96); c = rentre([tuple(q) for q in C], .30); Q = np.array([[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, A_S - K.S_CLOISON], [0, 0, 0, 1.0]])
    p = extrusion(_entaille(c), -.06, 0, trous=[cercle(x, y, .49, 24)[::-1] for x, y in TUYAUX_PUITS] + [cercle(x, y, .40, 24)[::-1] for x, y in FLEXIBLES_VERIN], fin="cloison").T(Q); r = rentre(c, .10); s = rentre(c, 1.1)
    R, S = _entaille(r, .45), _entaille(s, .45); a, b = len(R) - 9, len(S) - 9                                               # cadre de rive, interrompu par l'ouverture : on garde l'arc, sans les bords de l'entaille
    p = p + extrusion([R[-1]] + R[:a] + (S[:b][::-1] + [S[-1]]), 0, .10, fin="primaire_vert").T(Q)
    for x in (-14.5, 0, 14.5):
        h = 13.6 if x else 15.2
        if x == 0:
            p = p + bloc(rect(1.4, h - 12.2, .1, 0, (h + 12.2) / 2), 0, .7, .06, "cloison").T(Q)
        else:
            p = p + bloc(rect(1.4, 6.0, .1, x * .88, -21.0 + 6.0), 0, .7, .06, "cloison").T(Q)
    for y, x0 in ((12.2, .8), (-10.0, 7.35)):
        for c_ in (-1, 1):
            p = p + bloc(rect(20.8 - x0, 1.2, .1, c_ * (20.8 + x0) / 2, y), 0, .6, .06, "cloison").T(Q)
    # renfort plie autour de l'ouverture du train avant : trois bandes ; il laisse la place aux ferrures des pattes de la jambe et a la semelle du relais de direction
    O = OUV_CLOISON; bf, hf = -16.74, -13.58                                                                                # bas et haut des ferrures A
    for T in ([(O[0][0], -23.35), O[1], O[2], O[3], O[4], (O[4][0], hf)], [(O[6][0], bf), (O[6][0], -21.38)]):
        p = p + extrusion(_cote(T, .62)[::-1] + _cote(T, .02), -.02, .09, fin="primaire_vert").T(Q); M_ = np.array([(*q, 0) for q in _cote(T, .34)]); L = longueur(M_); n = max(2, int(L[-1] / 1.15))
        for i in range(n):
            q = au_long(M_, (i + .5) / n * L[-1])[0]; p = p + rivet(.11).T(Q @ tra(q[0], q[1], .09))
    # caisson d'appui de la semelle du relais de direction, dont la face est a a -74,10
    x, y = KT.RELAIS_P[:2]; e = .10; p = p + bloc(adouci([(x - 1.85 - e, y - .80 - e), (x - .92, y - .80 - e), (x - .92, y + .40), (x + .90 + e, y + .40), (x + .90 + e, y + 1.62 + e), (x - 1.85 - e, y + 1.62 + e)], [.2, .1, .1, .1, .2, .2]), -.02, .745, .05, "cloison").T(Q)
    # passages : presse-etoupes
    for x, y, r_ in CLOISON_TUBES + tuple((*q, .30) for q in PASSAGES_HARNAIS):
        p = p + revolution([(0, r_ + .35), (.08, r_ + .35), (.10, r_ + .28), (.10, r_ + .10), (.38, r_ + .04), (.38, r_ - .10)], 24, "inox").T(Q @ tra(x, y))
    p = p + _tube_de_liaison(Q) + somme([_coupleur().T(Q @ tra(x, y)) for x, y in FLEXIBLES_VERIN])
    P = np.array(r); L = longueur(np.vstack([P, P[:1]])); n = 60
    for i in range(n):
        q, t = au_long(np.vstack([np.c_[P, np.zeros(len(P))], np.r_[P[0], 0][None]]), (i + .5) / n * L[-1]); m = np.array([-t[1], t[0]])
        if not (O[-1][0] - .75 < q[0] < O[0][0] + .75 and q[1] < 0) and not (-10.2 < q[0] < -7.0 and q[1] < 0):
            p = p + rivet(.13).T(Q @ tra(q[0] + m[0] * .5, q[1] + m[1] * .5, .10))
    return p


