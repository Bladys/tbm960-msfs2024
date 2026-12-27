L = [
('def cache(P):\n    """points de la peau que l\'aile, les karmans ou l\'arete dorsale recouvrent : aucune bande n\'y passe."""\n    t =', '''PLAQUES = ((8.3, 13.2, -351.0, 6.0),)                                            # (x, y, a, rayon) : plaque du constructeur et numero peint, a gauche du cone


def hors_plaques(P): return np.all([np.linalg.norm(P - np.array(q[:3]), axis=1) > q[3] for q in PLAQUES], axis=0)


def cache(P, joint=False):
    """points de la peau que l'aile, les karmans ou l'arete dorsale recouvrent : aucune bande n'y passe. joint : un joint descend jusque sous le bord du karman, .30 po plus bas que lui."""
    if joint and P[:, 2].max() < -140.0 and P[:, 2].min() > -200.0:
        import pieces_fus_karman as PK
        return (P[:, 1] < PK.Y_HAUT(P[:, 2]) - .30) & (np.abs(P[:, 0]) > 15.0)
    t ='''),
('for R in _hors_cadre(_morceaux(Q, ~cache(Q)) if len(Q) > 2 else [], l["genre"]):\n                if l["genre"] == "joint": q[t].ligne(R, "joint_tole")', 'j = l["genre"] == "joint"; Q = MP._dense(Q, .12, False) if j and len(Q) > 2 else Q\n            for R in _hors_cadre(_morceaux(Q, ~cache(Q, j) & (j | hors_plaques(Q))) if len(Q) > 2 else [], l["genre"]):\n                if j: q[t].ligne(R, "joint_tole", effile=.35)'),
('for d in (.47, 1.30): R(c * _haut(np.abs(t), q, d), q, pas=18 * mm, coupe=True)', 'R(c * _haut(np.abs(t), q, .47), q, pas=18 * mm, coupe=True)'),
('for d, p in ((.47, 27), (1.30, 15.7)): R(c * _haut(np.abs(t), q, d), q, pas=p * mm, coupe=True)\n        for y in LISSES:\n            q = np.arange(-108.0, -273.0, -.7); dy = np.interp(-q, [108, 200, 240, 273], [0, 0, .6, 2.6]); R(c * np.abs(S.theta_y(np.minimum(y + dy, 26), q, 1)), q, pas=18 * mm, marge=1.6, coupe=True)\n        for f in (.30, .62): q = np.arange(-275.2, -363.0, -.7); t0 = np.interp(-q, [-p[0] for p in F.JOINT_BAS["AR"]], [float(S.theta_y(p[1], p[0], 1)) for p in F.JOINT_BAS["AR"]]); R(c * t0 * f, q, pas=18 * mm)\n    for x in (4.4, 8.8):\n        q = np.arange(-134.0, -300.0, -.7)\n        for c in (1, -1): R(c * np.abs(S.theta_x(np.full(len(q), x), q, False)), q, pas=18 * mm, marge=1.2, coupe=True)\n    return L',
 'R(c * _haut(np.abs(t), q, .47), q, pas=27 * mm, coupe=True)\n    return L                                     # ni lisses, ni secondes rangees, ni rangs du toit et du cone : aucune photo ne les montre (N330KT, N961PG, F-HAHF)'),
('18 mm sur les lisses, 15,7 et 18 mm sur les joints a recouvrement (deux rangees a 21 mm, la premiere a 12 mm du bord) [R]."""', '18 et 27 mm sur les joints a recouvrement, une rangee a 12 mm du bord [R]. Les lisses et la seconde rangee existent sur la vraie tole mais ne se voient sur aucune photo : elles ne sont pas posees."""'),
]
