"""refonte20 : le conge du pied de l'oreille droite ne deborde plus du contour du bras (bande sombre entiere, bout continu)."""
f = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_direction.py"; t = open(f, encoding="utf-8").read()
def r(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:90]); t = t.replace(a, b)
r("        f = union(f, o, r=.13); trous.append(cylindre((s * xt, yb, z - .6), (s * xt, yb, z + .9), .14, 0))\n        if s < 0:\n", "        f = union(f, o, r=.13); trous.append(cylindre((s * xt, yb, z - .6), (s * xt, yb, z + .9), .14, 0))\n        if s < 0:                                                                             # le conge du pied ne deborde ni du bord avant ni du bout du bras\n            f = inter(f, union(prisme(C, PXZ, 28, y1 + 1, 0), pave(tra(6, 29.5, 0), 9, 4, 9, 0)))\n")
open(f, "w", encoding="utf-8", newline="\n").write(t); print("ok")
