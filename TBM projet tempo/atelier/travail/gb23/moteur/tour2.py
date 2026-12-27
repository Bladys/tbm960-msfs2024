"""tour 2 : photo du dessus, croisements internes, faces ouvertes"""
import sys
D = sys.argv[1]
def ouvre(n):
    global s, nom
    nom = D + "/" + n; s = open(nom, encoding="utf8").read()
def ferme(): open(nom, "w", encoding="utf8").write(s)
def r(a, b, n=1):
    global s
    assert s.count(a) == n, (nom, s.count(a), a[:100]); s = s.replace(a, b)
ouvre("part2.py")
# volute : puits un peu plus petit que la face avant ; lobe du démarreur hors du puits
r('''    n = 36; r = 108.5; t =''', '''    n = 36; r = 100.5; t =''')
r('''    L = [(96, 250), (96, 150), (124, 132),''', '''    L = [(96, 250), (101, 160), (124, 132),''')
# ventilateur
r('''    p = rv([(110.9, 104), (110.9, 60), (120, 50), (120, 0)], 20, ALU)''', '''    p = rv([(110.9, 98), (110.9, 60), (120, 50), (120, 0)], 20, ALU)'''); r('''((61, 0.0), (102.5, .16))''', '''((61, 0.0), (97.0, .16))''')
# lanceur : une seule tranche par fente, celle que voit une personne debout ; bout net des prolongements
r('''    # tranches des fentes, 2,4 mm de tôle : bord extérieur (tourné vers l'avant) et deux petits côtés ; le bord intérieur regarde l'arrière et ne se voit jamais''', '''    # tranche des fentes, 2,4 mm de tôle : celle qui regarde vers le haut, visible pour une personne debout (bord intérieur en haut du disque, bord extérieur en bas)''')
a = s.index("            for a, b in [((j, i), (j + 1, i))] + (["); b = s.index("                A, B_ = I(*a), I(*b); w = math.dist(V[A], V[B_])")
s = s[:a] + '''            for a, b in ([((j + 1, i + 1), (j, i + 1))] if math.sin(th[j] * PI / 180) > -.1 else [((j, i), (j + 1, i))]):
''' + s[b:]
r('''pr = prof[:3] + [(fin_, _cone(fin_) - .3)]; pi_ = bas[:3] + [(fin_ - 1.4, _cone(fin_ - 1.4) - 1.8)]''', '''pr = prof[:3] + [(fin_ + .9, _cone(fin_) + .45), (fin_ + 1.2, _cone(fin_) - 2.4)]; pi_ = bas[:3] + [(fin_ - 1.4, _cone(fin_ - 1.4) - 1.8)] * 2''')
r('''        for i in range(4): K += [pt(Wq[0], pi_[i])]''', '''        for i in range(5): K += [pt(Wq[0], pi_[i])]''')
r('''        for i in range(3): f += [(n_ * i + j, n_ * i + j + 1, n_ * (i + 1) + j + 1, n_ * (i + 1) + j) for j in range(n_ - 1)]''', '''        for i in range(4): f += [(n_ * i + j, n_ * i + j + 1, n_ * (i + 1) + j + 1, n_ * (i + 1) + j) for j in (range(n_ - 1) if i < 3 else range(1, c))]''')
r('''(1300 + 4 * (i % (n_ - 1)) + (g in (1, 2)) * math.dist(K[q[0]], K[q[1]]), 3 * (i // (n_ - 1)) + (g > 1) * math.dist(K[q[1]], K[q[2]]))''', '''(1300 + 4 * i + (g in (1, 2)) * math.dist(K[q[0]], K[q[1]]), (g > 1) * math.dist(K[q[1]], K[q[2]]))''')
# réservoir : coin bas droit du chariot coupé en biais (photo de face), logement du goujon arrière gauche creusé dans le dessus (photo du dessus)
r('''C.plan(P3((-177, 362, 0)), (-.9984, .056, 0)), r=1.0)''', '''C.plan(P3((-177, 362, 0)), (-.9984, .056, 0)), C.plan(P3((-179, 318, 0)), (-.891, -.453, 0)), r=1.0)''')
r('''FIX_AR = [(-46, 64), (65, 62)]      # fixations avant (x, y, rayon de la niche) ; pattes arrière (x, z)''', '''FIX_AR = [(-57, 64.5, 429), (62, 92, 422)]      # fixations avant (x, y, rayon de la niche) ; goujons arrière (x, z, portée)''')
r('''tra(x * m, y * m, 0))) for x, y, r in FIX_AV]
''', '''tra(x * m, y * m, 0))) for x, y, r in FIX_AV] + [t(ex(ch(rect(33, 40, 9, 62, 88, 30)), 418, 445, PLAST, M=FH))]
''')
r('''o.data.set_sharp_from_angle(angle=math.radians(35)); return o''', '''o.data.set_sharp_from_angle(angle=math.radians(48)); return o''')
r('''    """bossage de la fixation avant droite, deux pattes arrière sous les goujons, rondelles de caoutchouc"""''', '''    """bossage de la fixation avant gauche, patte arrière droite, rondelles de caoutchouc des goujons"""''')
r('''    for x, z in FIX_AR: p = p + bl(ch([(x - 19, z + 24), (x - 15, z - 8), (x - 8, z - 15), (x + 8, z - 15), (x + 15, z - 8), (x + 19, z + 24)]), 418, 425.6, 1.4, PLAST, M=FH) + rv([(425, 12.4), (429, 12.4), (429, 0)], 10,''', '''    x, z, _ = FIX_AR[0]; p = p + bl(ch([(x - 18, z + 24), (x - 18, z - 4), (x - 9, z - 11.5), (x + 8, z - 11.5), (x + 17, z - 4), (x + 19, z + 24)]), 418, 425.6, 1.4, PLAST, M=FH)
    for x, z, y in FIX_AR: p = p + rv([(y - 4, 12.4), (y, 12.4), (y, 0)], 10,''')
