import sys
D = sys.argv[1]; nom = D + "/part2.py"; s = open(nom, encoding="utf8").read()
a = '''fil(D_RETOUR, 5.4, 8, "caoutchouc_noir", 24)'''; assert s.count(a) == 1
s = s.replace(a, '''fil(D_RETOUR, 5.4, 8, "caoutchouc_noir", 15)'''); open(nom, "w", encoding="utf8").write(s)
