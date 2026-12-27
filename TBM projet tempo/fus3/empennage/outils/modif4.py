import io
f = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fus3/empennage/src/pieces_fus_empennage.py"; t = io.open(f, encoding="utf-8", newline="").read()
def r(a, b):
    global t; a, b = (z.replace("\n", "\r\n") for z in (a, b))
    assert t.count(a) == 1, (t.count(a), a[:80]); t = t.replace(a, b)
r("c += (t[2] + 343.3 - c) * max(0, 1 - i / 5)", "c += (N[0][0][2] + 343.3 - c) * max(0, 1 - i / 5)")
r("""    b = np.vstack([CH[0], AV[h, 1:2]]); c, z = AV[h, 1], AV[h - 1, 1]; y, a = np.array([94.86, 94.71, 94.55]), np.array([-385.24, -385.47, -385.72])      # coin du haut de l'encoche de la corne : coupé en biais, un peu rond [M N14NX]
    G = np.vstack([[np.interp(385.02, -b[:, 2], b[:, i]) for i in range(3)], np.stack([x_haut(y, a), y, a], 1), c + (z - c) * (c[1] - 94.41) / (c[1] - z[1])]); q = q + echelle(G, G * MIR, NOIR)
    for m in (1, MIR): q = q + bouche(np.vstack([G, c, AV[h, 0]]) * m, EXT)
""", """    c, z = AV[h, 1], AV[h - 1, 1]; y, a = np.array([Y_CORNE(-385.0) + .01, 94.86, 94.71, 94.55, 94.41, c[1] + .01]), np.array([-385.02, -385.24, -385.47, -385.72, 0, c[2] - .01]); a[4] = c[2] + (z[2] - c[2]) * (c[1] - 94.41) / (c[1] - z[1]) - .01      # coin du haut de l'encoche de la corne : coupé en biais, un peu rond [M N14NX]
    G = np.stack([x_haut(y, a) - [.003, 0, 0, 0, .003, .003], y, a], 1); q = q + echelle(G[:5], G[:5] * MIR, NOIR) + echelle(G[[4, 5, 0]], G[[4, 5, 0]] * MIR, NOIR) + bouche(G, EXT) + bouche(G * MIR, EXT)
""")
r("(93.22, .55, .32, .09, \"peinture_blanche\")", "(93.44, .55, .32, .09, \"peinture_blanche\")")
io.open(f, "w", encoding="utf-8", newline="").write(t); print("fait")
