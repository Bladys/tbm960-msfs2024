# -*- coding: utf-8 -*-
"""Nouvelles fonctions, premiere partie : conduites d'air en inox et leurs colliers.  Repris tel quel dans pieces_alentour.py par remplace.py."""
import pieces_alentour as _PA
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


def _coque(P, prof, n=32, fin="inox_tube", ang=8.0, lmax=7.0, lg=10.0, relief=None, x0=None):
    """Conduite FERMEE le long de la courbe fine P ; prof : [(abscisse, rayon[, finition a partir d'ici])], abscisse negative = depuis la fin, deux points a la meme abscisse = marche droite.
    Une section de plus tous les ang degres dans les coudes ; relief(d, a) : ecart de rayon a l'abscisse d pour les angles a."""
    P = np.asarray(P, float); L = longueur(P); tot = L[-1]; T = np.gradient(P, L, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; tourne = np.r_[0, np.cumsum(np.degrees(np.arccos(np.clip((T[1:] * T[:-1]).sum(1), -1, 1))))]; C = tourne + 1e-3 * L
    q, f = [], fin
    for e in prof:
        f = e[2] if len(e) > 2 else f; d = e[0] if math.copysign(1, e[0]) > 0 else tot + e[0]; q.append((min(max(d, 0.0), tot), float(e[1]), f))
    R = []
    for (a, ra, fa), (b, rb, _) in zip(q, q[1:]):
        R.append((a, ra, fa)); ca, cb = np.interp([a, b], L, C); k = max(1, math.ceil(max((cb - ca) / ang, (b - a) / lmax) - 1e-3))
        R += [(d, ra + (rb - ra) * (d - a) / max(b - a, 1e-9), fa) for d in np.interp(ca + (cb - ca) * np.arange(1, k) / k, C, L)]
    R.append(q[-1]); m = len(R); a = 2 * math.pi * np.arange(n) / n; V_, F, UV, M = [], [], [], []; t0 = T[0]; x = np.asarray(x0 if x0 is not None else ((0, 1.0, 0) if abs(t0[1]) < .9 else (1.0, 0, 0)), float); u = 2 * math.pi * max(r for _, r, _ in R) * np.arange(n + 1) / n; v = 0.0; bl = 0
    for d, r, _ in R:
        c = np.array([np.interp(d, L, P[:, i]) for i in range(3)]); t = norme([np.interp(d, L, T[:, i]) for i in range(3)]); x = norme(x - (x @ t) * t); y = np.cross(t, x); rr = r + (relief(d, a) if relief else 0 * a); V_.append(c + (rr * np.cos(a))[:, None] * x + (rr * np.sin(a))[:, None] * y)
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
    p = _coque(S(V(4.48, 11.04, 41.9), V(5.37, 11.33, 41.39), V(6.63, 11.14, 40.53), V(8.90, 10.57, 38.03), V(10.15, 10.24, 36.94), V(11.40, 9.91, 35.90), V(12.58, 9.26, 35.37), V(13.36, 8.50, 35.42), C1 - D1 * 2.76), [(0, .675), (-1.10, .675, w), (-.72, .675, i), (-.50, .675), (-.42, .71), (-.38, .82), (-.0, .82)], 32, ang=10)
    p = p + _tour(C1, D1, [(-2.75, .86), (-2.44, .86), (-2.38, .80), (-2.30, .79), (-2.24, .88), (-2.02, .90), (-1.95, .86), (-1.60, .86)], 32)
    # rotule sous la vanne carree : col a deux filets, epaule, coquille a douze plis, levre roulee ; elle penche de 5 degres sur l'axe de la vanne
    p = p + _rotule_haute()
    # tube en U, une soudure au milieu du bras droit
    P = S(_axe_rotule(3.75), V(17.80, 1.72, 34.55), V(18.08, .69, 34.31), V(18.21, -.21, 34.55), V(18.15, -1.0, 35.18), V(17.86, -1.48, 36.45), V(17.35, -.99, 38.10), V(16.73, -.21, 39.89), V(16.80, .23, 41.30), L(0, 0, -8.0))
    p = p + _coque(P, [(0, .69)] + _soudure(7.75, .69) + [(-1.0, .69, w), (-.0, .69)], 32, ang=9.5)
    # rotule devant la vanne horizontale : boule, levre, fourreau, trois levres, anneau clair, tube
    p = p + _tour(C2, Z2, [(-9.02, .66, w), (-8.90, .735), (-8.80, .80, i), (-8.62, .97), (-8.38, 1.12), (-8.10, 1.215), (-7.80, 1.24), (-7.30, 1.235), (-6.92, 1.20), (-6.62, 1.145), (-6.60, 1.175), (-6.54, 1.185), (-6.48, 1.175), (-6.465, 1.13), (-6.52, 1.09)], 32, seuil=50)
    p = p + _tour(C2, Z2, [(-6.60, 1.05), (-6.38, 1.05), (-6.36, 1.09), (-5.30, 1.09), (-5.24, 1.13), (-5.12, 1.13), (-5.09, 1.07), (-5.03, 1.07), (-5.00, 1.12), (-4.90, 1.12), (-4.87, 1.065), (-4.80, 1.065), (-4.77, 1.105), (-4.70, 1.105), (-4.68, 1.06), (-4.66, 1.115), (-4.52, 1.115), (-4.48, 1.06), (-3.35, 1.06, w), (-2.90, 1.06)], 32, seuil=25)
    # bulbe et venturi, depuis la bride de la vanne jusqu'au gros collier en V
    p = p + _tour(C2, Z2, [(.25, 1.08, w), (.40, 1.09), (.62, 1.155, i), (.95, 1.195), (1.35, 1.20), (1.75, 1.15), (2.12, 1.04), (2.48, .895), (2.82, .755), (3.18, .645), (3.60, .585), (4.20, .56), (5.4, .568), (6.40, .62), (7.0, .675), (7.55, .735), (7.95, .78, w), (8.18, .81), (8.24, .98), (8.62, .98)], 32, seuil=60)
    # gros tube : talon a deux marches, soudure, coude vers la cloison, coupelle emboutie
    G = S(L(0, 0, 8.70), L(0, 0, 9.4), V(21.15, 4.85, 59.56), V(21.05, 5.16, 60.70), V(20.36, 5.44, 62.35), V(19.0, 5.56, 63.46), V(17.6, 5.58, 63.86), V(16.6, 5.62, 63.95))
    p = p + _coque(G, [(0, .98), (.72, .98), (.73, 1.03), (.80, 1.03), (.82, .92), (.87, .845), (.94, .81)] + _soudure(1.14, .81, .17) + [(-.80, .81, w), (-.0, .81)], 32, ang=9)
    p = p + _tour(V(16.75, 5.62, 63.92), (-1, 0, -.09), [(-1.20, .72), (-1.15, .80), (-1.05, .84), (-.92, .84), (-.62, 1.16), (-.55, 1.30), (-.48, 1.34), (.06, 1.34), (.16, 1.27), (.22, 1.10), (.42, .84), (.60, .78)], 28)
    p = p + _coque(S(V(16.45, 5.62, 63.95), V(15.85, 5.75, 64.35), V(15.25, 6.05, 65.6), V(15.0, 6.35, 67.4), V(15.0, 6.45, 70.9)), [(0, .76), (-.0, .76)], 20, ang=13)
    # derivation verticale : bague, col dore, puis coude vers la ligne basse
    p = p + _tour(C2, -y, [(1.80, .43), (2.22, .43), (2.30, .56), (2.68, .56)], 24) + _tour(C2 + np.array((-.05, .01, -.09)), -y, [(2.72, .56), (3.06, .56), (3.12, .44, w), (3.30, .43), (3.33, .455), (3.40, .455), (3.43, .43), (3.66, .43), (3.70, .48), (3.92, .48)], 24)
    p = p + _coque(S(L(0, -4.75, 0), V(18.95, -3.18, 50.98), V(19.21, -4.56, 50.86), V(19.88, -5.89, 50.08), V(20.23, -6.83, 49.21), V(20.24, -6.86, 48.26), _bas(47.2), _bas(46.6)), [(0, .50), (.35, .50), (-1.05, .50, w), (-.0, .50)], 24, ang=9)
    # ligne basse, de la rotule a barillet jusqu'a la prise du moteur : 24 cotes jusque derriere le tube en U, 16 au-dela (cache)
    F_ = S(_ligne_basse(6.62), _ligne_basse(7.4), V(19.79, -4.06, 38.62), V(19.28, -3.90, 37.50), V(18.76, -3.64, 36.35), V(18.35, -2.92, 35.41), V(17.96, -1.97, 34.93), V(17.20, -.82, 34.95), V(16.45, .02, 34.62), V(15.41, .62, 34.10), V(14.16, .78, 33.45), V(12.7, .95, 31.2), V(11.75, 1.40, 28.8), V(10.5, 1.90, 27.0), V(9.0, 2.2, 26.2)); k = int(np.argmin(np.linalg.norm(F_ - V(14.6, .76, 33.7), axis=1)))
    p = p + _coque(F_[:k + 1], [(0, .62), (.40, .62), (.44, .52, w), (.72, .50, i), (-.0, .50)], 24, ang=10) + _coque(F_[k - 1:], [(0, .50), (-.0, .50)], 14, ang=15)
    P = S(V(15.0, .70, 33.88), V(14.16, .78, 33.45), V(12.9, .94, 32.2), V(11.9, 1.25, 31.1)); p = p + _coque(P, [(0, .52), (0, .64), (.04, .68), (-.04, .68), (-.0, .64), (-.0, .52)], 16, "gaine_noire", ang=14)
    for t in (.35, float(longueur(P)[-1]) - .35): p = p + _tour(*au_long(P, t), [(-.15, .69), (-.15, .715), (.15, .715), (.15, .69)], 16, "inox_poli") + bloc(rect(.40, .26, .04), 0, .16, .03, "inox_poli", bas=.0).T(repere(au_long(P, t)[0] + np.array((0, .69, 0)), (0, 1, 0)))
    d = norme((1, -.30, -.28)); o = V(9.05, 2.2, 26.2)
    return p + _tour(o, d, [(-.05, 1.0), (.12, 1.0), (.14, .98), (.16, .72), (.7, .64), (.8, .52)], 20) + aux(six_pans(.25, .14, fin="inox"), [polaire(.86, 60 * k) for k in range(6)], .14).T(repere(o, d))


def _axe_rotule(t):
    """Axe de la coquille de la premiere rotule : elle penche de 5 degres sur l'axe de la vanne carree (906 et 874)."""
    return C1 + D1 + norme(D1 * 2.2 + np.array((-.148, -.104, .017))) * (t - 1.0)


def _rotule_haute():
    """Rotule sous la vanne carree : douze plis doux sur la moitie basse de la coquille, levre roulee."""
    P = droite(_axe_rotule(1.20), _axe_rotule(4.36), .1); z = lambda t: t - 1.20
    pli = lambda d, a: -.045 * np.clip(np.cos(12 * a), 0, 1) * float(np.interp(d + 1.20, (2.95, 3.45, 3.90, 4.08, 4.14), (0, .55, 1.0, .8, 0)))
    return _coque(P, [(z(1.20), .80), (z(1.80), .80), (z(1.84), .75), (z(2.20), .745), (z(2.21), .715), (z(2.25), .715), (z(2.26), .80), (z(2.68), .80), (z(2.72), .92), (z(2.80), 1.02), (z(3.00), 1.09), (z(3.25), 1.15), (z(3.50), 1.185), (z(3.75), 1.155), (z(3.95), 1.08), (z(4.12), .93), (z(4.15), .965), (z(4.21), .98), (z(4.30), .97), (z(4.35), .92)], 36, relief=pli)


def _collier_v(p, d, R, l, x, bout=1.6, dec=0.0, h=.21, xb=None, b=None, fin="inox_poli", trous=(), n=8, k=.115, ec=.31):
    """Collier en V [V] (906, 874) : bague a deux flancs, bande plate dont les bouts replies forment quatre petites boucles creuses, vis en T entre les boucles, ecrou long, rondelle, filet couvert de vernis de blocage rose.
    R : rayon de la bande ; x : de l'axe vers la vis ; la vis part vers d ^ x, son bout est a bout pouces du milieu des boucles, lui-meme decale de dec le long de la vis ; trous : trous de la patte basse, en pouces depuis la bague."""
    b = b or .5 * l; bb = .46 * l; e = .045; xb = xb or R + k + .045
    q = revolution([(-l / 2, R - .20), (-l / 2, R - .05), (-l / 2 + .05, R - .035), (-b - .02, R - .012), (b + .02, R - .012), (l / 2 - .05, R - .035), (l / 2, R - .05), (l / 2, R - .20)] if b < .44 * l else [(-l / 2 - .03, R - .20), (-l / 2 - .03, R - .07), (-l / 2, R - .012), (l / 2, R - .012), (l / 2 + .03, R - .07), (l / 2 + .03, R - .20)], 32, fin, ferme=True, seuil=20); u = lambda r, a: np.array((r * math.cos(a), r * math.sin(a)))
    for s in (1, -1):
        c = np.array((xb, dec + s * h)); g = math.hypot(*c); al = math.atan2(c[1], c[0]) + s * math.acos(min((R + e + k - .015) / g, 1.0)); w = u(1, al); m = c - (k - .015) * w; A = np.linspace(s * math.pi, al, 7 + int(abs(s * math.pi - al) > 2.6)); K = [u(R + e, a) for a in A] + [m, m - e * w] + [u(R - .014, a) for a in A[::-1]]
        q = q + extrusion([tuple(v) for v in (K if s < 0 else K[::-1])], -b, b, [], fin); bl = [(-bb * .30, 0), (-bb * .30, k), (-bb, k), (-bb, .55 * k), (-bb + .07, .5 * k), (-bb + .07, 0)]
        q = q + revolution([(-z, r) for z, r in bl], n, fin, seuil=50).T(tra(c[0], c[1], 0)) + revolution(bl[::-1], n, fin, seuil=50).T(tra(c[0], c[1], 0)); tg = norme(m - (R + e) * w)
        for t_ in (trous if s < 0 else ()):
            o = (R + e + .002) * w + t_ * tg; O = repere((*o, 0), (*w, 0), (*tg, 0)); E_ = enveloppe([(-.05, 0, .055), (.05, 0, .055)], 8); q = q + Piece().ajoute([(X, Y, 0) for X, Y in E_], [tuple(range(len(E_)))], [E_], "interieur_noir").T(O)
    y0 = dec + h; f = dec + bout; nu = revolution([(dec - h - .22, 0), (dec - h - .22, .13), (dec - h - .09, .13), (dec - h - .09, .07), (y0 + .11, .07), (y0 + .11, .16), (y0 + .11 + ec, .16), (y0 + .12 + ec, .195), (y0 + .19 + ec, .195), (y0 + .20 + ec, .15), (y0 + .20 + ec, 0)], n + 2, fin, seuil=40)
    nu = nu + revolution([(y0 + .19 + ec, 0), (y0 + .19 + ec, .155), (y0 + .47 + ec, .145), (y0 + .55 + ec, .11), (f - .20, .105), (f - .17, .07)], n, "manchon_rose", seuil=50) + revolution([(f - .22, 0), (f - .22, .072), (f - .03, .068), (f, .05), (f, 0)], n, fin, seuil=40)
    return (q + nu.T(repere((xb, 0, 0), (0, 1, 0)))).T(repere(p, d, x))


def colliers_prelevement():
    """Sept colliers en V, barillet et manchon coulissant de la ligne basse, barillet noir de la branche verticale."""
    Q = _q2(); y = Q[:3, 1]; z = Z2; i, w = "inox_tube", "inox_soudure"; d = norme(_bas(37.4) - _bas(47.2)); o = _ligne_basse(0)
    p = _collier_v(C1 - D1 * 2.76, -D1, 1.05, .78, (.23, .24, .94), 1.25, dec=.10, b=.26) + _collier_v(_axe_rotule(1.49), -D1, 1.0, .68, (.37, .34, .86), 1.35, dec=.0, b=.24)
    p = p + _collier_v(C2 + z * -5.84, z, 1.17, 1.12, (.10, .95, .28), 1.45, dec=.26, h=.20, b=.33) + _collier_v(C2 + z * 8.80, -z, 1.18, .94, (.94, .21, .28), 2.04, dec=-.42, h=.20, trous=(.14, .36, .56), n=10, ec=.52)
    p = p + _tour(C2, z, [(9.20, .98), (9.20, 1.13), (9.23, 1.15), (9.38, 1.15), (9.41, 1.13), (9.41, .98)], 32, "inox_poli")
    # branche verticale : collier en V, barillet de metal bruni a bande noire, levre claire
    p = p + _collier_v(C2 - y * 2.71, -y, .86, .84, (1, 0, 0), 1.50, dec=-.16, h=.24, b=.20, k=.14)
    p = p + _tour(C2, -y, [(3.80, .74), (3.81, .78), (3.85, .80, "acier_sombre"), (4.20, .84), (4.60, .865, "noir_satin"), (4.74, .86), (4.92, .77), (5.02, .70), (5.04, .60), (5.04, .57, i), (5.13, .565), (5.15, .55), (5.15, .50)], 32, i)
    # ligne basse : manchon coulissant a deux bourrelets, collier, barillet a deux gorges, collier
    p = p + _tour(o, d, [(-.10, .51), (-.04, .58), (.02, .605), (.08, .605), (.12, .58), (.96, .585), (1.0, .605), (1.05, .605), (1.08, .585), (1.09, .53), (1.16, .53), (1.17, .565), (1.70, .57, w), (1.84, .575), (1.88, .62), (2.34, .62)], 32, i)
    p = p + _collier_v(o + d * 2.50, d, .70, .98, (1, 0, 0), 1.63, dec=-.45, h=.19, xb=.90) + _tour(o, d, [(2.42, .62), (2.86, .62, w), (2.95, .74), (3.76, .83), (3.79, .82), (3.80, .80, i), (3.84, .80), (3.85, .86), (3.89, .875), (4.78, .875), (4.81, .865), (4.82, .83), (4.87, .83), (4.88, .865), (5.05, .86), (5.24, .80, w), (5.36, .70), (5.48, .61), (6.02, .59), (6.08, .62), (6.56, .62)], 32, i)
    return p + _collier_v(o + d * 6.64, d, .70, .98, (1, 0, 0), 1.63, dec=-.55, h=.24, xb=.90)
# <<< fin
