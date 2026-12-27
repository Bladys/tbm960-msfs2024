import sys
D = sys.argv[1]
def ouvre(n):
    global s, nom
    nom = D + "/" + n; s = open(nom, encoding="utf8").read()
def ferme(): open(nom, "w", encoding="utf8").write(s)
def r(a, b, n=1):
    global s
    assert s.count(a) == n, (nom, s.count(a), a[:100]); s = s.replace(a, b)
ouvre("part3.py")
r('''r, r1 = 97.0, 90.0; V, F, U = [], [], []; N = 2 * n''', '''r, r1 = 97.0, 88.0; V, F, U = [], [], []; N = 2 * n''')
r('''    p = B.propre(garde_sens(Piece().ajoute(V, F, U, ALU))) + rv([(31, 91.5), (62, 91.5)], 18, "noir_mat")
    p = p + rv([(62.8, 97), (66, 90), (103, 90),''', '''    for j in range(N):                                                            # face avant de la couronne, fermée jusqu'au tambour
        i = (j + 1) % N; F.append((3 * N + j, 3 * N + i, o + 3 * N + i, o + 3 * N + j)); u0, u1 = [(th[q % N] + 360 * (q // N)) * PI / 180 * r * m + 30 * (j // 8) for q in (j, j + 1)]; U.append([(u0, 63 * m), (u1, 63 * m), (u1, 72 * m), (u0, 72 * m)])
    p = B.propre(garde_sens(Piece().ajoute(V, F, U, ALU))) + rv([(31, 91.5), (62, 91.5)], 18, "noir_mat")
    p = p + rv([(62.5, 90), (103, 90),''')
r('''bo(86, 102, -2.5, 2.5, 64, 106, ALU, 0, rot("Z", 60 * i))''', '''bo(86, 102, -2.5, 2.5, 62, 106, ALU, 0, rot("Z", 60 * i))''')
r('''    """point et direction de la courbe P au premier passage à l'abscisse a"""
    Q = souple(np.array(P, float) * m, .04); i = int(np.argmax((Q[:-1, 2] - a * m) * (Q[1:, 2] - a * m) <= 0)); t = Q[i + 1] - Q[i]; return Q[i] / m, t / np.linalg.norm(t)''',
'''    """point et direction du câble P (tel que cable() le dessine) au premier passage à l'abscisse a"""
    Q = allege(souple(np.array(P, float) * m, .08), 16.0, 5.0); i = int(np.argmax((Q[:-1, 2] - a * m) * (Q[1:, 2] - a * m) <= 0)); t = Q[i + 1] - Q[i]; return (Q[i] + t * (a * m - Q[i, 2]) / t[2]) / m, t / np.linalg.norm(t)''')
r('''enveloppe([(e, 0, R_C + 2.2), (-e, 0, R_C + 2.2)], 6)''', '''enveloppe([(e, 0, R_C + 2.6), (-e, 0, R_C + 2.6)], 6)''')
ferme()
ouvre("part2.py")
r('''(31, 426, 32), (45, 423, 15), (50, 422, 8)]''', '''(31, 425, 32), (45, 421.4, 15), (50, 420.2, 8)]''')
ferme()
