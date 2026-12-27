L = [('''    X, Y, Z = F.P[..., 0], F.P[..., 1], F.P[..., 2]; dessus, dessous = np.clip(F.N[..., 1], 0, 1), np.clip(-F.N[..., 1], 0, 1); voile(F, p, .022, 9.0, 81); poussiere(F, p, .045, (.40, .36, .29), 82, 6.0)
    b = br(F, p, (.55, 8.0, 20.0), 4, 83); k = p * dessous * marche(np.abs(X), 15.0, 5.0) * marche(Z, -88.0, -100.0) * np.clip(-.25 + .55 * b, 0, 1) * ventre; F.teinte(k * .30, (.070, .062, .050), .38)          # trainees sous le ventre, derriere le puits de train
    creux(F, p, .30, (.045, .038, .030), .55, 84, .8); eclats(F, p & (Z > -100) & (Y < 0), .010, (.012, .034), None, 85); eclats(F, p & (Y < -20), .016, (.010, .034), None, 86)
    v = F.est("vis_peinte"); eclats(F, v, 1.2, (.008, .026), None, 87, (((.42, .42, .43), .6), ((.10, .095, .085), .4)))
''', '''    # peinture lustree d'un avion bien entretenu : aucun nuage ; un grain de brillance a l'echelle de la peau d'orange, et des traces douces derriere les seules vraies sources (trois a quatre fois plus faibles qu'en 0.7.0)
    X, Y, Z = F.P[..., 0], F.P[..., 1], F.P[..., 2]; g = br(F, p, .35, 3, 81); F.orm[..., 1] = np.where(p, np.clip(F.orm[..., 1] + .006 * np.clip(g, -1.5, 1.5), .05, .95), F.orm[..., 1])
    def trace(x, a, y0, y1, l0, l1, long, force, couleur, rug, k=1.0):          # x, a : la source ; y0..y1 : hauteurs ou la trace peut tomber ; l0 -> l1 : demi-largeur au depart et au bout ; long : longueur vers l'arriere
        s = a - Z; t = np.clip(s / long, 0, 1); q = p & (s > -.3) & (s < long) & (Y > y0) & (Y < y1)
        if not q.any(): return
        w = l0 + (l1 - l0) * t; F.teinte(q * np.exp(-((X - x) / w) ** 2) * marche(s, -.3, .5) * (1 - t) ** 1.6 * force * k, couleur, rug)
    trace(11.0, -90.4, -40, -12, .30, 1.1, 20.0, .085 * ventre, (.105, .090, .060), .30); trace(0.0, -93.4, -40, -12, 3.2, 5.0, 34.0, .055 * ventre, (.085, .078, .066), .36)          # purge de carburant ; poussiere jetee par la roue avant hors du puits
    q = p & (Z < -73) & (Z > -128)
    for c, f in ((1, .030), (-1, .036)): h = (Y - 1.8 - .022 * (-73.0 - Z)) / (4.2 + .055 * (-73.0 - Z)); F.teinte(q * (X * c > 14) * np.exp(-h * h) * marche(Z, -128.0, -76.0) * f, (.055, .050, .044), .34)          # suie des deux echappements, un souffle : on ne la voit que sur une peinture claire
    creux(F, p, .07, (.050, .043, .034), .45, 84, .8); eclats(F, p & (Z > -100) & (Y < 0), .003, (.010, .026), None, 85); eclats(F, p & (Y < -20), .004, (.010, .028), None, 86)
    v = F.est("vis_peinte"); eclats(F, v, .3, (.008, .020), None, 87, (((.42, .42, .43), .6), ((.10, .095, .085), .4)))
''')]
