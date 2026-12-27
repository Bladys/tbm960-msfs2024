# -*- coding: utf-8 -*-
"""Nouvelles fonctions, premiere partie : conduites d'air en inox et leurs colliers.  Repris tel quel dans pieces_alentour.py par remplace.py."""
import pieces_alentour as _PA
_PA.C1 = _PA.V(15.59, 5.36, 35.41); _PA.D1 = _PA.norme((.36, -.862, .356)); _PA.N1 = _PA.norme((.666, -.006, -.746)); _PA.X1 = _PA.norme((.389, -.851, .354))
_PA.C2 = _PA.V(18.41, 2.42, 49.67); _PA.Z2 = _PA.norme((.2735, .2360, -.9325)); _PA.X2 = _PA.norme((-.97, -.03, -.24))
globals().update({k: v for k, v in vars(_PA).items() if not k.startswith("__")})


# >>> debut
# ================================================================== circuit de prelevement d'air (cote gauche)
# Refait le 25/12/2026.  Abscisses et rayons releves sur les vues 906, 874 et 877 redressees le long de chaque axe, puis cercles poses sur l'image : rotules, colliers, barillet et manchon coulissant a 0,1 in pres [V].
def _bas(s):
    """Axe de la ligne basse entre le premier collier et le manchon noir."""
    a, b = V(19.78, -3.45, 37.4), V(20.2, -6.60, 47.2); return a + (b - a) * (s - 37.4) / 9.8


def _ligne_basse(t):
    """Point de la ligne basse a la distance t (pouces) du depart du manchon coulissant, vers l'avant."""
    a, b = _bas(47.2), _bas(37.4); return a + norme(b - a) * t


