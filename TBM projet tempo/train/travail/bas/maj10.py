p = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src/pieces_train_bas.py"; s = open(p, encoding="utf-8").read()
def r(a, b, n=1):
    global s
    assert s.count(a) >= 1, a[:100]; s = s.replace(a, b) if n == 0 else s.replace(a, b, n)
r('cylindre((0, Y1F - .13, 0), (0, 12, 0), 1.31, .02), r=.03)', 'cylindre((0, Y1F - .07, 0), (0, 12, 0), 1.335, .02), r=.03)')
r('(Y1F - .15, RT + .006), (Y1F - .15, 1.03), (Y1F - .105, 1.0), (Y1F - .085, .955), (Y1F - .085, RT + .006)]', '(Y1F - .10, RT + .006), (Y1F - .10, 1.045), (Y1F - .066, 1.03), (Y1F - .046, .98), (Y1F - .046, RT + .006)]')
r('.0), .006, 6.0, .4)\n    return coulee([(union(dome', '.0), .004, 6.0, .4)\n    return coulee([(union(dome')
r('(1.1, Y1F, 1.1), 260)]', '(1.1, Y1F, 1.1), 220)]'); r('(1.1, Y0F + .25, 1.1), 600)', '(1.1, Y0F + .25, 1.1), 580)')
r('((4.47, YE + .04, ZE + .97), .48)]', '((4.47, YE + .04, ZE + .97), .48), ((0, 8.92, -1.5), .55)]')
open(p, "w", encoding="utf-8").write(s); print("ok")
