P = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_bas.py"
t = open(P, encoding="utf-8").read()


def r(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:90]); t = t.replace(a, b)


# large conge entre le dessous du bras et l'oreille percee
r("""    f = union(f, o, r=.20); f = moins(f, cylindre((1, .43, .82), (3, .43, .82), .115, 0), r=.012)""",
  """    c = [(.50, .25), (.97, .25)] + [(.955 - .20 * math.sin(math.radians(a)), .655 - .20 * math.cos(math.radians(a))) for a in range(0, 91, 10)] + [(.50, .70)]; f = union(f, union(o, prisme(c, PYZ, 1.47, X_PIED[1], .035), r=.02), r=.12)                 # large conge sous le bras [P]
    f = moins(f, cylindre((1, .43, .82), (3, .43, .82), .115, 0), r=.012)""")
open(P, "w", encoding="utf-8", newline="\n").write(t); print("maj66 ok")