def _coque(P, prof, n=32, fin="inox_tube", ang=8.0, lmax=7.0, lg=10.0, relief=None, x0=None, vers=None, tours=None):
    """Conduite FERMEE le long de la courbe fine P ; prof : [(abscisse, rayon[, finition a partir d'ici])], abscisse negative = depuis la fin, deux points a la meme abscisse = marche droite.
    Une section de plus tous les ang degres dans les coudes ; relief(d, a, U) : ecart de rayon a l'abscisse d pour les angles a (directions U). vers : direction de l'angle 0 (l'oeil) ; tours : angles des cotes, serres du cote de l'oeil."""
    P = np.asarray(P, float); L = longueur(P); tot = L[-1]; T = np.gradient(P, L, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; tourne = np.r_[0, np.cumsum(np.degrees(np.arccos(np.clip((T[1:] * T[:-1]).sum(1), -1, 1))))]; C = tourne + 1e-3 * L
    q, f = [], fin
    for e in prof:
        f = e[2] if len(e) > 2 else f; d = e[0] if math.copysign(1, e[0]) > 0 else tot + e[0]; q.append((min(max(d, 0.0), tot), float(e[1]), f))
    R = []
    for (a, ra, fa), (b, rb, _) in zip(q, q[1:]):
        R.append((a, ra, fa)); ca, cb = np.interp([a, b], L, C); k = max(1, math.ceil(max((cb - ca) / ang, (b - a) / lmax) - 1e-3))
        R += [(d, ra + (rb - ra) * (d - a) / max(b - a, 1e-9), fa) for d in np.interp(ca + (cb - ca) * np.arange(1, k) / k, C, L)]
    R.append(q[-1]); m = len(R); a = 2 * math.pi * np.arange(n) / n if tours is None else np.asarray(tours, float); n = len(a); V_, F, UV, M = [], [], [], []; t0 = T[0]; x = np.asarray(x0 if x0 is not None else ((0, 1.0, 0) if abs(t0[1]) < .9 else (1.0, 0, 0)), float); u = 2 * math.pi * max(r for _, r, _ in R) * np.r_[a, a[0] + 2 * math.pi] / (2 * math.pi); v = 0.0; bl = 0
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
    q.append((prof[-1][0], 0.0)); return revolution(q, n, fin, fins=fins, seuil=seuil).T(repere(p, d, x))


def _soudure(d, r, l=.20, h=.016, fin="inox_tube"):
    """Soudure orbitale : petit cordon bombe, teinte doree sur l de part et d'autre ; a inserer dans un profil."""
    return [(d - l, r, "inox_soudure"), (d - .035, r), (d, r + h), (d + .035, r), (d + l, r, fin)]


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


def _rotule_haute():
    """Rotule sous la vanne carree : col a deux filets, epaule, coquille a huit plis doux sur sa moitie basse, levre roulee."""
    P = droite(C1 + D1 * 1.10, C1 + D1 * 4.17, .1); z = lambda t: t - 1.10
    pli = lambda d, a, _: -.060 * np.clip(np.cos(8 * a), 0, 1) ** 1.5 * float(np.interp(d + 1.10, (2.95, 3.40, 3.72, 3.90, 3.95), (0, .55, 1.0, .75, 0)))
    return _coque(P, [(z(1.10), .80), (z(1.46), .80), (z(1.49), .77), (z(1.97), .765), (z(1.98), .735), (z(2.02), .735), (z(2.03), .78), (z(2.41), .78), (z(2.42), .755), (z(2.46), .76), (z(2.48), .93), (z(2.56), 1.04), (z(2.75), 1.11), (z(3.00), 1.155), (z(3.25), 1.185), (z(3.50), 1.16), (z(3.72), 1.08), (z(3.91), .955), (z(3.94), .92), (z(3.96), .965), (z(4.02), .985), (z(4.12), .98), (z(4.17), .94)], 32, relief=pli)


def _collier_v(p, d, R, l, x, bout=1.6, dec=0.0, h=.21, xb=None, b=None, fin="inox_poli", trous=(), n=8, k=.115, ec=.31, jeu=.11):
    """Collier en V [V] (906, 874) : bague a deux flancs, bande plate dont les bouts replies forment quatre petites boucles creuses, vis en T entre les boucles, ecrou long, rondelle, filet couvert de vernis de blocage rose.
    R : rayon de la bande ; x : de l'axe vers la vis ; la vis part vers d ^ x, son bout est a bout pouces du milieu des boucles, lui-meme decale de dec le long de la vis ; ec : longueur de l'ecrou, jeu : tige nue avant lui ; trous : trous de la patte basse, en pouces depuis la bague."""
    b = b or .5 * l; bb = .46 * l; e = .045; xb = xb or R + k + .045
    q = revolution([(-l / 2, R - .20), (-l / 2, R - .05), (-l / 2 + .05, R - .035), (-b - .02, R - .012), (b + .02, R - .012), (l / 2 - .05, R - .035), (l / 2, R - .05), (l / 2, R - .20)] if b < .44 * l else [(-l / 2 - .03, R - .20), (-l / 2 - .03, R - .07), (-l / 2, R - .012), (l / 2, R - .012), (l / 2 + .03, R - .07), (l / 2 + .03, R - .20)], 32, fin, ferme=True, seuil=20); u = lambda r, a: np.array((r * math.cos(a), r * math.sin(a)))
    for s in (1, -1):
        c = np.array((xb, dec + s * h)); g = math.hypot(*c); al = math.atan2(c[1], c[0]) + s * math.acos(min((R + e + k - .015) / g, 1.0)); w = u(1, al); m = c - (k - .015) * w; A = np.linspace(s * math.pi, al, 7 + int(abs(s * math.pi - al) > 2.6)); K = [u(R + e, a) for a in A] + [m, m - e * w] + [u(R - .014, a) for a in A[::-1]]
        q = q + extrusion([tuple(v) for v in (K if s < 0 else K[::-1])], -b, b, [], fin); bl = [(-bb * .30, 0), (-bb * .30, k), (-bb, k), (-bb, .55 * k), (-bb + .07, .5 * k), (-bb + .07, 0)]
        q = q + revolution([(-z, r) for z, r in bl], n, fin, seuil=50).T(tra(c[0], c[1], 0)) + revolution(bl[::-1], n, fin, seuil=50).T(tra(c[0], c[1], 0)); tg = norme(m - (R + e) * w)
        for t_ in (trous if s < 0 else ()):
            o = (R + e + .002) * w + t_ * tg; O = repere((*o, 0), (*w, 0), (*tg, 0)); E_ = enveloppe([(-.05, 0, .055), (.05, 0, .055)], 8); q = q + Piece().ajoute([(X, Y, 0) for X, Y in E_], [tuple(range(len(E_)))], [E_], "interieur_noir").T(O)
    y0 = dec + h + jeu; f = dec + bout; nu = revolution([(dec - h - .22, 0), (dec - h - .22, .13), (dec - h - .09, .13), (dec - h - .09, .07), (y0, .07), (y0, .16), (y0 + ec, .16), (y0 + .01 + ec, .195), (y0 + .08 + ec, .195), (y0 + .09 + ec, .15), (y0 + .09 + ec, 0)], n + 2, fin, seuil=40); v = y0 + ec + .08; m = max(v + .06, min(v + .28, f - .36))
    nu = nu + revolution([(v, 0), (v, .155), (m, .145), (m + .08, .11), (max(f - .20, m + .10), .105), (max(f - .17, m + .12), .07)], n, "vernis_rose", seuil=50) + revolution([(f - .22, 0), (f - .22, .072), (f - .03, .068), (f, .05), (f, 0)], n, fin, seuil=40)
    return (q + nu.T(repere((xb, 0, 0), (0, 1, 0)))).T(repere(p, d, x))


def colliers_prelevement():
    """Sept colliers en V, barillet et manchon coulissant de la ligne basse, barillet noir de la branche verticale."""
    Q = _q2(); y = Q[:3, 1]; z = Z2; i, w = "inox_tube", "inox_soudure"; d = norme(_bas(37.4) - _bas(47.2)); o = _ligne_basse(0)
    p = _collier_v(C1 - D1 * 2.87, D1, 1.04, .75, (.88, .44, .17), 1.90, dec=.02, b=.26, ec=.24, jeu=.80) + _collier_v(C1 + D1 * 1.16, D1, 1.0, .68, (.93, .37, -.05), 1.40, dec=.00, b=.24, ec=.24, jeu=.50)
    p = p + _collier_v(C2 + z * -6.37, z, 1.18, 1.28, (.03, .97, .25), 1.42, dec=.31, h=.20, b=.36) + _collier_v(C2 + z * 9.28, -z, 1.19, .94, (.94, .14, .31), 2.02, dec=-.345, h=.205, trous=(.14, .36, .56), n=10, ec=.52)
    p = p + _tour(C2, z, [(9.69, .99), (9.69, 1.14), (9.72, 1.16), (9.88, 1.16), (9.91, 1.14), (9.91, .99)], 32, "inox_poli")
    # branche verticale : collier en V, barillet de metal bruni a bande noire, levre claire
    p = p + _collier_v(C2 - y * 2.775, -y, .88, .83, (.95, 0, -.30), 1.36, dec=.18, h=.245, b=.20, k=.14)
    p = p + _tour(C2, -y, [(3.88, .74), (3.89, .79), (3.93, .81, "acier_sombre"), (4.28, .84), (4.70, .855, "noir_satin"), (4.84, .85), (5.02, .76), (5.12, .69), (5.14, .60), (5.14, .57, i), (5.24, .565), (5.27, .55), (5.27, .50)], 32, i)
    # ligne basse : manchon coulissant a deux bourrelets, collier, barillet a deux gorges, collier
    p = p + _tour(o, d, [(.18, .51), (.24, .58), (.30, .605), (.36, .605), (.40, .58), (.96, .585), (1.0, .605), (1.05, .605), (1.08, .585), (1.09, .53), (1.16, .53), (1.17, .565), (1.70, .57, w), (1.84, .575), (1.88, .62), (2.34, .62)], 32, i)
    p = p + _collier_v(o + d * 2.50, d, .70, .98, (1, 0, 0), 1.63, dec=-.45, h=.19, xb=.90) + _tour(o, d, [(2.42, .62), (2.86, .62, w), (2.95, .74), (3.76, .83), (3.79, .82), (3.80, .80, i), (3.84, .80), (3.85, .86), (3.89, .875), (4.78, .875), (4.81, .865), (4.82, .83), (4.87, .83), (4.88, .865), (5.05, .86), (5.24, .80, w), (5.36, .70), (5.48, .61), (6.02, .59), (6.08, .62), (6.56, .62)], 32, i)
    return p + _collier_v(o + d * 6.64, d, .70, .98, (1, 0, 0), 1.63, dec=-.55, h=.24, xb=.90)
# <<< fin
