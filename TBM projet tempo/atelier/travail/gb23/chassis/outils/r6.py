def goupilles():
    """goupille à anneau (épingle bêta) au bout de chaque fusée : jambe droite dans la fusée, boucle au-dessus, seconde jambe qui serre la fusée par-dessous"""
    P = [(0, 17), (-1.8, 32), (5.5, 44), (18.0, 45.8), (27.5, 35.5), (23.5, 21.5), (14.6, 11.0), (13.2, -3.0), (21.5, -17.5)]; x = WX + Z_MOY[1] + 3.4 + 4.6; L = lissage([(0, q[1], q[0]) for q in P], 2)
    return somme([balaye(np.array([(s * x, WH - 18.0, WA)] + [(s * (x + 2.8 * float(np.clip((i - 10) / 4, 0, 1))), WH + h, WA + u) for i, (_, h, u) in enumerate(L)]) * m, 1.75 * m, 5, CADM) for s in (1, -1)])


def pivot():
    """broche de 10 mm : tête et rondelle à gauche, rondelle et anneau brisé à droite"""
    A = G.AXE_TIMON[0] * 25.4; o = (0, A[1], A[2]); p = rv([(-71, 0), (-71, 4.0), (-70, 5.0), (59, 5.0), (59, 8.6), (65, 8.6), (66, 7.6), (66, 0)], 12, CADM, o, (1, 0, 0), seuil=30)
    for s in (1, -1): p = p + rv([(57.7, 10.5), (59.1, 10.5), (59.1, 4.5)], 12, VIS, o, (s, 0, 0), seuil=30)
    g = np.linspace(math.radians(100), math.radians(440), 12); R = 11.0; return p + balaye(np.array([(-65.0, A[1] - 9.0 + R * math.sin(t), A[2] + R * math.cos(t)) for t in g]) * m, 1.3 * m, 4, CADM)
