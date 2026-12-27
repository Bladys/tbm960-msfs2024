import sys
D = sys.argv[1]; nom = D + "/part3.py"; s = open(nom, encoding="utf8").read()
def r(a, b, n=1):
    global s
    assert s.count(a) == n, (nom, s.count(a), a[:100]); s = s.replace(a, b)
r('''    return p + cable([(-74, 386, -8), (-73, 385, 2), (-64, 380, 9), (-50, 374, 5), (-41, 369, -10), (-40, 367.5, -24)], 3.4, "gb_gaine", 7)''',
'''    return p + cable([(-74, 386, -8), (-73.5, 385.5, 2), (-66, 383, 10.5), (-54, 379, 10.5), (-46.5, 375.5, 1), (-44.5, 372.6, -12), (-41, 371.6, -22), (-33, 371.4, -27.5)], 3.4, "gb_gaine", 7, 19) + rv([(-.4, 5.2), (3, 5.2), (4, 3)], 6, "caoutchouc_noir", rp((-34, 371.4, -26.8), DROITE), seuil=70)''')
open(nom, "w", encoding="utf8").write(s)
