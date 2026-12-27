"""refonte19 : le bord avant du bras coupe aussi l'oreille droite (plus de decrochement au coin), chanfrein du bossage des galets plus large que la grille."""
f = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_direction.py"; t = open(f, encoding="utf-8").read()
def r(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:90]); t = t.replace(a, b)
r("        f = union(f, prisme(P, repere(O, UZ, UX), z + za, z + zb, .035), r=.13); trous.append(", "        o = prisme(P, repere(O, UZ, UX), z + za, z + zb, .035); o = o if s > 0 else inter(o, prisme(C, PXZ, 28, y1, 0), r=.025)   # le bout coupe du bras droit se prolonge sur l'oreille\n        f = union(f, o, r=.13); trous.append(")
r("bos = cylindre(L(gx, gz, 30.447), L(gx, gz, T0 - .026), .375, .025)", "bos = cylindre(L(gx, gz, 30.447), L(gx, gz, T0 - .026), .375, .055)")
r("q = revolution([(zc - ze + .02, .125), (zc - ze + .02, .15),", "q = revolution([(zc - ze + .09, .125), (zc - ze + .09, .15),")
open(f, "w", encoding="utf-8", newline="\n").write(t); print("ok")
