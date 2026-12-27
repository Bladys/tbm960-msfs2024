import sys
f = sys.argv[1]; s = open(f, encoding="utf-8").read()
for a, b in [("([xf + d1, xf + d1 + .26, xc - 1.02, xc - 1.0, xc + 1.0, xc + 1.02, 180, 187, x1 - .02], [6, 13, 13, 4, 4, 13, 13, 13, 13])", "([xf + d1, xf + d1 + .26, 168, 174, 180, 187, x1 - .02], [6, 13, 13, 13, 13, 13, 13])"),
    ("      # la paroi arriere du caisson passe sans coupure derriere la ferrure [M] N2PD\n", "      # la paroi arriere du caisson passe sans coupure derriere la ferrure [M] N2PD\n    p = p + coulee(bande_sp([xc - 1.12, xc + 1.12], [[(47, 12.6), (74.6, 12.6), (74.0, 14.1), (47.6, 14.1)]] * 2), \"caoutchouc_noir\", dec=1950)      # patin noir de 57 mm sous le caisson, au droit de la nervure : tache sombre [M] N2PD, nature [E]\n")]:
    assert s.count(a) == 1, (s.count(a), a[:80]); s = s.replace(a, b)
open(f, "w", encoding="utf-8").write(s)
