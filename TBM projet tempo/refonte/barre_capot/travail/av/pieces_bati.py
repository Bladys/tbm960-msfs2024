# -*- coding: utf-8 -*-
"""Bati-moteur du TBM 960 : arceau, bras, noeuds arriere (la barre du capot s'accroche dans leur bouche), rubans et colliers portes par les bras.
Mis a part de pieces_alentour.py le 25/12/2026 pour que la barre du capot et les tuyaux puissent etre refaits en meme temps. Memes releves : video de visite avant vol et PIM."""
import math
import numpy as np
from geo import *
from formes import *
import cotes_moteur as K

BLANC = "peinture_blanche"
S_ARCEAU = 35.25                                   # [V] plan de l'arceau du bati : 34,6 a 35,3 sur 865, 872, 877 et 906 ; il laisse passer le tube inox du haut
R_ARCEAU = 12.2
R_TUBE = .68; R_BRAS = .64; R_TRESSE = .25         # tubes du bati : arceau, bras ; [V] grosse tresse verte couchee dessus : 0,45 a 0,55 in de diametre (865, 872)
E_FIXATION = sum(K.E_ANNEAU) / 2                   # milieu de l'anneau de fixation du moteur : les silentblocs suivent le moteur


def V(x, y, s):
    return np.array(ps(x, y, s))


def droite(a, b, pas=9.0):
    a, b = np.array(a, float), np.array(b, float); n = max(1, math.ceil(np.linalg.norm(b - a) / pas))
    return np.array([a + (b - a) * i / n for i in range(n + 1)])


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
            V(18.95, 10.98, 64.2), V(17.95, 11.18, 64.75), V(16.75, 11.45, 65.0), V(15.6, 11.95, 65.3), V(15.15, 12.10, 65.45)]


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