r('''[((x, 429, z), HAUT) for x, z in FIX_AR]''', '''[((x, y, z), HAUT) for x, z, y in FIX_AR]''')
# embase du filtre fermée devant ; cylindre plus étroit, pour laisser monter le tuyau d'injection
r('''[(4, 76), (4, 98), (0, 99.5), (0, 107)], ALU, FD, bouts=(True, False)); R = []''', '''[(4, 76), (4, 98), (0, 99.5), (0, 107)], ALU, FD); R = []''')
r('''    p = bo(-77, 24, 240, 349, -58, 60, NOIR, 3) + bo(-74, 20, 348, 372, -52, 54, ALU, 3) + bo(16, 67, 322, 402, -43, 62, ALU, 4)''', '''    p = bo(-65, 24, 240, 349, -58, 60, NOIR) + bo(-74, 20, 348, 372, -52, 54, ALU) + bo(16, 66, 322, 402, -43, 62, ALU, 4)''')
r('''p = p + bo(-64 if y > 300 else -72, 14, y''', '''p = p + bo(-64 if y > 300 else -52, 14, y''')
# injection : pompe sur le pan coupé du carter (plan, vue de droite), bride losange du porte-injecteur tournée comme sur la photo
a = s.index("def injection():"); b = s.index("FILTRE = (-173.0")
s = s[:a] + '''BIAIS = np.array((-math.sqrt(.5), math.sqrt(.5), 0)); PIED_POMPE = np.array((-125.5, 227.5, 0.0)); BI = (9.3, 12.4)      # normale du pan coupé, pompe ; demi-écart des goujons du porte-injecteur (x, z)


def injection():
    """refoulement de la pompe sur le pan coupé du carter, tuyau d'acier haute pression, porte-injecteur tenu par sa bride losange, raccord d'arrivée du gazole"""
    M = rp(PIED_POMPE, BIAIS, (0, 0, 1)); p = ex(enveloppe([(0, 0, 13), (26, 0, 7), (-26, 0, 7)], 6), -1, 5, ALU, M=M) + rv([(4, 11.5), (10, 11.5), (10, 0)], 10, "gb_zingue", M) + rv([(9, 7.6), (16, 7.6), (16, 0)], 6, "gb_zingue", M, seuil=20)
    p = p + rv([(-1, 8.6), (5, 8.6), (5, 0)], 6, "gb_zingue", rp(PIED_POMPE + (4, 4, 45), BIAIS), seuil=20)
    x, z = INJ; M = tra(x * m, 0, z * m) @ FH; p = p + ex(enveloppe([(0, 0, 13), (BI[0], -BI[1], 8), (-BI[0], BI[1], 8)], 8), 404, 409, "gb_zingue", M=M) + rv([(400, 10), (418, 10), (418, 8), (427, 8), (427, 0)], 10, "acier_usine", M)
    d = np.array((-.93, 0, .37)); t = np.array((x, 413, z)) + d * 8; f = t + d * 9; p = p + rv([(0, 6.8), (10, 6.8), (10, 2.4)], 6, "gb_zingue", rp(t, d), seuil=20); e = PIED_POMPE + BIAIS * 15
    return p + balaye(coude(np.array([e, e + BIAIS * 7 + (0, 0, 3), (-117, 245.4, 22), (-71, 245.4, 67), (-71, 409, 67), (27.5, 410.5, 67), (27.5, 412.8, 17), f]) * m, [q * m for q in (4, 9, 12, 14, 14, 9)], 31), 2.6 * m, 5, "gb_zingue", bouts=False)


''' + s[b:]
r('''[((INJ[0], 409, INJ[1] + s * 15.5), HAUT) for s in (-1, 1)]''', '''[((INJ[0] + s * BI[0], 409, INJ[1] + s * BI[1]), HAUT) for s in (-1, 1)]''')
r('''[((INJ[0], 413, INJ[1] + s * 15.5), HAUT) for s in (-1, 1)]''', '''[((INJ[0] + s * BI[0], 413, INJ[1] + s * BI[1]), HAUT) for s in (-1, 1)]''')
# durite du réservoir : 5 mm plus bas, elle ne touche plus le fond ; coude du réservoir
r('''(-140, 238, 151), (-112, 245, 153), (-72, 248.5, 152), (-50, 249, 152)]''', '''(-140, 236.5, 151), (-112, 240.5, 153), (-72, 242.5, 152), (-50, 243.5, 152)]''')
r('''rv([(-4, 9), (6, 9), (8, 7.4), (24, 7.4)], 10, PLAST, rp((-56, 250, 152), (.96, .28, 0)))''', '''rv([(-4, 9), (6, 9), (8, 7.4), (34, 7.4)], 10, PLAST, rp((-56, 243.5, 152), (.90, .43, 0)))''')
# solénoïde fermé par son bloc ; anneau de levage 3,5 mm vers la droite du chariot, dégagé du pot et de la garniture du capot
r('''(58, 19.4), (61, 17), (75, 15)], 13''', '''(58, 19.4), (61, 17), (72, 15)], 13''')
r('''    c = (54.8, 454.7); C_ = [(39, 412), (71, 412)] + [(c[0] + 16.4 * math.cos(t), c[1] + 16.4 * math.sin(t)) for t in np.linspace(0, PI, 13)]''', '''    c = (51.3, 455.6); C_ = [(35.8, 412), (66.8, 412)] + [(c[0] + 15.5 * math.cos(t), c[1] + 15.5 * math.sin(t)) for t in np.linspace(0, PI, 13)]''')
r('''bo(39, 71, 400, 413, 38, 56.4, "gb_zingue")''', '''bo(35.8, 66.8, 400, 413, 38, 56.4, "gb_zingue")''')
ferme()
ouvre("part3.py")
r('''_flasque(21.6, 30, (True, False))
    for x, y in ((93.4, -27), (-93.4, -27), (34.2, 91.6), (-34.2, 91.6)): p = p + rv([(-95, 3.2), (22, 3.2)], 6, "gb_zingue", AXE_ALT @ tra(x * m, y * m, 0)) + v_hex(5.4, h=.8).T(AXE_ALT @ rp((x, y, 30), AVANT))
''', '''_flasque(21.6, 30, (True, True)) + somme([v_hex(5.4, h=.8).T(AXE_ALT @ rp((x, y, 30), AVANT)) for x in (-84, 84) for y in (-64, 64)])
''')
r('''profilé à ailettes, flasques, quatre tirants, plaque rivée''', '''profilé à ailettes, flasques et leurs quatre vis, plaque rivée''')
r('''rv([(34, 78), (60, 78)], 14, "noir_mat")''', '''rv([(31, 88), (62, 88)], 18, "noir_mat")''')
r('''rv([(0, r * .6), (1.6, r + 1.4), (15, r + 1.4), (15.4, r - .3)], 7''', '''rv([(0, 0), (1.6, r + 1.4), (15, r + 1.4), (15.4, r - .3)], 7''')
r('''    return p + somme([rv([(49, 4), (69, 4), (69, 0)], 7, CUIV, M @ tra(s * 11.5 * m, 0, 0)) for s in (-1, 1)])''', '''    p = p + somme([cable([(x + s * 7, 377, a + 23), (x + s * 6.6, 377, a + 32), (x + s * 5, 371, a + 40), (x + s * 4, 368, a + 46)], 1.9, "gb_rouge" if s > 0 else "gb_gaine", 5, 40) for s in (-1, 1)])      # commande de la bobine, depuis la boîte à bornes
    return p + somme([rv([(49, 4), (69, 4), (69, 0)], 7, CUIV, M @ tra(s * 11.5 * m, 0, 0)) for s in (-1, 1)])''')
