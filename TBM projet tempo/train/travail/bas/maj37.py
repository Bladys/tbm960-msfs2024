p = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_bas.py"; s = open(p, encoding="utf-8").read()
def r(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:140]); s = s.replace(a, b)
r("(Y1F + .30, 1.67), (Y1F + .30, 0)], AXEY, 36),", "(Y1F + .30, 1.67), (Y1F + .30, 0)], AXEY, 36), foret([(Y1F - .55, 0), (Y1F - .55, RT + .02), (Y1F, RT + .02), (Y1F, 0)], AXEY, 24),")
r("(Y0F - .3, 1.05), (Y0F + .10, 1.05), (Y0F + .10, 0)], AXEY, 32),", "(Y0F - .3, 1.05), (Y0F + .30, 1.05), (Y0F + .30, 0)], AXEY, 32),")
open(p, "w", encoding="utf-8").write(s); print("ok", len(s.splitlines()))
