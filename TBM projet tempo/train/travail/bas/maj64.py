P = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_bas.py"
t = open(P, encoding="utf-8").read()


def r(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:90]); t = t.replace(a, b)


# 1. la ceinture s'arrete franchement dans le bras, sauf son bord, qui file jusqu'a l'arete de l'epaulement
r("L - (EPAUL + .012 if haut else .50), X_TRESSE;", "L - (EPAUL + .003 if haut else .50), X_TRESSE;")
r("(-.12 - v, L - .69), (-.12 - v, u1), (g(u1), u1)] if haut else", "(-.12 - v, L - .69), (-.12 - v, u1 - .04), (g(u1) + .05, u1 - .04), (g(u1) + .05, u1), (g(u1), u1)] if haut else")
# 2. plaque du dessus : sous la surface du bras, son flanc rentre pour ne pas affleurer la face d'appui de l'ecrou ; 3. plaque du dessous : coupee par cette face
r("f = union(f, prisme(c, np.eye(4), plaque[0], 0, .04), r=.03); z, z1 = wc + AME - .02, plaque[1]", "f = union(f, prisme([(x - .07 * (x < a + .16), y) for x, y in c] if haut else c, np.eye(4), plaque[0], 0, .04), r=.03); z, z1 = wc + AME - .02, plaque[1]")
r("""plaques.append((colonne(c, [(z, 0), (z1 - .034, 0), (z1 - .010, .010), (z1, .034)], ["train_blanc"] * 3), prisme(c, np.eye(4), z, z1, .034)))""",
  """plaques.append((colonne(c, ([(ep[-1] - .035, .04), (ep[-1] - .010, 0)] if haut else [(z, 0)]) + [(z1 - .034, 0), (z1 - .010, .010), (z1, .034)], ["train_blanc"] * (4 if haut else 3)), prisme(c, np.eye(4), z, z1, .034)))""")
open(P, "w", encoding="utf-8", newline="\n").write(t); print("maj64 ok")
