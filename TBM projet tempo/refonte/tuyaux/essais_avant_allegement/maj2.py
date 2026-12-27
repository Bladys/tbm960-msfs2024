f = "H:/TBM 980/TBM 960/TBM projet tempo/refonte/tuyaux/essais/neuf1.py"; t = open(f, encoding="utf-8").read()
def r(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:80]); t = t.replace(a, b)
r('''    return [(d - l, r, "inox_soudure"), (d - .040, r), (d - .018, r + h), (d + .018, r + h), (d + .040, r), (d + l, r, fin)]''',
  '''    return [(d - l, r, "inox_soudure"), (d - .035, r), (d, r + h), (d + .035, r), (d + l, r, fin)]''')
i = t.index("def tubes_prelevement():"); j = t.index("def _collier_v(")
t = t[:i] + '''def tubes_prelevement():
    """Air preleve sur le moteur [V] : tube haut, rotule, tube en U, rotule, soufflet, vanne, bulbe et venturi, gros tube, branche verticale, ligne basse.  Toutes les coques sont fermees."""
    i, w = "inox_tube", "inox_soudure"; Q = _q2(); L = lambda *p: _l(Q, *p); S = lambda *P: souple(P, .12); y = Q[:3, 1]
    # sortie P2.5 du moteur, tube superieur jusqu'au collier de la vanne carree, col de la vanne
    p = _coque(S(V(4.48, 11.04, 41.9), V(5.37, 11.33, 41.39), V(6.63, 11.14, 40.53), V(8.90, 10.57, 38.03), V(10.15, 10.24, 36.94), V(11.40, 9.91, 35.90), V(12.58, 9.26, 35.37), V(13.36, 8.50, 35.42), C1 - D1 * 3.20), [(0, .675), (-1.10, .675, w), (-.72, .675, i), (-.50, .675), (-.42, .71), (-.38, .82), (-.0, .82)], 32, ang=10)
    p = p + _tour(C1, D1, [(-3.19, .82), (-2.80, .82), (-2.72, .77), (-2.30, .77), (-2.18, .84), (-1.9, .84)], 32)
    # rotule sous la vanne carree : col a deux filets, epaule, coquille a douze plis, levre roulee ; elle penche de 5 degres sur l'axe de la vanne
    p = p + _rotule_haute()
    # tube en U, une soudure au milieu du bras droit
    P = S(_axe_rotule(3.55), V(17.80, 1.72, 34.55), V(18.08, .69, 34.31), V(18.21, -.21, 34.55), V(18.15, -1.0, 35.18), V(17.86, -1.48, 36.45), V(17.35, -.99, 38.10), V(16.73, -.21, 39.89), V(16.80, .23, 41.30), L(0, 0, -8.0))
    p = p + _coque(P, [(0, .69)] + _soudure(8.0, .69) + [(-1.0, .69, w), (-.0, .69)], 32, ang=9.5)
    # rotule devant la vanne horizontale : boule, levre, fourreau, soufflet a trois ondes, tube
    p = p + _tour(C2, Z2, [(-9.02, .66, w), (-8.90, .735), (-8.80, .80, i), (-8.62, .97), (-8.38, 1.12), (-8.10, 1.215), (-7.80, 1.24), (-7.35, 1.235), (-6.98, 1.20), (-6.72, 1.145), (-6.70, 1.175), (-6.64, 1.185), (-6.58, 1.175), (-6.565, 1.13), (-6.62, 1.09)], 32, seuil=50)
    p = p + _tour(C2, Z2, [(-6.70, 1.07), (-5.80, 1.12), (-5.12, 1.12), (-5.10, 1.145), (-5.00, 1.145), (-4.97, 1.075), (-4.90, 1.075), (-4.87, 1.13), (-4.77, 1.13), (-4.74, 1.07), (-4.67, 1.07), (-4.64, 1.12), (-4.54, 1.12), (-4.51, 1.07), (-4.45, 1.115), (-4.37, 1.115), (-4.33, 1.07), (-3.35, 1.07, w), (-2.90, 1.07)], 32, seuil=25)
    # bulbe et venturi, depuis la bride de la vanne jusqu'au gros collier en V
    p = p + _tour(C2, Z2, [(.25, 1.08, w), (.40, 1.09), (.62, 1.155, i), (.95, 1.195), (1.35, 1.20), (1.75, 1.15), (2.12, 1.04), (2.48, .895), (2.82, .755), (3.18, .645), (3.60, .585), (4.20, .56), (5.4, .568), (6.40, .62), (7.0, .675), (7.55, .735), (7.95, .78, w), (8.18, .81), (8.24, .98), (8.62, .98)], 32, seuil=60)
    # gros tube : talon a deux marches, soudure, coude vers la cloison, coupelle emboutie
    G = S(L(0, 0, 8.70), L(0, 0, 9.4), V(21.15, 4.85, 59.56), V(21.05, 5.16, 60.70), V(20.36, 5.44, 62.35), V(19.0, 5.56, 63.46), V(17.6, 5.58, 63.86), V(16.6, 5.62, 63.95))
    p = p + _coque(G, [(0, .98), (.74, .98), (.76, 1.085), (.86, 1.085), (.89, .99), (.98, .93), (1.16, .855), (1.36, .80), (1.60, .785)] + _soudure(1.95, .785) + [(-.80, .785, w), (-.0, .785)], 32, ang=9)
    p = p + _tour(V(16.75, 5.62, 63.92), (-1, 0, -.09), [(-1.20, .72), (-1.15, .80), (-1.05, .84), (-.92, .84), (-.62, 1.16), (-.55, 1.30), (-.48, 1.34), (.06, 1.34), (.16, 1.27), (.22, 1.10), (.42, .84), (.60, .78)], 28)
    p = p + _coque(S(V(16.45, 5.62, 63.95), V(15.85, 5.75, 64.35), V(15.25, 6.05, 65.6), V(15.0, 6.35, 67.4), V(15.0, 6.45, 70.9)), [(0, .76), (-.0, .76)], 20, ang=13)
    # derivation verticale : bague, col dore, puis coude vers la ligne basse
    p = p + _tour(C2, -y, [(1.80, .42), (1.90, .445), (2.18, .445), (2.24, .55), (2.62, .55)], 24) + _tour(C2, -y, [(2.66, .55), (3.02, .55), (3.06, .44, w), (3.42, .43), (3.45, .455), (3.52, .455), (3.55, .43), (3.70, .43), (3.73, .47), (3.95, .47)], 24)
    p = p + _coque(S(L(0, -4.75, 0), V(18.95, -3.18, 50.98), V(19.21, -4.56, 50.86), V(19.88, -5.89, 50.08), V(20.23, -6.83, 49.21), V(20.24, -6.86, 48.26), _bas(47.2), _bas(46.6)), [(0, .50), (.35, .50), (-1.05, .50, w), (-.0, .50)], 24, ang=9)
    # ligne basse, de la rotule a barillet jusqu'a la prise du moteur : 24 cotes jusque derriere le tube en U, 16 au-dela (cache)
    F_ = S(_ligne_basse(6.55), _ligne_basse(7.4), V(19.79, -4.06, 38.62), V(19.28, -3.90, 37.50), V(18.76, -3.64, 36.35), V(18.35, -2.92, 35.41), V(17.96, -1.97, 34.93), V(17.20, -.82, 34.95), V(16.45, .02, 34.62), V(15.41, .62, 34.10), V(14.16, .78, 33.45), V(12.7, .95, 31.2), V(11.75, 1.40, 28.8), V(10.5, 1.90, 27.0), V(9.0, 2.2, 26.2)); k = int(np.argmin(np.linalg.norm(F_ - V(14.6, .76, 33.7), axis=1)))
    p = p + _coque(F_[:k + 1], [(0, .66), (.36, .66), (.40, .52, w), (.72, .50, i), (-.0, .50)], 24, ang=10) + _coque(F_[k - 1:], [(0, .50), (-.0, .50)], 14, ang=15)
    P = S(V(15.0, .70, 33.88), V(14.16, .78, 33.45), V(12.9, .94, 32.2), V(11.9, 1.25, 31.1)); p = p + _coque(P, [(0, .52), (0, .64), (.04, .68), (-.04, .68), (-.0, .64), (-.0, .52)], 16, "gaine_noire", ang=14)
    for t in (.35, float(longueur(P)[-1]) - .35): p = p + _tour(*au_long(P, t), [(-.15, .69), (-.15, .715), (.15, .715), (.15, .69)], 16, "inox_poli") + bloc(rect(.40, .26, .04), 0, .16, .03, "inox_poli", bas=.0).T(repere(au_long(P, t)[0] + V(0, .69, 0), (0, 1, 0)))
    d = norme((1, -.30, -.28)); o = V(9.05, 2.2, 26.2)
    return p + _tour(o, d, [(-.05, 1.0), (.12, 1.0), (.14, .98), (.16, .72), (.7, .64), (.8, .52)], 20) + aux(six_pans(.25, .14, fin="inox"), [polaire(.86, 60 * k) for k in range(6)], .14).T(repere(o, d))


def _axe_rotule(t):
    """Axe de la coquille de la premiere rotule : elle penche de 5 degres sur l'axe de la vanne carree (906 et 874)."""
    return C1 + D1 + norme(D1 * 2.2 + np.array((-.148, -.104, .017))) * (t - 1.0)


def _rotule_haute():
    """Rotule sous la vanne carree : douze plis doux sur la moitie basse de la coquille, comme sur la vue 906."""
    P = droite(_axe_rotule(1.20), _axe_rotule(4.24), .1); z = lambda t: t - 1.20
    pli = lambda d, a: -.040 * np.clip(np.cos(12 * a), 0, 1) * float(np.interp(d + 1.20, (2.75, 3.25, 3.75, 4.02, 4.09), (0, .55, 1.0, .75, 0)))
    return _coque(P, [(z(1.20), .80), (z(1.52), .80), (z(1.55), .75), (z(2.04), .745), (z(2.055), .715), (z(2.095), .715), (z(2.11), .80), (z(2.49), .80), (z(2.54), .90), (z(2.62), .99), (z(2.80), 1.055), (z(3.05), 1.13), (z(3.33), 1.185), (z(3.60), 1.165), (z(3.85), 1.10), (z(4.08), 1.0), (z(4.10), 1.035), (z(4.16), 1.045), (z(4.24), 1.01)], 36, relief=pli)


''' + t[j:]
r('''    boucle = [(-b * .36, 0), (-b * .36, k), (-b, k), (-b, .062), (-b + .05, .055), (-b + .05, 0)]''', '''    boucle = [(-b * .36, 0), (-b * .36, k), (-b, k), (-b, .064), (-b + .06, .058), (-b + .06, 0)]''')
r('''q = q + revolution([(-z, r) for z, r in boucle], 10, fin, seuil=30).T(tra(xb, s * h, 0)) + revolution(boucle[::-1], 10, fin, seuil=30).T(tra(xb, s * h, 0))''', '''q = q + revolution([(-z, r) for z, r in boucle], 8, fin, seuil=50).T(tra(xb, s * h, 0)) + revolution(boucle[::-1], 8, fin, seuil=50).T(tra(xb, s * h, 0))''')
r('''A = np.linspace(math.pi, al, 12)''', '''A = np.linspace(math.pi, al, 11)''')
r('''ferme=True, seuil=20)
    al =''', '''ferme=True, seuil=20)
    al =''')
r('''(h + .54, .15), (h + .56, .105), (h + .56, 0)], 10, fin, seuil=30)''', '''(h + .54, .15), (h + .56, .105), (h + .56, 0)], 8, fin, seuil=50)''')
r('''(h + .30 + bout, .062), (h + .34 + bout, .04), (h + .34 + bout, 0)], 8, "rouge_brique", seuil=40)''', '''(h + .30 + bout, .062), (h + .34 + bout, .04), (h + .34 + bout, 0)], 8, "rouge_brique", seuil=50)''')
open(f, "w", encoding="utf-8", newline="\n").write(t)
