# -*- coding: utf-8 -*-
"""Brouillon 3 : gaines rouges, gaines annelees, raccords et colliers, levre creme, ressort."""
import sys; sys.dont_write_bytecode = True
from atelier import *
import neuf1 as _N1, neuf2 as _N2
globals().update({k: v for k, v in vars(_N2).items() if not k.startswith("__")}); _PA = _N1._PA
# >>> debut
def _anneau(prof, n=24, fin="inox", seuil=35, fins=None):
    """Bague FERMEE : contour (z, rayon) boucle sur lui-meme, tourne autour de Z."""
    return revolution(prof, n, fin, ferme=True, seuil=seuil, fins=fins)


def _embase(q, d, r_, f="inox", vis="visserie"):
    """Collerette vissee qui recoit une gaine, axe d : bague fermee, bec a bourrelet sous la gaine, six vis ; vis=None : sans vis, pour les bouts que personne ne voit."""
    p = _anneau([(-.03, r_ - .10), (-.03, r_ + .50), (.09, r_ + .50), (.11, r_ + .48), (.12, r_ + .08), (.17, r_ + .04), (.60, r_ + .04), (.62, r_ - .10)] if vis else [(-.03, r_ - .10), (-.03, r_ + .42), (.10, r_ + .42), (.12, r_ + .04), (.60, r_ + .04), (.62, r_ - .10)], 20 if vis else 16, f)
    return (p + aux(six_pans(.22, .10, fin=vis), [polaire(r_ + .31, 60 * i + 30) for i in range(6)], .10) if vis else p).T(repere(q, d))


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


