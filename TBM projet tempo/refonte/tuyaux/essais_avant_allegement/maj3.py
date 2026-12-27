f = "H:/TBM 980/TBM 960/TBM projet tempo/refonte/tuyaux/essais/neuf1.py"; t = open(f, encoding="utf-8").read()
def r(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:90]); t = t.replace(a, b)
# tubes
r("[(-3.19, .82), (-2.80, .82), (-2.72, .77), (-2.30, .77), (-2.18, .84), (-1.9, .84)], 32)", "[(-2.75, .86), (-2.44, .86), (-2.38, .80), (-2.30, .79), (-2.24, .88), (-2.02, .90), (-1.95, .86), (-1.60, .86)], 32)")
r("V(13.36, 8.50, 35.42), C1 - D1 * 3.20)", "V(13.36, 8.50, 35.42), C1 - D1 * 2.76)")
r("P = S(_axe_rotule(3.55), V(17.80, 1.72, 34.55)", "P = S(_axe_rotule(3.75), V(17.80, 1.72, 34.55)")
r("+ _soudure(8.0, .69) +", "+ _soudure(7.75, .69) +")
i = t.index("    # rotule devant la vanne horizontale"); j = t.index("    # bulbe et venturi, depuis")
t = t[:i] + '''    # rotule devant la vanne horizontale : boule, levre, fourreau, trois levres, anneau clair, tube
    p = p + _tour(C2, Z2, [(-9.02, .66, w), (-8.90, .735), (-8.80, .80, i), (-8.62, .97), (-8.38, 1.12), (-8.10, 1.215), (-7.80, 1.24), (-7.30, 1.235), (-6.92, 1.20), (-6.62, 1.145), (-6.60, 1.175), (-6.54, 1.185), (-6.48, 1.175), (-6.465, 1.13), (-6.52, 1.09)], 32, seuil=50)
    p = p + _tour(C2, Z2, [(-6.60, 1.05), (-6.38, 1.05), (-6.36, 1.09), (-5.30, 1.09), (-5.24, 1.13), (-5.12, 1.13), (-5.09, 1.07), (-5.03, 1.07), (-5.00, 1.12), (-4.90, 1.12), (-4.87, 1.065), (-4.80, 1.065), (-4.77, 1.105), (-4.70, 1.105), (-4.68, 1.06), (-4.66, 1.115), (-4.52, 1.115), (-4.48, 1.06), (-3.35, 1.06, w), (-2.90, 1.06)], 32, seuil=25)
''' + t[j:]
r("[(0, .98), (.74, .98), (.76, 1.085), (.86, 1.085), (.89, .99), (.98, .93), (1.16, .855), (1.36, .80), (1.60, .785)] + _soudure(1.95, .785) + [(-.80, .785, w), (-.0, .785)], 32, ang=9)",
  "[(0, .98), (.72, .98), (.73, 1.03), (.80, 1.03), (.82, .92), (.87, .845), (.94, .81)] + _soudure(1.14, .81, .17) + [(-.80, .81, w), (-.0, .81)], 32, ang=9)")
r("[(1.80, .42), (1.90, .445), (2.18, .445), (2.24, .55), (2.62, .55)], 24) + _tour(C2, -y, [(2.66, .55), (3.02, .55), (3.06, .44, w), (3.42, .43), (3.45, .455), (3.52, .455), (3.55, .43), (3.70, .43), (3.73, .47), (3.95, .47)], 24)",
  "[(1.80, .43), (2.22, .43), (2.30, .56), (2.68, .56)], 24) + _tour(C2, -y, [(2.72, .56), (3.06, .56), (3.12, .46, w), (3.30, .45), (3.33, .47), (3.40, .47), (3.43, .45), (3.66, .45), (3.70, .49), (3.92, .49)], 24)")
