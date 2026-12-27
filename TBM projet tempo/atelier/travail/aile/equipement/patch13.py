import os
FD = os.environ["FDW"]
f = FD + "/pieces_aile_equipement.py"; s = open(f, encoding="utf8").read()
def rempl(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:100]); s = s.replace(a, b)
rempl("""    x, a, l, h = PLAQ; q = PEAU.point(Decale(x, a, "h")([(0, -l / 2), (0, l / 2), (k * h / 2, -l / 2), (k * h / 2, l / 2)]), .009)
""", """    x, a, l, h = PLAQ; D = Decale(x, a, "h"); e = PEAU.point(D([(0, 0), (.5, 0), (0, .5)])); b = float((e[1] - e[0]) @ (e[2] - e[0]) / ((e[2] - e[0]) @ (e[2] - e[0])))      # b : la corde n'est pas tout à fait perpendiculaire à l'envergure, on redresse le rectangle
    q = PEAU.point(D([(X, Y - b * X) for X, Y in ((0, -l / 2), (0, l / 2), (k * h / 2, -l / 2), (k * h / 2, l / 2))]), .009)
""")
rempl("i = stations(PEAU.point(C1, H), .013, 1.8)", "i = stations(PEAU.point(C1, H), .010, 1.5)")
open(f, "w", encoding="utf8").write(s)
