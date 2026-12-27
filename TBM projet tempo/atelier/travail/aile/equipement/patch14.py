import os
FD = os.environ["FDW"]
f = FD + "/pieces_aile_equipement.py"; s = open(f, encoding="utf8").read()
def rempl(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:100]); s = s.replace(a, b)
rempl("_BAISSE = table([(-16.5, .24), (-14.2, .11), (-12, .04), (-9.5, 0), (9, 0)])      # la crête s'abaisse à peine au bout, en fonction de z",
      "_BAISSE = table([(-16.5, .24), (-14.2, .10), (-13, .068), (-12, .048), (-11, .026), (-9.8, 0), (9, 0)])      # la crête s'abaisse à peine au bout, en fonction de z [M] ligne d'horizon de F-HEGM, à .01 in près")
rempl("_CONGE = table([(-146, .22), (-137, .35), (-135.6, .35), (-135.1, .04), (-124, .04)])", "_CONGE = table([(-146, .04), (-139, .05), (-137.5, .10), (-136.5, .20), (-135.6, .30), (-135.1, .04), (-124, .04)])      # petit au bout : un grand congé gonfle la langue là où elle rase la peau")
rempl("(3.66, -135.4), (3.12, -136.3), (2.62, -137.3), (2.15, -138.4), (1.72, -139.7), (1.42, -141.0), (1.22, -142.3), (1.10, -143.1), (.80, -143.42)", "(3.60, -135.4), (3.02, -136.3), (2.47, -137.3), (1.92, -138.4), (1.46, -139.7), (1.25, -141.0), (1.12, -142.3), (1.02, -143.1), (.75, -143.42)")
rempl("(-.74, -143.42), (-1.0, -143.1), (-1.10, -142.3), (-1.28, -141.0), (-1.60, -139.7), (-2.03, -138.4), (-2.48, -137.3), (-2.97, -136.3), (-3.50, -135.4)", "(-.70, -143.42), (-.95, -143.1), (-1.03, -142.3), (-1.16, -141.0), (-1.38, -139.7), (-1.82, -138.4), (-2.34, -137.3), (-2.87, -136.3), (-3.44, -135.4)")
rempl("# (X local, a)\n", "# (X local, a) ; bord extérieur [M] F-HEGM, à .05 in près ; côté emplanture [E] d'après le TBM 980 en vol\n")
open(f, "w", encoding="utf8").write(s)
