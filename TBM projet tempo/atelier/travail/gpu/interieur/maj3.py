f = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/gpu/pieces_gpu_interieur.py"
t = open(f, encoding="utf-8").read()


def entre(a, b, neuf):
    global t
    i = t.index(a); j = t.index(b, i); t = t[:i] + neuf + t[j:]


def rem(a, b):
    global t
    assert t.count(a) == 1, (t.count(a), a[:100]); t = t.replace(a, b)


# --- bornes du primaire a l'aplomb des bobines, en quinconce
rem("BORNES, L_BORNE = [SC - 120 + 48 * i for i in range(6)], LT + 80", "PHASES, NEUTRE = [(SC + PAS_C * j + 24, LT + 88) for j in (1, 0, -1)], [(SC + PAS_C * j - 24, LT + 72) for j in (-1, 0, 1)]")
entre("    zb = Z_YOKE + 10; p = bo(SC - 146", '    ajoute("INT_TRANSFO_BORNES"', '''    zb = Z_YOKE + 10; p = bo(SC - 194, SC + 194, Z_YOKE - .3, zb, l1 + 7, l1 + 43, "ruban_brun", 1.2); borne = rv([(2, 7.5), (8.5, 7.5), (8.5, 0)], 6, "bronze", seuil=20) + rv([(8.4, 3.2), (16, 3.2), (16, 0)], 5, "bronze", seuil=20)
    p = p + seme(borne, [(s, zb, l, HAUT) for s, l in PHASES + NEUTRE]) + bo(NEUTRE[0][0] - 7, NEUTRE[2][0] + 7, zb + .2, zb + 2.2, LT + 66.5, LT + 77.5, "cuivre")
    for s, l in PHASES + NEUTRE: p = p + fil([(s, zt - 5, l1 + 39.5), (s, zt + 18, l1 + 42), (s, Z_YOKE - 32, (l + l1 + 41) / 2), (s, Z_YOKE - 4, l)], 3.2, 6, "gpu_isolant", 15, False)
''')
rem('"Plaque à bornes du primaire 400 V : six goujons, barrettes de couplage, sorties de bobine sous gaine"', '"Plaque à bornes du primaire 400 V : trois phases, barrette d\'étoile, sorties de bobine sous gaine"')
entre("    p = seme(vis(12, tige=6), [(s, Z_YOKE - 42", '    ajoute("INT_TRANSFO_BOULONS"', '''    p = seme(vis(12, tige=6), [(SC + 75 * i, Z_YOKE - 42, e + 5.8) for i in (-2, -1, 0, 1, 2)]) + seme(vis(12, simple=True), [(SC + 150 * i, ZN + 42, e + 5.8) for i in (-1, 0, 1)])
''')
rem('"Tirants M12 du noyau et vis des pieds"', '"Tirants M12 du noyau"')
rem("(s - 16, Z_YOKE + 18)], l0 + 6, l1 - 4, TOLE)", "(s - 16, Z_YOKE + 18)], l0 + 6, LT + 56, TOLE)")
rem("for l in (l0 + 28, l1 - 26): p = p + rv([(0, 13)", "for l in (l0 + 28, LT + 40): p = p + rv([(0, 13)")
# --- tresses et diodes
rem("(25.5, 11.5), (37, 11.5), (38, 6.5), (50, 5.5)], 10", "(25.5, 11.5), (37, 11.5), (39, 5.5)], 10")
rem('fins=["nickel", "nickel", "plastique_blanc", "nickel", "nickel"])', 'fins=["nickel", "nickel", "plastique_blanc", "nickel"])')
rem("p = p + fil([(s, ZR + 48, LT + 12),", "p = p + fil([(s, ZR + 37, LT + 12), (s, ZR + 52, LT + 12),")
rem('(t, z + 12, l + 1.5)], 5.2, 6, "tresse_metal", 48, False)', '(t, z + 12, l + 1.5)], 5.2, 6, "tresse_metal", 30, False)')
# --- trois phases
entre("    zb = Z_YOKE + 10\n    for i, (s, c)", '    ajoute("INT_FILS_400V"', '''    zb = Z_YOKE + 10; lk = PHASES[0][1] + 20.5
    for i, (s, c, (t, l)) in enumerate(zip(Q1, C4, PHASES)):
        o = 7.4 * i; zk = Z_YOKE - 4 - o; L = [(1004, zk - 4, lk), (980, zk, lk), (t + 40, zk, lk)] if i else []
        p = p + fil([(s, ZD - 39, r + 34), (s, ZD - 52 - .6 * o, r + 37), (s - 18, ZD - 68 - o, r + 52), (1056 - .5 * o, ZD - 64 - o, 172), (1030, zk - 26, 200)] + L + [(t + 14, zk + 1, lk), (t + 2, zk + 9 + .6 * o, lk - 1), (t, zb + 5, lk - 5), (t, zb + 5, l + 13)], 3.3, 6, c, 26, False) + bo(t - 5, t + 5, zb + 2.3, zb + 4.2, l - 6, l + 16, "nickel")
    p = p + somme([bo(s, s + 5, Z_YOKE - 23.4, Z_YOKE - 4 - 7.4 * k + 4.6, lk - 4.6, lk + 4.6, "plastique_noir") for s, k in ((936, 1), (860, 1), (760, 2))])
''')
# --- economies
rem('for l in (LP,)', 'for l in (LP,)') if "for l in (LP,)" in t else None
rem(''' + seme(rv([(0, 4), (12.2, 4)], 6, "nickel"), [(a + x, z + y, LP - .1) for x in (8, 282) for y in (8, 142)]) + seme(vis(4, simple=True), [(a + x, z + y, l - .1) for x in (8, 145, 282) for y in (8, 142)])''', ''' + seme(vis(4, simple=True), [(a + x, z + y, l - .1) for x in (8, 282) for y in (8, 142)]) + bo(a + 2, a + 288, z + 2, z + 14, LP - .3, LP + 12.3, N) + bo(a + 2, a + 288, z + 136, z + 148, LP - .3, LP + 12.3, N)''')
rem("[(a0 + 14 + 13.4 * i, 1220, r + 29.8) for i in range(7)]", "[(a0 + 18 + 24 * i, 1220, r + 29.8) for i in range(4)]")
rem("for i in range(4) for z_, d in ((883.8, HAUT),)]", "for i in range(4) for z_, d in ((883.8, HAUT),)]")
rem("seme(vis(6), [(s, ZP - .2, 326, HAUT) for s in (340, 700, 1040)]) + ", "")
rem("p = p + seme(vis(8), [(t, ZR + 34, LT - 82.8) for t in SECOND])", "p = p + seme(vis(8, ch=False), [(t, ZR + 34, LT - 82.8) for t in SECOND])")
rem("q = rv([(-46, 131.5), (.6, 138), (4, 135.5), (1, 127.5), (-46, 127.5)], 36, FO, ax(s, z, l))", "q = rv([(-.5, 138), (4, 135.5), (1, 127.5), (-46, 127.5)], 36, FO, ax(s, z, l))")
rem("for R, n_ in ((70, 20), (103, 26))])", "for R, n_ in ((70, 16), (103, 22))])")
rem("rv([(0, 6), (0, 15), (150, 15), (150, 6)], 14,", "rv([(0, 6), (0, 15), (150, 15), (150, 6)], 12,")
rem('(2.6 * r, 1.25 * r), (2.6 * r, .97 * r)], 10, "nickel")', '(2.6 * r, 1.25 * r), (2.6 * r, .97 * r)], 9, "nickel")')
# ferrures du verin
rem("pion = lambda h: rv([(0, 6.5), (h - 9, 5), (h - 5, 3.4), (h - 3.5, 3.4), (h, 5.2), (h + 5, 3.8), (h + 7, 0)], 10, INOX)", "pion = lambda h: rv([(0, 6.5), (h - 8, 5), (h - 4, 3.4), (h, 5.2), (h + 6, 3), (h + 6, 0)], 8, INOX)")
rem("[(s + x, z1 + y, c - 3.8, DROITE) for x in (-13, 13) for y in (-17, 17)]", "[(s + x, z1 + x * 17 / 13, c - 3.8, DROITE) for x in (-13, 13)]")
open(f, "w", encoding="utf-8").write(t); print("ecrit", len(t))
