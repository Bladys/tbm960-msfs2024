# ajoute les voiles noirs ; argument : fichier a modifier
import sys
F = sys.argv[1]; b = open(F, "rb").read(); crlf = b"\r\n" in b; s = b.decode("utf-8").replace("\r\n", "\n")
def une(a, n):
    global s
    assert s.count(a) == 1, (s.count(a), a[:80]); s = s.replace(a, n)
une('"""Cone d\'helice : coque decoupee, vis, cloison avant. Repere helice (z vers le nez), pouces."""', '"""Cone d\'helice : coque decoupee, vis, cloison avant, voiles interieurs. Repere helice (z vers le nez), pouces."""')
une('''def cloison_avant():
    """Cloison avant : disque allege qui centre le cone sur le bandeau du cylindre [E]."""
''', '''ANGLE_VOILE = 25.5                       # deg apres chaque pale : seul secteur que ni les pieds ni les contrepoids ne balaient de -9,3 a 86,1 deg


def voiles():
    """Cinq voiles noir mat entre les pales, du moyeu a la coque et de la cloison arriere a l'avant des decoupes : sans eux, la vue entrait par une decoupe,
    passait par-dessus le moyeu et ressortait par la voisine ; en photo l'interieur est noir. Un tronc de cone au ras du moyeu ne suffit pas : la corde
    d'une decoupe a l'autre passe entre 5,9 et 8,5 in de l'axe. Jeux : pales et contrepoids .67, moyeu .18, coque .05, cloison arriere .05 [E]."""
    rc = lambda a: float(C.rayon_cone(a)) - C.E_CONE - .10
    q = [(6.50, -2.55), (6.72, -2.74), (7.72, -2.77), (8.02, -2.81), (8.24, -3.01), (8.42, -3.24), (8.62, -3.52), (8.82, -3.79), (9.06, -3.97), (9.42, -4.10), (9.42, -3.00)]
    v = extrusion(q + [(rc(a), a) for a in (-2.90, -2, -1, 0, 1, 2, 2.35)] + [(6.50, 2.35)], -.025, .025, (), "caoutchouc")
    v.uv = [[(.3 * x, .3 * y) for x, y in u] for u in v.uv]        # noir uni : peu de place dans l'atlas, les cinq voiles se superposent
    v = v.T(rot("X", 90))                                          # profil (R, a) dans un plan passant par l'axe
    return somme([v.T(rot("Z", th + ANGLE_VOILE)) for th in C.THETA_PALES])


def cloison_avant():
    """Cloison avant : disque allege qui centre le cone sur le bandeau du cylindre [E], et les voiles interieurs, qui partent avec le cone."""
''')
une('''        p = p + tube(-.10, .035, .60, .635, 20, "alu_brut", .01).T(tra(*polaire(4.58, 22.5 + 45 * i), a0))
    return p
''', '''        p = p + tube(-.10, .035, .60, .635, 20, "alu_brut", .01).T(tra(*polaire(4.58, 22.5 + 45 * i), a0))
    return p + voiles()
''')
compile(s, F, "exec"); open(F, "wb").write((s.replace("\n", "\r\n") if crlf else s).encode("utf-8")); print("ecrit", F.split("/")[-1], "crlf" if crlf else "lf")
