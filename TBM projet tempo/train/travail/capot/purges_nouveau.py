def purges():
    """Dessous du capot, a gauche, a l'exterieur du joint longitudinal : mat de drainage noir, tube blanc, purge a corps six pans. Releves sur la photo de face de N964AR ; cotes de profondeur a 0,5 in pres."""
    def au_ventre(x, a, vers=(0, -1, -.05)):
        return repere((x, y_bas(x, A_S - a), a), vers, (1, 0, 0))
    n = "noir_satin"
    mat = revolution([(-.16, 0), (-.16, .16), (-.02, .16), (-.02, .23), (.035, .23), (.055, .205), (.055, .165), (1.95, .145), (2.10, .145), (2.10, .10), (1.95, .10), (1.95, 0)], 16, n).T(au_ventre(14.08, -62.4))
    blanc = revolution([(-.16, 0), (-.16, .19), (.05, .19), (.09, .23), (.26, .23), (.30, .19), (.30, .135)], 12, n).T(au_ventre(14.62, -63.6)) + revolution([(.24, 0), (.24, .125), (1.58, .125), (1.62, .115), (1.62, .08), (1.45, .08), (1.45, 0)], 12, "teflon").T(au_ventre(14.62, -63.6))
    M = au_ventre(14.60, -68.75); corps = revolution([(-.16, 0), (-.16, .50), (-.01, .50), (-.01, .58), (.05, .58), (.08, .54), (.08, .46)], 20, n) + six_pans(.92, .86, fin=n, z0=.07, deux_faces=True) + revolution([(.90, .46), (1.02, .43), (1.32, .20), (1.42, .17), (2.28, .155), (2.32, .14), (2.32, .09), (2.15, .09), (2.15, 0)], 16, n)
    bouchon = tige(.36, .60, .10, 10, "peinture_blanche").T(repere((0, 0, .80), (1, .35, 0)))
    return mat + blanc + (corps + bouchon).T(M)
