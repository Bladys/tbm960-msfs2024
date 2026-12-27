import sys
D = sys.argv[1]; nom = D + "/part2.py"; s = open(nom, encoding="utf8").read()
def r(a, b, n=1):
    global s
    assert s.count(a) == n, (nom, s.count(a), a[:100]); s = s.replace(a, b)
r('''(177.5, 135), (182, 116), (182, 96), (180.5, 84), (174, 81)]      # directions des colonnes au bout du réservoir, vues de dessus (x, z)''', '''(177.5, 135), (182, 116)]; DOS = [98.0, 88.5, 82.0]      # colonnes au bout du réservoir, vues de dessus : directions (x, z) en éventail, puis trois colonnes à z constant jusqu'à la face arrière, plane''')
r('''[(100, 112, x - 100, z - 112) for x, z in BOUT] + [(-100, 112, -(x * .975 - 100), z - 112) for x, z in BOUT[::-1]]''', '''[(100, 112, x - 100, z - 112) for x, z in BOUT] + [(100, z, 1, 0) for z in DOS] + [(-100, z, -1, 0) for z in DOS[::-1]] + [(-100, 112, -(x * .975 - 100), z - 112) for x, z in BOUT[::-1]]''')
open(nom, "w", encoding="utf8").write(s)
nom = D + "/part3.py"; s = open(nom, encoding="utf8").read()
r('''(-11, 403.5, -142), (cx - 12, 404, ca)], 4.4, "gb_rouge")''', '''(-11, 403.5, -142), (cx - 12, 404, ca)], 4.4, "gb_rouge", 7, 24)''')
r('''(72, 369.5, ba - 12), (72, 370, ba)], 4.4, bt)''', '''(72, 369.5, ba - 12), (72, 370, ba)], 4.4, bt, 7, 24)''')
open(nom, "w", encoding="utf8").write(s)
