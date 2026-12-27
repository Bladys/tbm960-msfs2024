"""tour 1 : corrections du moteur (part2.py)"""
import sys
p = sys.argv[1]; s = open(p, encoding="utf8").read()
def r(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:90]); s = s.replace(a, b)
# boulons à embase : un seul cône
r('''    p = rv([(0, 1.18 * d), (.17 * d, 1.08 * d), (.27 * d, .80 * d)], 8, fin, seuil=60) +''', '''    p = rv([(0, 1.15 * d), (.26 * d, .82 * d)], 8, fin, seuil=60) +''')
# lanceur : anneau à trois bandes, prolongements de la barre et des bras qui se fondent dans le cône
r('''rv([(124.2, 112.6), (128.8, 113.6), (129.8, 109), (133.4, 107), (131.0, 102.0)], 36, NOIR, seuil=80)''', '''rv([(125.8, 113.4), (129.6, 109.4), (133.4, 107), (131.0, 102.0)], 36, NOIR, seuil=80)''')
a = s.index("    for d, e, w in (((1, 0), (0, 1)"); b = s.index("    p = p + bl([(-118, -4)")
s = s[:a] + '''    prof = [(66.0, 197.3), (74.8, 192.5), (78.4, 184.8), None]; bas = [(66.0, 192.5), (71.5, 188.5), (75.4, 182.6), None]      # dessus et pied du prolongement : (rayon, z) ; il descend sur le cône et s'y fond aux creux des vis
    for d, e, Wq, fin_ in (((1, 0), (0, 1), (-b, 0, b), 97.5), ((-1, 0), (0, 1), (-b, 0, b), 97.5), ((0, 1), (1, 0), (7, 16), 101.0), ((0, 1), (1, 0), (-30, -16), 101.0)):
        def pt(q, rz): t = math.sqrt(max(rz[0] ** 2 - q * q, 1.0)); return (*tourne(d[0] * t + e[0] * q, d[1] * t + e[1] * q), rz[1])
        K = []; f = []; c = len(Wq); n_ = c + 2; pr = prof[:3] + [(fin_, _cone(fin_) - .3)]; pi_ = bas[:3] + [(fin_ - 1.4, _cone(fin_ - 1.4) - 1.8)]
        for i in range(4): K += [pt(Wq[0], pi_[i])] + [pt(q, pr[i]) for q in Wq] + [pt(Wq[-1], pi_[i])]
        for i in range(3): f += [(n_ * i + j, n_ * i + j + 1, n_ * (i + 1) + j + 1, n_ * (i + 1) + j) for j in range(n_ - 1)]
        K = np.array(K) * m; w = np.cross(K[f[1][1]] - K[f[1][0]], K[f[1][2]] - K[f[1][0]])
        if w[2] < 0: f = [q[::-1] for q in f]
        p = p + Piece().ajoute(K, f, [[(1300 + 4 * (i % (n_ - 1)) + (g in (1, 2)) * math.dist(K[q[0]], K[q[1]]), 3 * (i // (n_ - 1)) + (g > 1) * math.dist(K[q[1]], K[q[2]])) for g in range(4)] for i, q in enumerate(f)], NOIR)
''' + s[b:]
# ventilateur : tient dans son puits
r('''    p = rv([(104, 110.8), (111, 110.8), (111, 60), (120, 50), (120, 0)], 28, ALU); n = 20''', '''    p = rv([(110.9, 104), (110.9, 60), (120, 50), (120, 0)], 20, ALU); n = 18''')
# réservoir : les bouts sont donnés par les seuls plans en dépouille, coins du bas arrondis
r('''FD, -188 * m, 182 * m, .03); f = C.inter(''', '''FD, -215 * m, 215 * m, .03); f = C.inter(''')
r('''haut = [(259.6, 0), (265, 0), (277, 0), (296, 0), (308.2, 0), (311.2, 1), (362.8, 1), (365.8, 0), (376, 0), (386, 0), (396, 0), (408, 0), (420, 0), (429, 0), (434.4, 0)]''', '''haut = [(258.6, 0), (264, 0), (274, 0), (290, 0), (308.2, 0), (311.2, 1), (362.8, 1), (365.8, 0), (386, 0), (396, 0), (408, 0), (420, 0), (429, 0), (434.4, 0)]''')
r('''R = [u(R[0], 3.5, 257.0)] + R''', '''R = [u(R[0], 5.0, 257.0)] + R''')
# pattes, bouchon
r('''14, "caoutchouc_noir", rp((x, 0, z), HAUT))''', '''10, "caoutchouc_noir", rp((x, 0, z), HAUT))'''); r('''(136, 14), (136, 0)], 14, "caoutchouc_noir"''', '''(136, 14), (136, 0)], 12, "caoutchouc_noir"''')
r('''p = an(Q, [(0, 428), (0, 443.4), (2.0, 445.5)], PLAST, M, bouts=(True, True))''', '''p = an(Q, [(0, 428), (0, 443.4), (2.0, 445.5)], PLAST, M, bouts=(False, True))''')
# filtre à air : arête du haut arrondie à 45 degrés, 5 mm sous le pan du capot ; molette à la cote du plan (189,5)
a = s.index("def filtre_air():"); b = s.index("SORTIE = (.5505")
s = s[:a] + '''def filtre_air():
    """boîtier de filtre à air : embase d'aluminium, couvercle grenu à molette dont l'arête haute suit le pan du capot, prise d'air basse"""
    c = lambda y0, y1, r, d=0.0: cd(rect(168 - 2 * d, y1 - y0, r, -9, (y0 + y1) / 2, 30))
    p = an(c(249.5, 438, 13), [(4, 76), (4, 98), (0, 99.5), (0, 107)], ALU, FD, bouts=(True, False)); R = []
    for x, haut, d in ((106.6, 435.4, 1), (143.0, 435.4, 1), (157.5, 421.0, 1), (170.0, 408.5, 2.5), (176.0, 398.0, 6), (178.0, 390.0, 11)): R.append([(-x, y, z) for z, y in rect(168 - 2 * d, haut - 309 - (d - 1), 13, -9, (haut + 309 + (d - 1)) / 2, 30)])
    p = p + peau(R, PLAST, bouts=(False, True))
    p = p + an(c(251, 311, 9, 1), [(0, 106.6), (0, 177), (3, 181.4)], PLAST, FD, bouts=(False, True)) + an(cd(rect(40.4, 55, 5, 9.4, 281, 45)), [(0, 180.8), (0, 184), (1.6, 185.4)], PLAST, FD, bouts=(False, True))
    for z in (-60, 40): p = p + bo(-99, -80, 436, 440.6, z - 11, z + 11, ALU)
    M = rp((-176.6, 370.0, -5.4), DROITE); return p + rv([(0, 27), (3.6, 25.4), (3.6, 21.5), (9.4, 20.0), (9.4, 0)], 16, PLAST, M, seuil=50) + an([(-3, -17), (3, -17), (6.5, 0), (3, 17), (-3, 17), (-6.5, 0)], [(0, 9), (0, 12), (1, 12.9)], PLAST, M, bouts=(False, True))


''' + s[b:]
# pot : 5 mm sous le pan ; sortie plus simple
r('''q = lambda a, r=56.0:''', '''q = lambda a, r=54.0:'''); r('''"""protège-pot en deux coquilles''', '''"""protège-pot en deux coquilles''')
r('''rv([(-6, 21), (4, 21), (8, 16), (23, 16), (23, 13.4), (6, 13.4)], 18, "acier_chaud", rp(BOUT_POT, SORTIE), seuil=40)''', '''rv([(-6, 21), (4, 21), (8, 16), (23, 16), (23, 13.4)], 14, "acier_chaud", rp(BOUT_POT, SORTIE), seuil=40)''')
r('''p = rv([(426, 16), (433, 16), (433, 19), (438.8, 18.8), (440, 17), (440, 15), (437.6, 14.2), (437.6, 0)], 20, "gb_orange", M, seuil=50)''', '''p = rv([(426, 16), (433, 16), (433, 19), (438.8, 18.8), (440, 16.6), (437.6, 14.2), (437.6, 0)], 16, "gb_orange", M, seuil=50)''')
r('''(110, 20.6), (110, 0)], 16, "teflon", M, seuil=50)''', '''(110, 20.6), (110, 0)], 14, "teflon", M, seuil=50)'''); r('''(96, 26.2), (96, 24.0)], 16, "gb_zingue", M)''', '''(96, 26.2), (96, 24.0)], 14, "gb_zingue", M)''')
r('''((D_POMPE, 5.6, (10, -9)), (D_RESERVOIR, 6.0, (11, -21)), (D_RETOUR, 5.4, (10, -10)))''', '''((D_POMPE, 5.6, (10, -9)), (D_RESERVOIR, 6.0, (11, -21)), (D_RETOUR, 5.4, (-10,)))''')
r('''(43.4, 12.6), (43.4, 5), (50, 5), (50, 0)], 14, "gb_sombre", M, seuil=50)''', '''(43.4, 12.6), (43.4, 5), (50, 5), (50, 0)], 12, "gb_sombre", M, seuil=50)''')
r('''(-58, 27), (-53, 31.6), (-39, 31.6)], 20, ALU''', '''(-58, 27), (-53, 31.6), (-39, 31.6)], 18, ALU'''); r('''(-39.2, 32.4), (49, 32.4)], 20, NOIR, M)''', '''(-39.2, 32.4), (49, 32.4)], 18, NOIR, M)'''); r('''(66, 35), (76, 35)], 20, ALU''', '''(66, 35), (76, 35)], 18, ALU''')
r('''(61, 17), (75, 15)], 14, "gb_zingue", S)''', '''(61, 17), (75, 15)], 13, "gb_zingue", S)'''); r('''(-5.6, 16.4), (2, 17)], 14, PLAST, S''', '''(-5.6, 16.4), (2, 17)], 13, PLAST, S''')
r('''pose(v_creuse(6, n=8), [((145.7, y, -99.4), ARRIERE) for y in (388, 296)] + [((-13.3, 381, -71.8), ARRIERE), ((15, 332.3, -71.8), ARRIERE)])''', '''pose(v_hex(6), [((145.7, y, -99.4), ARRIERE) for y in (388, 296)] + [((-13.3, 381, -71.8), ARRIERE), ((15, 332.3, -71.8), ARRIERE)])''')
open(p, "w", encoding="utf8").write(s)