def _silicone(pts, r, n=24, fin="silicone_gaine", plis=None, ang=9.0, lmax=3.0, gonfle=.03, coupe=None):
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
    pb = max(1, int(9.0 / pas)); idx = lambda i, j: i * n + j if j < n else (i + 3) * n + j - n                             # la derniere colonne rejoint la premiere un pas plus loin
    for i in range(N_ - 1):
        b = i // (3 * pb); w = lambda i_, j_: pas * (i_ // 3 + f_[i_ % 3] + j_ / n) - b * pb * pas
        for j in range(n):
            q = (idx(i, j), idx(i, j + 1), idx(i + 1, j + 1), idx(i + 1, j))
            if max(q) < len(V_): F.append(q); UV.append([(per * j / n + 100 * b, w(i, j)), (per * (j + 1) / n + 100 * b, w(i, j + 1)), (per * (j + 1) / n + 100 * b, w(i + 1, j + 1)), (per * j / n + 100 * b, w(i + 1, j))]); m.append(crete if i % 3 == 0 else fin)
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
                      V(14.15, -3.0, 38.7), V(14.75, -.9, 41.9), V(14.95, 2.2, 44.2), V(14.95, 5.0, 46.0), V(14.70, 6.55, 47.8), V(13.75, 7.5, 49.2), V(11.9, 8.25, 49.9), V(9.8, 9.05, 50.55), V(8.15, 9.72, 51.65), V(7.55, 10.18, 52.7), V(7.66, 10.45, 53.2), V(7.90, 10.58, 53.85)], R, 26, plis=(80, 999), coupe=(V(14.72, -.95, 41.75), 16)); r_ = r_ + q; L = float(longueur(P)[-1]); at = lambda d: au_long(P, d)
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
    g = g + _annelee(X[longueur(X) < a_ - 2.0], .82, .32, .085, (1, .25, 0), zones=((.7, 9.5), (15.0, 22.5), (0, 999, 0)), cotes=(14, 4)) + _embase(X[0] + f_ * .10, -f_, .82, "noir_satin", "noir_satin") + _collier_vis(*au_long(X, .40), .82, .32, (.7, .7, 0), "noir_satin", pres=False)
    g = g + _coque(X[longueur(X) > a_ - 2.25], [(0, .76), (0, .86), (.03, .89), (.50, .89), (.62, .91), (1.55, .93), (-.02, .93), (-.0, .90)], 26, "gaine_noire", ang=10) + _collier_vis(*au_long(X, a_ - .35), .93, .32, (.8, .5, 0))
    c = adouci([(14.95, .75), (20.02, .75), (19.95, 2.0), (19.78, 3.1), (19.42, 4.35), (14.95, 4.35)], [.5, .08, .5, .5, .08, .5]); E_ = repere(X[0] + f_ * .12, (0, 0, 1), (1, 0, 0)); e_ = E_[:3, 3]      # [E] cloison noire du capot avant ou la gaine disparait (873) : tole composite entre la levre du plenum et la peau
    g = g + bloc([(x - e_[0], y - e_[1]) for x, y in c], -.09, -.01, .02, "composite_noir", bas=.02).T(E_) + aux(_vis_b(.11, "noir_satin"), [(19.55 - e_[0], 1.2 - e_[1]), (19.5 - e_[0], 2.5 - e_[1]), (19.15 - e_[0], 3.9 - e_[1])], -.01).T(E_)
    # grosse gaine annelee grise : ventilation du caisson ; elle remonte derriere la jambe verte et coiffe la premiere bouche ; ondes vraies la ou le regard passe
    B = [V(16.55, -13.05, 27.35), V(15.4, -13.4, 29.3), V(14.4, -13.7, 34.0), V(14.2, -13.7, 40.0), V(14.6, -13.5, 46.0), V(15.7, -13.3, 49.4), V(17.4, -12.7, 51.4), V(19.0, -11.3, 52.35), V(19.75, -9.3, 52.85), V(19.80, -7.0, 53.45), V(19.72, -5.15, 54.20), V(19.70, -4.25, 54.68), V(19.70, -3.60, 55.18), V(19.70, -3.28, 55.70)]; X = souple(B, .2); lb = float(longueur(X)[-1])
    g = g + _annelee(X, .86, .29, .075, (1, .1, .35), zones=((lb - 8.2, lb - .65, 2), (lb - 13, 999, 0)), cotes=(12, 4)) + _embase(V(16.82, -13.0, 27.2), (-.95, -.1, -.3), .82, "alu_brut", None) + _collier_vis(*au_long(X, lb - .30), .86, .30, (.9, .5, 0))
    # gaine basse a fil blanc : bec d'aluminium sur le cadre avant, manchon lisse, passage cote moteur de la jambe verte et par-dessus le tirant dore, deuxieme bouche du caisson [V] entre s 38 et 53 (874, 877, 906) ; les deux bouts sont [E]
    Y = _platine_avant(); C = [_l(Y, -4.1, 4.95, .22), _l(Y, -4.1, 4.95, 1.2), V(16.85, -7.85, 36.6), V(16.9, -7.74, 38.8), V(16.98, -7.50, 41.0), V(17.05, -7.22, 43.0), V(17.10, -6.95, 44.2), V(17.05, -6.60, 45.6), V(16.90, -6.25, 47.0), V(16.62, -5.98, 48.6), V(16.32, -5.80, 50.3), V(16.15, -5.45, 52.0), V(16.42, -4.86, 53.3), V(17.15, -4.44, 54.25), V(17.95, -4.40, 54.95), V(18.25, -4.45, 55.60)]; X = souple(C, .15); L = longueur(X); lc = float(L[-1]); d = _pres(X, V(17.09, -7.02, 43.9))
    g = g + _spirale(X[(L > d - .15) & (L < lc - .05)], .575, .34, .035, 18) + _coque(X[L < d + .2], [(.0, .30), (.0, .33), (d - 1.75, .335), (d - 1.55, .40), (d - .45, .59), (d - .35, .625), (d + .10, .635), (d + .12, .60), (d + .12, .50)], 20, "gaine_noire", ang=11)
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
    q, P = _silicone([V(-6.2, -8.6, 70.9), V(-6.0, -8.6, 66.5), V(-4.4, -7.9, 63.8), V(-4.0, -7.75, 62.4)], .46, 18, ang=14); r_ = r_ + q; n_ = n_ + _collier_vis(*au_long(P, float(longueur(P)[-1]) - .35), .46, .30, (-.7, .7, 0), n=16, pres=False)
    (u1, _), (u2, _) = raccords_radiateur(); q, P1 = _silicone([np.array(pe(4.58, -8.8, 64.25)), V(4.45, -10.5, 63.9), V(5.3, -12.2, 62.6), V(7.4, -13.3, 60.6), V(9.7, -14.0, 58.0), V(11.2, -15.3, 55.6), V(12.35, -16.95, 53.7), u1], .52, 18, ang=13); r_ = r_ + q
    q, P2 = _silicone([V(-.6, -8.45, 59.6), V(-.55, -8.95, 59.68), V(.6, -10.15, 60.5), V(2.1, -11.4, 60.4), V(3.8, -12.4, 59.6), V(6.6, -13.4, 57.7), V(9.2, -14.1, 55.6), V(11.1, -15.3, 53.5), V(12.35, -16.95, 52.0), u2], .52, 18, ang=13); r_ = r_ + q
    r_ = r_ + _embase(V(-.6, -8.10, 59.6), (0, -1, 0), .46, "alu_brut", None)                                                     # bossage du retour d'huile sous le boitier d'accessoires [E]
    for P in (P1, P2):
        l_ = float(longueur(P)[-1])
        for d in (.42, l_ - .42): n_ = n_ + _collier_vis(*au_long(P, d), .52, .32, (.8, .5, .2), n=16, pres=False)
    for x in (6.4, 9.6):                                                                                                   # colliers doubles entre les deux tuyaux
        (a, t1), (b, t2) = (au_long(X, float(np.interp(x, np.maximum.accumulate(X[:, 0]), longueur(X)))) for X in (P1, P2)); e_ = float(np.linalg.norm(b - a)) / 2 - .58
        n_ = n_ + _collier_ferme(a, t1, .52, b - a, acier=None, l=.5, lp=max(.30, e_), ep=.10, vis=False, n=12) + _collier_ferme(b, t2, .52, a - b, acier=None, l=.5, lp=max(.30, e_), ep=.10, vis=False, n=12) + _ecrou_f(.15, tige_=.08).T(repere((a + b) / 2, np.cross(t1, b - a)))
    return r_, n_
# <<< fin
if __name__ == "__main__":
    for q, m in zip(gaines_avant() + gaines_fluides(), ("rouge", "annelee", "liens", "fluides", "liens")): print(m, compte(q))
