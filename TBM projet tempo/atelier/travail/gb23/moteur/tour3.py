"""tour 3 : facette du réservoir, collier du tube d'échappement, faces ouvertes, tranches de la grille, courbes des gros câbles"""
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
r('''celle qui regarde vers le haut, visible pour une personne debout (bord intérieur en haut du disque, bord extérieur en bas)''', '''celle du grand rayon, la seule qui regarde vers l'avant''')
r('''            for a, b in ([((j + 1, i + 1), (j, i + 1))] if math.sin(th[j] * PI / 180) > -.1 else [((j, i), (j + 1, i))]):
                A, B_ = I(*a), I(*b); w''', '''            for A, B_ in [(I(j, i), I(j + 1, i))]:
                w''')
r('''(58, 19.4), (61, 17), (72, 15)], 13''', '''(58, 19.4), (61, 17), (72, 15), (72, 0)], 13''')
r('''C.plan(P3((184, 279, 0)), (.9983, .0587, 0))''', '''C.plan(P3((182.4, 279, 0)), (.9983, .0587, 0))''')
r('''def reservoir():''', '''def bombe(p):
    """coupe chaque quadrilatère gauche selon la diagonale qui bombe vers l'extérieur"""
    F, U, X = [], [], []
    for f, u, k in zip(p.f, p.uv, p.m):
        if len(f) == 4: a, b, c, d = (np.asarray(p.v[i], float) for i in f); s = 0 if (d - a) @ np.cross(b - a, c - a) <= 0 else 1; T_ = [(s, s + 1, s + 2), (s + 2, (s + 3) % 4, s)]
        else: T_ = [range(len(f))]
        for t in T_: F.append(tuple(f[i % 4] for i in t) if len(f) == 4 else tuple(f)); U.append([u[i % 4] for i in t] if len(f) == 4 else u); X.append(k)
    q = Piece(); q.v, q.f, q.uv, q.m = p.v, F, U, X; return q


def reservoir():''')
r('''o = objet(peau(R, PLAST).T(ME), "MOT_RESERVOIR")''', '''o = objet(bombe(peau(R, PLAST)).T(ME), "MOT_RESERVOIR")''')
ferme()
ouvre("part3.py")
r('''_flasque(-103, -94.6, (False, True))''', '''_flasque(-103, -94.6, (True, True))''')
r('''(103, 90), (107, 105), (118.7, 105)], 26, ALU, seuil=50)''', '''(103, 90), (107, 105), (118.7, 105), (118.7, 0)], 26, ALU, seuil=50)''')
r('''    p = balaye(coude(np.array(ECH) * m, [q * m for q in (26, 44, 40)], 25), R_ECH * m, 12, "inox_bleui", bouts=False); (x, a)''', '''    Q = coude(np.array(ECH) * m, [q * m for q in (26, 44, 40)], 25); p = balaye(Q, R_ECH * m, 12, "inox_bleui", bouts=False); (x, a)''')
r('''    return p + rv([(-5, 13.4), (-5, 15.2), (5, 15.2), (5, 13.4)], 12, "gb_zingue", rp((X_T - .4, 252, 187.6), BAS, (-1, 0, 0))) + bo(126, 170, 248, 256, 185, 190, "gb_zingue")''',
  '''    i = int(np.argmax(Q[1:, 1] < 268 * m)); t = Q[i + 1] - Q[i]; c = (Q[i] + t * (268 * m - Q[i, 1]) / t[1]) / m; y, z = c[1], c[2]                                # bride basse : elle suit la pente du tube, une patte vissée sur le carter la tient
    return p + rv([(-5, 13.4), (-5, 15.2), (5, 15.2), (5, 13.4)], 12, "gb_zingue", rp(c, t, (-1, 0, 0))) + bo(129, c[0] - 13, y - 4, y + 4, z - 2.5, z + 2.5, "gb_zingue") + bo(126.6, 129.4, y - 10, y + 6, z - 17, z + 4, "gb_zingue") + v_hex(6).T(rp((129.4, y - 2, z - 9.5), GAUCHE))''')
r('''[tuple(s), (70, 409, -133), (92, 397, -118), (106, 369, -84), (109, 342, -42), (109.5, 323, 8),''', '''[tuple(s), (66, 411, -134), (88, 402, -122), (102, 383, -97), (108, 360, -68), (109.5, 341, -40), (109.5, 323, 8),''')
r('''[tuple(s), (126, 366, -166), (126, 348, -138), (114, 331, -84), (109.5, 328.4, -42),''', '''[tuple(s), (128, 368, -177), (138, 357, -158), (133, 343, -126), (119, 332, -84), (109.5, 328.4, -42),''')
r('''gaine([(5.4, 394, -56), (3.4, 402, -57.8), (.3, 410, -60), (0, 416, -60), (0, 424, -60)]''', '''gaine([(6, 393, -56), (6, 400, -56), (4, 407, -57.4), (.6, 415, -59.6), (0, 424, -60)]''')
ferme()
