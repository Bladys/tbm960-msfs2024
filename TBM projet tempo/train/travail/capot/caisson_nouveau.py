def _corps_caisson():
    """Matelas isolant du caisson ; son arete interieure basse est evidee en biais vers l'arriere : la patte arriere gauche de la jambe de train y passe, a 0,45 in."""
    Q = np.array([[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, -1, A_S], [0, 0, 0, 1.0]]); f = "treillis"; c = adouci([(13.3, -3.9), (22.3, -4.3), (21.2, -16.4), (12.9, -16.4)], [.8, .9, 1.0, .8])
    A = np.array(KT.PATTE_B["depart"], float); B = np.array(KT.PATTE_B["bout"], float); o = objet(bloc(c, 49.0, 64.9, .45, f, bas=.45).T(Q), "caisson"); S = []
    for s, e in ((56.0, 1.02), (60.0, 1.02), (64.4, 1.02), (64.95, 1.55), (66.2, 1.55)):                                       # evidement : suit l'axe de la patte, s'evase a la face arriere
        q = A + (B - A) * ((A_S - s) - A[2]) / (B[2] - A[2]); x, y = q[0] + e, q[1] + e; S.append([(u, v, A_S - s) for u, v in adouci([(x, -21.0), (x, y), (6.0, y), (6.0, -21.0)], [.02, .55, .02, .02], 15)])
    t = objet(loft(S, f, bouts=(True, True)), "evidement", souder=0); booleen(o, [t]); jette(t); nettoie(o, .4); return de_objet(o)


