p = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_bas.py"; s = open(p, encoding="utf-8").read()
def r(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:140]); s = s.replace(a, b)
r("cylindre((0, Y0F - 1, 0), (0, Y1F, 0), R_TETE + .001, .20)); a =", "cylindre((0, Y0F - 1, 0), (0, Y1F, 0), R_TETE + .001, .27)); a =")
r("foret([(Y1F - .07, 0), (Y1F - .07, 1.335), (Y1F - .035, 1.335), (Y1F + .30, 1.67), (Y1F + .30, 0)], AXEY, 36), foret([(Y1F - .55, 0), (Y1F - .55, RT + .02), (Y1F, RT + .02), (Y1F, 0)], AXEY, 24),                 # lamage ou se loge le joint racleur en butee",
  "foret([(Y1F - .55, 0), (Y1F - .55, RT + .02), (Y1F - .17, RT + .02), (Y1F - .17, 1.03), (Y1F - .13, 1.03), (Y1F, 1.285), (Y1F + .30, 1.875), (Y1F + .30, 0)], AXEY, 32),                                            # cuvette conique autour du tube, ou se loge le joint racleur en butee [P]")
r("[(Y1F - .10, RT + .006), (Y1F - .10, 1.045), (Y1F - .066, 1.03), (Y1F - .046, .98), (Y1F - .046, RT + .006)]", "[(Y1F - .19, RT + .006), (Y1F - .19, 1.045), (Y1F - .135, 1.035), (Y1F - .115, .985), (Y1F - .115, RT + .006)]")
r("(cordon, (-1.1, Y1F - .2, -1.1), (1.1, Y1F, 1.1), 220)", "(cordon, (-1.1, Y1F - .28, -1.1), (1.1, Y1F - .05, 1.1), 220)")
open(p, "w", encoding="utf-8").write(s); print("ok", len(s.splitlines()))
