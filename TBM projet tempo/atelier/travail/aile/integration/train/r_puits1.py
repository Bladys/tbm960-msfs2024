R = [
# contour de la porte de jambe : le premier point suit le bord avant de l'ouverture
('''def contour_jambe(): n = len(G.PORTE_JAMBE); return _sur_peau(lisse_contour(G.PORTE_JAMBE, [.22] + [2.0] * (n - 2) + [.22]))''',
 '''def contour_jambe(): n = len(G.PORTE_JAMBE); P = [(G.PORTE_JAMBE[0][0], float(bord_av(G.PORTE_JAMBE[0][0])) - G.JEU_PORTE)] + list(G.PORTE_JAMBE[1:]); return _sur_peau(lisse_contour(P, [.22] + [2.0] * (n - 2) + [.22]))'''),
('''    """contour releve, avec deux corrections mesurees : coin bas avant a x 36,5 (OE-EKZ, photo Daher b) et haut allonge en un col droit apres un creux vif ; le tour reste a .12 du bord plie"""
    L = [tuple(p) for p in G.PORTE_BASSE]; i = L.index((50.2, -152.2)); L[0] = (36.5, -147.45); P = np.array(L[:i] + [(49.36, -151.93), (XH, -152.32), (XH, -164.27), (48.54, -164.12), (47.34, -163.45)] + L[i + 4:], float); R = [1.2] * len(P); R[0] = .45; R[i + 1] = R[i + 2] = .15
    w = P - (CX, CA); r = np.hypot(*w.T); m = (P[:, 0] < 49.0) & (r > 9.5) & (r < 10.4); P[m] = np.array([CX, CA]) + w[m] / r[m, None] * 9.83; return _sur_peau(lisse_contour(P, R))''',
 '''    """tour rond a .12 du bord de l'ouverture, trace en vrais arcs ; coin bas avant a x 36,5 et coin bas arriere a x 34,4 (OE-EKZ, photo Daher b) ; haut allonge en un col droit apres un creux vif, dont le bord avant longe celui de l'ouverture : la fente y passe de .35 au creux a .13 sous la levre [M] vue officielle en vol"""
    r = G.PUITS_ROUE["r"] - G.JEU_PORTE; arc = lambda t0, t1, n: [(CX + r * math.cos(t * RD), CA + r * math.sin(t * RD)) for t in lin(t0, t1, n)]; av, ar = arc(115.27, 28.8, 14), arc(-47.6, -129.4, 14)
    P = av + [(XH, float(bord_av(50.4)) - .31), (XH, -164.27), (48.54, -164.12)] + ar; n = len(av); return _sur_peau(lisse_contour(P, [.45] + [0] * (n - 1) + [.15, .15, .15] + [0] * (len(ar) - 1) + [1.0]))'''),
# cloison devant la poche : elle s'arrete derriere le nouveau bord et rejoint le depart de la paroi
('''    C = np.array([(50.55, AV), (50.55, -148.0), (50.55, -151.22), (49.05, -150.86)]);''',
 '''    C = np.array([(50.55, AV), (50.55, -148.0), (50.55, float(bord_av(50.55)) + .15), (CX + R_P * math.cos(32 * RD), CA + R_P * math.sin(32 * RD))]);'''),
]
