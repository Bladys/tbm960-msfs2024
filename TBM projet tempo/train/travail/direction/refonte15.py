f = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_direction.py"; t = open(f, encoding="utf-8").read()
def r(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:90]); t = t.replace(a, b)
r("ya = Y_BRIDE + 1.40; y = Y_BRIDE + .012;", "ya = Y_BRIDE + 1.40; y = Y_BRIDE + .003;"); r("h = y + .28; p = plaque(C, y, h, .025, fin=\"acier_nu\")", "h = y + .275; p = plaque(C, y, h, .025, fin=\"acier_nu\")")
open(f, "w", encoding="utf-8", newline="\n").write(t); print("ok")