r("F_ = S(_ligne_basse(6.55), _ligne_basse(7.4),", "F_ = S(_ligne_basse(6.62), _ligne_basse(7.4),")
r("[(0, .66), (.36, .66), (.40, .52, w), (.72, .50, i), (-.0, .50)], 24, ang=10)", "[(0, .62), (.40, .62), (.44, .52, w), (.72, .50, i), (-.0, .50)], 24, ang=10)")
i = t.index("def _rotule_haute():"); j = t.index("def _collier_v(")
t = t[:i] + '''def _rotule_haute():
    """Rotule sous la vanne carree : douze plis doux sur la moitie basse de la coquille, levre roulee."""
    P = droite(_axe_rotule(1.20), _axe_rotule(4.36), .1); z = lambda t: t - 1.20
    pli = lambda d, a: -.045 * np.clip(np.cos(12 * a), 0, 1) * float(np.interp(d + 1.20, (2.95, 3.45, 3.90, 4.08, 4.14), (0, .55, 1.0, .8, 0)))
    return _coque(P, [(z(1.20), .80), (z(1.80), .80), (z(1.84), .75), (z(2.20), .745), (z(2.21), .715), (z(2.25), .715), (z(2.26), .80), (z(2.68), .80), (z(2.72), .92), (z(2.80), 1.02), (z(3.00), 1.09), (z(3.25), 1.15), (z(3.50), 1.185), (z(3.75), 1.155), (z(3.95), 1.08), (z(4.12), .93), (z(4.15), .965), (z(4.21), .98), (z(4.30), .97), (z(4.35), .92)], 36, relief=pli)


def _collier_v(p, d, R, l, x, bout=1.6, dec=0.0, h=.21, xb=None, b=None, fin="inox_poli", trous=(), n=8):
    """Collier en V [V] (906, 874) : bague a deux flancs, bande plate dont les bouts replies forment quatre petites boucles creuses, vis en T entre les boucles, ecrou long, rondelle, filet couvert de vernis de blocage rose.
    R : rayon de la bande ; x : de l'axe vers la vis ; la vis part vers d ^ x, son bout est a bout pouces du milieu des boucles, lui-meme decale de dec le long de la vis ; trous : trous de la patte basse, en pouces depuis la bague."""
    b = b or .5 * l; e = .045; k = .105; xb = xb or R + .15
    q = revolution([(-l / 2, R - .20), (-l / 2, R - .05), (-l / 2 + .05, R - .035), (-b - .02, R - .012), (b + .02, R - .012), (l / 2 - .05, R - .035), (l / 2, R - .05), (l / 2, R - .20)] if b < .44 * l else [(-l / 2 - .03, R - .20), (-l / 2 - .03, R - .07), (-l / 2, R - .012), (l / 2, R - .012), (l / 2 + .03, R - .07), (l / 2 + .03, R - .20)], 32, fin, ferme=True, seuil=20); u = lambda r, a: np.array((r * math.cos(a), r * math.sin(a)))
    for s in (1, -1):
        c = np.array((xb, dec + s * h)); g = math.hypot(*c); al = math.atan2(c[1], c[0]) + s * math.acos(min((R + e + k - .015) / g, 1.0)); w = u(1, al); m = c - (k - .015) * w; A = np.linspace(s * math.pi, al, 7 + int(abs(s * math.pi - al) > 2.6)); K = [u(R + e, a) for a in A] + [m, m - e * w] + [u(R - .014, a) for a in A[::-1]]
        q = q + extrusion([tuple(v) for v in (K if s < 0 else K[::-1])], -b, b, [], fin); bl = [(-b * .34, 0), (-b * .34, k), (-b, k), (-b, .062), (-b + .07, .055), (-b + .07, 0)]
        q = q + revolution([(-z, r) for z, r in bl], n, fin, seuil=50).T(tra(c[0], c[1], 0)) + revolution(bl[::-1], n, fin, seuil=50).T(tra(c[0], c[1], 0)); tg = norme(m - (R + e) * w)
        for t_ in (trous if s < 0 else ()):
            o = (R + e + .002) * w + t_ * tg; O = repere((*o, 0), (*w, 0), (*tg, 0)); E_ = enveloppe([(-.05, 0, .055), (.05, 0, .055)], 8); q = q + Piece().ajoute([(X, Y, 0) for X, Y in E_], [tuple(range(len(E_)))], [E_], "interieur_noir").T(O)
    y0 = dec + h; f = dec + bout; nu = revolution([(dec - h - .22, 0), (dec - h - .22, .13), (dec - h - .09, .13), (dec - h - .09, .07), (y0 + .11, .07), (y0 + .11, .16), (y0 + .42, .16), (y0 + .43, .195), (y0 + .50, .195), (y0 + .51, .15), (y0 + .51, 0)], n + 2, fin, seuil=40)
    nu = nu + revolution([(y0 + .50, 0), (y0 + .50, .155), (y0 + .78, .145), (y0 + .86, .11), (f - .20, .105), (f - .17, .07)], n, "manchon_rose", seuil=50) + revolution([(f - .22, 0), (f - .22, .072), (f - .03, .068), (f, .05), (f, 0)], n, fin, seuil=40)
    return (q + nu.T(repere((xb, 0, 0), (0, 1, 0)))).T(repere(p, d, x))


def colliers_prelevement():
    """Sept colliers en V, barillet et manchon coulissant de la ligne basse, barillet noir de la branche verticale."""
    Q = _q2(); y = Q[:3, 1]; z = Z2; i, w = "inox_tube", "inox_soudure"; d = norme(_bas(37.4) - _bas(47.2)); o = _ligne_basse(0)
    p = _collier_v(C1 - D1 * 2.76, -D1, 1.05, .78, (.23, .24, .94), 1.25, dec=.10, b=.26) + _collier_v(_axe_rotule(1.49), -D1, 1.0, .68, (.37, .34, .86), 1.35, dec=.0, b=.24)
    p = p + _collier_v(C2 + z * -5.84, z, 1.17, 1.12, (.09, .96, .27), 1.38, dec=.12, h=.20, b=.33) + _collier_v(C2 + z * 8.70, -z, 1.20, 1.04, (.94, .21, .28), 2.04, dec=-.42, h=.20, trous=(.12, .36, .58), n=10)
    p = p + _tour(C2, z, [(9.20, .98), (9.20, 1.13), (9.23, 1.15), (9.38, 1.15), (9.41, 1.13), (9.41, .98)], 32, "inox_poli")
    # branche verticale : collier en V, barillet de metal bruni a bande noire, levre claire
    p = p + _collier_v(C2 - y * 2.71, -y, .86, .84, (1, 0, 0), 1.45, dec=.08, h=.27, b=.20)
    p = p + _tour(C2, -y, [(3.80, .74), (3.81, .78), (3.85, .80, "acier_sombre"), (4.20, .84), (4.60, .865, "noir_satin"), (4.74, .86), (4.92, .77), (5.02, .70), (5.04, .60), (5.04, .57, i), (5.13, .565), (5.15, .55), (5.15, .50)], 32, i)
    # ligne basse : manchon coulissant a deux bourrelets, collier, barillet a deux gorges, collier
    p = p + _tour(o, d, [(-.10, .51), (-.04, .58), (.02, .605), (.08, .605), (.12, .58), (.96, .585), (1.0, .605), (1.05, .605), (1.08, .585), (1.09, .53), (1.16, .53), (1.17, .565), (1.70, .57, w), (1.84, .575), (1.88, .62), (2.34, .62)], 32, i)
    p = p + _collier_v(o + d * 2.40, d, .74, .90, (1, 0, 0), 1.63, dec=-.45, h=.19, xb=.90) + _tour(o, d, [(2.42, .62), (2.86, .62, w), (2.95, .74), (3.76, .83), (3.79, .82), (3.80, .80, i), (3.84, .80), (3.85, .86), (3.89, .875), (4.78, .875), (4.81, .865), (4.82, .83), (4.87, .83), (4.88, .865), (5.05, .86), (5.24, .80, w), (5.36, .70), (5.48, .61), (6.02, .59), (6.08, .62), (6.56, .62)], 32, i)
    return p + _collier_v(o + d * 6.58, d, .74, .90, (1, 0, 0), 1.63, dec=-.55, h=.24, xb=.90)
''' + t[t.index("# <<< fin"):]
open(f, "w", encoding="utf-8", newline="\n").write(t)
