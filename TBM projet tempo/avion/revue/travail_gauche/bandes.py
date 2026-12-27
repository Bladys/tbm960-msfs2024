import sys, time; sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/revue/travail_gauche")
from ras import *
quoi = sys.argv[1]; S = Scene(); t = time.time()
V = {
 "gh": [("b_h%d" % i, (0, 14, -85 - 48 * i), (1, 0, 0), 52, {}) for i in range(7)],
 "gb": [("b_b%d" % i, (0, -15, -85 - 48 * i), (1, 0, 0), 52, {}) for i in range(4)],
 "ve": [("b_v%d" % i, (0, -20, -90 - 48 * i), (0.0, -1, 0), 56, {}) for i in range(6)],
 "te": [("b_t%d" % i, (0, 30, -90 - 48 * i), (0.0, 1, 0.0), 56, {}) for i in range(5)],
}[quoi]
for n, c, d, l, k in V:
    h = (0, 1, 0) if abs(d[1]) < .9 else ((1, 0, 0) if d[1] < 0 else (1, 0, 0))
    r = vue(S, c, d, l, 1700, .62, haut=h, **k); sauve(r["vu"], n); print(n, "%.0f s" % (time.time() - t), flush=True)
