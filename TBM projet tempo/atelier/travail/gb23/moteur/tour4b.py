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
r('''F.append((e, f, f + o, e + o)); U.append([(100 + 3 * s + w, j * .4), (100 + 3 * s, j * .4), (100 + 3 * s, j * .4 + .27), (100 + 3 * s + w, j * .4 + .27)])''',
  '''F.append((f, e, e + o, f + o)); U.append([(100 + 3 * s, j * .4), (100 + 3 * s + w, j * .4), (100 + 3 * s + w, j * .4 + .27), (100 + 3 * s, j * .4 + .27)])''')
ferme()
ouvre("part2.py")
r('''rv([(126.6, r), (103.5, r)], n, "noir_mat", tra(0, AX * m, 0))''', '''rv([(126.6, r), (78, r)], n, "noir_mat", tra(0, AX * m, 0))''')
ferme()
