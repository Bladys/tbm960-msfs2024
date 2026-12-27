p = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_bas.py"; s = open(p, encoding="utf-8").read()
def r(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:140]); s = s.replace(a, b)
r("[.05, .30, 0, 0, .06, .08, .10, .10] + [.30] * 7 + [.10, .10, .08, .06, 0, 0, .20, .10, .08]", "[.05, .30, 0, 0, 0, .06, .08, .10, .10] + [.30] * 7 + [.10, .10, .08, .06, 0, 0, 0, .20, .10, .08]")
open(p, "w", encoding="utf-8").write(s); print("ok", len(s.splitlines()))
