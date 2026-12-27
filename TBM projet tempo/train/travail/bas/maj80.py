P = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_bas.py"
t = open(P, encoding="utf-8").read()


def r(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:90]); t = t.replace(a, b)


# coulures du nez : plus grosses et mieux assises, pour rester d'un seul tenant
r("boudin([(1.08, 8.55, 3.00), (1.09, 8.38, 2.87), (1.08, 8.255, 2.69)], [.022, .028, .048])", "boudin([(1.072, 8.553, 2.994), (1.080, 8.394, 2.860), (1.077, 8.264, 2.687)], [.035, .037, .052])")
r("boudin([(-1.085, 8.56, 3.00), (-1.095, 8.42, 2.905), (-1.092, 8.31, 2.79)], [.030, .028, .024])", "boudin([(-1.077, 8.564, 2.994), (-1.080, 8.429, 2.896), (-1.076, 8.322, 2.782)], [.037, .036, .032])")
r("(1.2, 8.65, 3.1), 64)", "(1.2, 8.65, 3.1), 88)"); r("(-1.0, 8.65, 3.1), 40)", "(-1.0, 8.65, 3.1), 60)")
open(P, "w", encoding="utf-8", newline="\n").write(t); print("maj80 ok")
