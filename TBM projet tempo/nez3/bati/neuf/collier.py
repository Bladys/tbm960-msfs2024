def collier_v(p, d, r, l=.62, tete=(0, 1, 0), fin="inox_poli"):
    """Collier en V : segments en V, bande plate percee repliee sur deux tourillons, vis en T filetee, ecrou long a touche de vernis rouge [V] (865, 873, 877, 906)."""
    R = r + .29; b = l * .36; e = .05; xb = R + .22; h = .25; k = .155; q = revolution([(-l / 2, r + .02), (-l / 2, r + .13), (-l * .40, r + .16), (-l * .27, R), (l * .27, R), (l * .40, r + .16), (l / 2, r + .13), (l / 2, r + .02)], 24, fin, seuil=25)
    al = math.atan2(h, xb) + math.acos((R + e - k) / math.hypot(xb, h)); n = 10
    for c in (1, -1):                                                                                                         # deux demi-bandes : arc, brin droit tangent, boucle autour du tourillon
        A = [((R + e) * math.cos(a), (R + e) * math.sin(a)) for a in np.linspace(math.pi, al, n)] + [(xb + k * math.cos(a), h + k * math.sin(a)) for a in np.linspace(al, al - 3.5, 5)] + [((R - .01) * math.cos(a), (R - .01) * math.sin(a)) for a in np.linspace(al - .10, math.pi, n - 2)]
        q = q + extrusion([(x, c * y) for x, y in (A if c < 0 else A[::-1])], -b, b, [], fin) + tube(-b - .035, b + .035, .045, .095, 8, fin).T(tra(xb, c * h, 0))
        for g in ((al + .22, al + .52) if c < 0 else (al + .24,)):                                                            # trous oblongs de la bande
            q = q + extrusion(enveloppe([(-.065, 0, .05), (.065, 0, .05)], 8), -.02, .003, [], "acier_sombre").T(repere(((R + e) * math.cos(g), c * (R + e) * math.sin(g), 0), (math.cos(g), c * math.sin(g), 0), (-math.sin(g), c * math.cos(g), 0)))
    v = tige(-.50, -.38, .105, 8, fin) + tige(-.40, 1.50, .06, 8, "acier_usine") + revolution([(.40, .07), (.40, .115), (.72, .115), (.74, .15), (.80, .15), (.82, .12)], 12, fin, seuil=30) + six_pans(.27, .12, fin=fin, z0=.80, deux_faces=True) + revolution([(.92, .115), (1.02, .108), (1.13, .066), (1.36, .064), (1.36, .05)], 10, "rouge_brique", seuil=40)
    return (q + v.T(repere((xb, 0, 0), (0, 1, 0)))).T(repere(p, d, tete))
