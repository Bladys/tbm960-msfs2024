# modifications de l'encoche de charniere, de la corne et du raccord de quille
import io, sys
f = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fus3/empennage/src/pieces_fus_empennage.py"; t = io.open(f, encoding="utf-8", newline="").read(); n0 = t.count("\n")
def r(a, b):
    global t; a, b = (z.replace("\n", "\r\n") for z in (a, b))
    assert t.count(a) == 1, (t.count(a), a[:80]); t = t.replace(a, b)
r("(1, 52.03, -357.35), (1, 52.74, -357.85)", "(1, 52.18, -357.35), (1, 52.93, -357.85)"); r("(1, 92.98, -385.2)]", "(1, 92.82, -385.2)]")
r("float(np.interp(y, [55, 92.9, 94.9], [.30, .52, .20]))", "float(np.interp(y, [55, 92.9], [.14, .19]))"); r("distance du fond des encoches derrière le nez", "distance du fond des encoches derrière le nez [M N14NX]")
r("    for i in (e, h): q = q + echelle(AV[i - 1:i + 1, 1], AV[i - 1:i + 1, 1] * MIR, NOIR)\n", """    for i in (e, h): q = q + echelle(AV[i - 1:i + 1, 1], AV[i - 1:i + 1, 1] * MIR, NOIR)
    b = np.vstack([CH[0], AV[h, 1:2]]); c, z = AV[h, 1], AV[h - 1, 1]; y, a = np.array([94.86, 94.71, 94.55]), np.array([-385.24, -385.47, -385.72])      # coin du haut de l'encoche de la corne : coupé en biais, un peu rond [M N14NX]
    G = np.vstack([[np.interp(385.02, -b[:, 2], b[:, i]) for i in range(3)], np.stack([x_haut(y, a), y, a], 1), c + (z - c) * (c[1] - 94.41) / (c[1] - z[1])]); q = q + echelle(G, G * MIR, NOIR)
    for m in (1, MIR): q = q + bouche(np.vstack([G, c, AV[h, 0]]) * m, EXT)
""")
r("VIS_DIR = np.array([(93.17, -385.87), ", "VIS_DIR = np.array([(93.24, -385.71), "); r("(51.56, -357.45), (49.17, -355.85), (46.95, -354.25)", "(51.6, -357.6), (49.23, -356.03), (46.87, -354.45)")
r("fil([(92.85, -385.72), (87.10, -393.45)], .8)", "fil([(92.85, -385.4), (87.10, -393.2)], .8)"); r("fil([(51.95, -358.12), (46.32, -354.35), (46.95, -353.42)], .7)", "fil([(51.75, -358.33), (46.25, -354.67), (47.05, -353.42)], .7)")
# chapes : celle du milieu, plus courte derriere l'axe ; celle du haut, claire
r("""    y = 52.50; e1 = np.array([0, .6764, 1.0]) / OBL; n = np.array([0, 1.0, -.6764]) / OBL; M = repere((0, y, float(axe_dir(y))), n, e1); u = nez_dir(y)[0] + JEU_NEZ + .15; C = T.arrondi([(u, -.95), (u, .95), (1.1, .46), (-.44, .44), (-.44, -.44), (1.1, -.46)], [0, 0, .5, .42, .42, .5], .10); q = plaque(C, -.16, .16, lambda u, v, w: np.stack([u, v, w], -1), "acier_phosphate", r=.03, n=1).T(M) + (tige(-.30, .30, .19, 16, "visserie", .03) + tige(-.24, .24, .30, 16, "acier_sombre", .03)).T(M); g = Piece()
""", """    e1 = np.array([0, .6764, 1.0]) / OBL; n = np.array([0, 1.0, -.6764]) / OBL; q = Piece(); g = Piece()
    for y, l, b, h, fin in ((52.68, .95, .46, .16, "acier_phosphate"), (93.22, .55, .32, .09, "peinture_blanche")):      # au milieu, et sous la corne, où elle est claire [P N14NX, F-HAHF]
        M = repere((0, y, float(axe_dir(y))), n, e1); u = nez_dir(y)[0] + JEU_NEZ + .15; C = T.arrondi([(u, -l), (u, l), (.75 * u - .5, b), (-.27, .29), (-.27, -.29), (.75 * u - .5, -b)], [0, 0, .5 * b, .27, .27, .5 * b], .10); q = q + plaque(C, -h, h, lambda u, v, w: np.stack([u, v, w], -1), fin, r=.03, n=1).T(M) + (tige(-h - .14, h + .14, .14, 12, "visserie", .03) + tige(-h - .08, h + .08, .22, 12, "acier_sombre", .03)).T(M)
""")
r('"""ferrures fixes : chape de charnière dans l\'encoche de la direction, bras', '"""ferrures fixes : chapes de charnière dans les deux encoches de la direction, bras')
# raccord de quille : bout arriere jusqu'au bord de la quille
r("k = np.interp(-a, [273.95, 275.35, 330.2, 330.9], [.10, 1, 1, .35]); y, _ = pied_quille(a, E_QUI); h = au_dela(a, .9 * k)", "k = np.interp(-a, [273.95, 275.35], [.10, 1]); y, _ = pied_quille(a, E_QUI); h = au_dela(np.where(a < -330.8, -331.45, a), .9 * np.interp(-a, [273.95, 275.35, 330.2, 330.9], [.10, 1, 1, .55]))")
io.open(f, "w", encoding="utf-8", newline="").write(t); print("lignes", n0, "->", t.count("\n"), "CRLF" if "\r\n" in t else "LF")
