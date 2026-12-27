p = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_bas.py"; s = open(p, encoding="utf-8").read()
def r(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:140]); s = s.replace(a, b)
r("C = [(1.905, .38), (1.94, 1.55),", "C = [(1.905, .47), (1.94, 1.55),"); r("[(-1.885, 1.47), (-1.89, .38), (-1.26, .38)]", "[(-1.885, 1.47), (-1.89, .47), (-1.26, .47)]"); r("if q[1] > .70] + [(1.26, .38)]", "if q[1] > .70] + [(1.26, .47)]")
r(".14 - .085 * np.clip((1.34 - np.abs(x)) / .12, 0, 1)", ".14 - (0 if haut else .085) * np.clip((1.34 - np.abs(x)) / .12, 0, 1)"); r("plus vifs sur le dessus du compas superieur et autour du passage entre les pieds [P]", "plus vifs sur le dessus du compas superieur et, sur l'inferieur, autour du passage entre les pieds [P]")
open(p, "w", encoding="utf-8").write(s); print("ok", len(s.splitlines()))
