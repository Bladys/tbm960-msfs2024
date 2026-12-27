p = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_bas.py"; s = open(p, encoding="utf-8").read()
def r(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:110]); s = s.replace(a, b)
# le coin de la ceinture de bavure coincide avec celui du flanc : sinon elle passe sous la peau sur 0,2 in
r("C = [(1.885, .38), (1.935, 1.50), (col, D - col)]", "C = [(1.905, .38), (1.94, 1.55), (col, D - col)]")
r("[0, 1.3, .40] + [0] * len(bout) + [.7, 0, 0] + [.12] * (len(arche) - 2) + [0], 13)", "[0, 1.3, .40] + [0] * len(bout) + [.7, 0, 0] + [.12] * (len(arche) - 2) + [0], 9)")
open(p, "w", encoding="utf-8").write(s); print("ok", len(s.splitlines()))
