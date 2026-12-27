import sys, numpy as np
D = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fus3/hublots/"; sys.path.insert(0, D); sys.argv = ["x", "x"]
import plan2 as Q
R = {}
for b in (2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13):
    best = []
    for x in (0, .06, .12, .2):
        y = np.arange(0, 1.21, .04); e = np.array([Q.jeu((x, v, 0, 0, b, 0))[0].min() for v in y]); i = int(e.argmax()); g = y[e >= min(e.max() - .02, .1)]; best.append("x %.2f : y %.2f jeu %.2f (%.2f a %.2f)" % (x, y[i], e[i], g.min(), g.max()))
    print(b, " | ".join(best), flush=True)
