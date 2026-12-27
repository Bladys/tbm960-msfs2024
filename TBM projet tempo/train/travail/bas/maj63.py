P = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_bas.py"
t = open(P, encoding="utf-8").read()


def r(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:90]); t = t.replace(a, b)


# epaulement droit devant l'ecrou du genou, compas superieur (photo de cote ndnrym) : face plane a x = .60 jusqu'a LH - .74
r("""    u0, u1, v = L - .615, L - .50, X_TRESSE; bout = [(col, u0), (.12 - v, u0), (.12 - v, L - .69), (-.12 - v, L - .69), (-.12 - v, u1), (g(u1), u1)] if haut else""",
  """    u0, u1, v = L - .615, L - (EPAUL + .012 if haut else .50), X_TRESSE; bout = [(col, u0), (.12 - v, u0), (.12 - v, L - .69), (-.12 - v, L - .69), (-.12 - v, u1), (g(u1), u1)] if haut else""")
r("""    f = moins(f, cylindre((-3, 0, 0), (3, 0, 0), ra + .012, 0), cylindre((-3, L, 0), (3, L, 0), .30, 0))
    if trou:""",
  """    if haut:                                                                                                                           # face d'appui de l'ecrou, fraisee droite jusqu'a l'epaulement du bras [P]
        f = moins(f, prisme(adouci([(-3, L - EPAUL), (oeil[0], L - EPAUL), (oeil[0], L + 1), (-3, L + 1)], [0, .05, 0, 0], 10), np.eye(4), -2, 2, 0), r=.018)
    f = moins(f, cylindre((-3, 0, 0), (3, 0, 0), ra + .012, 0), cylindre((-3, L, 0), (3, L, 0), .30, 0))
    if trou:""")
r("""PASTILLE = (.25, .56, .312) """, """EPAUL = .74                                       # epaulement du compas superieur devant l'ecrou du genou : distance a l'axe [P]
PASTILLE = (.25, .56, .312) """)
open(P, "w", encoding="utf-8", newline="\n").write(t); print("maj63 ok")
r("""+ bout + cote + [(-1.885, 1.47), (-1.89, .47), (-1.26, .47)]""", """+ bout + cote[int(haut):] + [(-1.885, 1.47), (-1.89, .47), (-1.26, .47)]""")
r("""[0] * len(bout) + [.15, .30, 2.0, .7] + [0] * (len(C) - 7 - len(bout)), 9)""", """[0] * len(bout) + [.15, .30, 2.0, .7][int(haut):] + [0] * (len(C) - 7 + int(haut) - len(bout)), 9)""")
open(P, "w", encoding="utf-8", newline="\n").write(t); print("maj63 bis ok")
