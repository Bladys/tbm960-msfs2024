def moyeu_ar(s):
    """graisseur du moyeu, valve et son capuchon"""
    M = _roue(s); g = revolution([(0, 3.4 * m), (3.0 * m, 3.4 * m), (3.0 * m, 1.9 * m), (6.6 * m, 2.4 * m), (8.8 * m, 0)], 6, "bronze", seuil=20).T(M @ repere((23.0 * m, 0, 7.5 * m), unit((.8, 0, .6))))
    v = revolution([(0, 4.4 * m), (16 * m, 3.0 * m), (16 * m, 3.9 * m), (24.5 * m, 3.4 * m), (25 * m, 0)], 7, GOMME, fins=[GOMME, PLAST, PLAST, PLAST], seuil=30).T(M @ repere((0, -79 * m, 9.0 * m), unit((0, .42, 1.0)))); return g + v


def anneaux():
    """deux anneaux d'arrimage soudés sous le pare-chocs arrière"""
    p = Piece(); C = rond([(-9, 0), (9, 0), (9, 15), (-9, 15)], [8, 8, 0, 0], 90.0)
    for x in (150.0, -150.0): o = V3(x, H_U - RT - 11.5, G.LONGERON["a_ar"]); p = p + bl(C, -3, 3, 0, JAUNE).T(repere(o * m, (1, 0, 0), (0, 0, -1))) + revolution([(3.0 * math.sin(2 * math.pi * i / 5) * m, (17 + 3.0 * math.cos(2 * math.pi * i / 5)) * m) for i in range(5)], 12, ZINC, ferme=True, seuil=80).T(repere((o + V3(0, -9.0, 0)) * m, unit((0, .18, 1.0)), (1, 0, 0)))
    return p