r('''(-55, 386, -310), (-34, 385, -256), (-10, 401, -202), tuple(s)]''', '''(-57, 387, -310), (-46, 385, -262), (-18, 397, -204), tuple(s)]''')
r('''(-150, 415, -120.5), (-150, 424, -120)]''', '''(-150, 413, -120), (-150, 424, -120)]'''); r('''gaine([(6, 395, -56), (4.6, 402, -57), (1.2, 412, -59.4), (0, 424, -60)]''', '''gaine([(5.4, 394, -56), (3.4, 402, -57.8), (.3, 410, -60), (0, 416, -60), (0, 424, -60)]''')
a = s.index('''cable([(-62, 300, -182),'''); b = s.index("    # sécurité de température")
s = s[:a] + '''cable([(-62, 300, -182), (-62, 300, -206), (-55, 302, -234), (-40, 307, -250), (-26, 311, -254)], 5.4, bt) \\
        + somme([cable([(-28, 311, -254), (x - 9, 314, -254), (x, 315, a0)], 2.3, bt, 5, 30) for x in X_RED[:3]]) + cable([(X_RED[3], 315, a0), (46, 318, -253), (40, 342, -258), (30, 380, -230), (12, 404, -190), (cx - 6.5, h_c - 1, ca - 13), (cx - 11.5, h_c + 3, ca - 3)], 4.4, "gb_rouge") \\
        + cable([(X_RED[4], 315, a0), (66, 318, -254), (76, 338, -254), (76, 361, -224), (72, 369.5, ba - 12), (72, 370, ba)], 4.4, bt) + v_hex(5).T(rp((72, 368, ba), HAUT))
''' + s[b:]
r('''(-41, 394, 118), (-34, 379, 90), (-24, 374, 50), (-20, 373, 22), (-18, 369, -6), (-18, 368, -22)], 3.2, bt)''', '''(-37, 394, 118), (-22, 380, 90), (-6, 374.5, 50), (0, 373.5, 24), (2, 369, -4), (2, 368, -22)], 3.2, bt) + rv([(0, 6.4), (3.4, 5.2), (3.4, 3)], 8, "caoutchouc_noir", rp((2, 368, -20), AVANT))''')
r('''etoupe((2, 368, -20), AVANT, 3.4, 7) + cable([(2, 368, -3), (0, 369, 6), (-10, 373, 26), (-36, 372.5, 62), (-72, 362, 94),''', '''etoupe((-20, 368, -20), AVANT, 3.4, 7) + cable([(-20, 368, -3), (-21, 370, 8), (-26, 374, 26), (-45, 372, 60), (-76, 361, 94),''')
ferme()
ouvre("fin2.py")
r('''profilé d'aluminium à ailettes, quatre tirants, plaque, boîte à bornes et pied''', '''profilé d'aluminium à ailettes, plaque, boîte à bornes et pied''')
r('''    LIGNES[:] = [dict(genre="joint", largeur=.05, P=[tuple((ME @ np.r_[p * m, 1])[:3]) for p in P])]''', '''    c = np.array([(-17, 435.4, 44), (-20, 435.4, 34), (-19.5, 435.4, 24), (-15.5, 435.4, 14.5), (-8, 435.4, 8.6), (0, 435.4, 6.6), (6, 435.4, 7.4)], float)      # bord du creux autour du bouchon d'huile (photo du dessus)
    LIGNES[:] = [dict(genre="joint", largeur=e, P=[tuple(float(v) for v in (ME @ np.r_[p * m, 1])[:3]) for p in Q]) for e, Q in ((.05, P), (.06, c))]''')
ferme()
