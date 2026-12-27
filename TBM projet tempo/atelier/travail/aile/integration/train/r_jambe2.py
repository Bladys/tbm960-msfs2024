R = [
('''    for z0, z1 in ((.31, .43), (-.43, -.31)): q = q + bloc(c, z0, z1, .025, "cadmium_jaune", bas=.025).T(M)''',
 '''    b = adouci([(1.90, -.335), (BF[0] + .40, -.335), (BF[0] + .40, .335), (1.90, .335)], [.05, .28, .28, .05], 45)      # joue arriere a bout rond : la bielle penche vers elle [E]
    for z0, z1, k in ((.31, .43, c), (-.43, -.31, b)): q = q + bloc(k, z0, z1, .025, "cadmium_jaune", bas=.025).T(M)'''),
('''q = revolution([(-.312, .14), (-.312, .195), (-.19, .165)] + [(z, math.sqrt(.0625 - z * z)) for z in (-.17, -.085, 0, .085, .17)] + [(.19, .165), (.312, .195), (.312, .14)], 14, "inox_poli", seuil=50).T(M)
    q = q + revolution([(.42, .215), (.455, .215), (.47, .20), (.47, .150), (.565, .145), (.59, .115), (.59, .06), (.53, .05), (.53, 0)], 14, None, fins=["noir_satin"] * 3 + ["bronze"] * 5, seuil=30).T(M); return q + vis6(.25, "cadmium_jaune").T(M @ tra(0, 0, -.42) @ rot("X", 180))''',
 '''q = revolution([(-.312, .195), (-.19, .165), (-.10, .229), (.10, .229), (.19, .165), (.312, .195)], 11, "inox_poli", seuil=60).T(M)
    q = q + revolution([(.42, .215), (.462, .205), (.462, .150), (.57, .142), (.59, .115), (.59, .055), (.53, 0)], 12, None, fins=["noir_satin"] * 2 + ["bronze"] * 4, seuil=30).T(M); return q + six_pans(.42, .19, fin="cadmium_jaune").T(M @ tra(0, 0, -.42) @ rot("X", 180))'''),
('''s = np.linspace(0, L_[-1], 13); R = np.stack([np.interp(s, L_, Q[:, i]) for i in range(3)], 1); return balaye(R, .17, 8, "flexible_noir", lg=8.0) + _bagues_v(Q)''',
 '''s = np.linspace(0, L_[-1], 12); R = np.stack([np.interp(s, L_, Q[:, i]) for i in range(3)], 1); return balaye(R, .17, 8, "flexible_noir", lg=8.0) + _bagues_v(Q)'''),
('''def _bagues_v(Q): return somme([bague(*au_long(Q, d), .17, .16, f, 12, .018, .005) for d, f in ((.62, "silicone_bleu"), (.44, "jaune_vif"))])''',
 '''def _bagues_v(Q): return somme([bague(*au_long(Q, d), .17, .16, f, 9, .022, .005) for d, f in ((.62, "silicone_bleu"), (.44, "jaune_vif"))])'''),
('''def lien(p, d, r, tete, fin="plastique_blanc", l=.16, ep=.035):
    """collier de serrage en nylon : ruban et tete"""
    return (revolution([(-l / 2, r * .97), (-l / 2, r + ep), (l / 2, r + ep), (l / 2, r * .97)], 14, fin)''',
 '''def lien(p, d, r, tete, fin="plastique_blanc", l=.16, ep=.035):
    """collier de serrage en nylon : ruban et tete"""
    return (revolution([(-l / 2, r * .97), (-l / 2, r + ep), (l / 2, r + ep), (l / 2, r * .97)], 14 if r > .5 else 9, fin)'''),
('''(11.42, 1.88), (11.48, 1.82), (11.48, 1.20), (10.60, 1.14), (10.60, 0)], 24, "train_blanc")''', '''(11.42, 1.88), (11.48, 1.82), (11.48, 1.20), (10.60, 1.14), (10.60, 0)], 18, "train_blanc")'''),
]
