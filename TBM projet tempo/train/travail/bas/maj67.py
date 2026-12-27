P = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_bas.py"
t = open(P, encoding="utf-8").read()


def r(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:90]); t = t.replace(a, b)


# oreille percee : bord avant presque droit et large conge sous le bras (silhouette de la photo de cote)
r("prisme(enveloppe([(0, 0, .595), (.44, .83, .30)], 40), PYZ, 1.47, X_PIED[1], .035)", "prisme(enveloppe([(0, 0, .595), (.53, .42, .195), (.44, .83, .30)], 40), PYZ, 1.47, X_PIED[1], .035)")
r("f = union(f, o, r=.20); f = moins(f, cylindre((1, .43, .82)", "f = union(f, o, r=.26); f = moins(f, cylindre((1, .43, .82)")
open(P, "w", encoding="utf-8", newline="\n").write(t); print("maj67 ok")
