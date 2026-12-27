import sys, re, numpy as np
sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src")
import pieces_train_bas as M, inspect
from collections import Counter
src = inspect.getsource(M.mastic_genou)
def bords(F):
    c = Counter(tuple(sorted((int(t[i]), int(t[(i+1)%3])))) for t in F for i in range(3)); return sum(1 for v in c.values() if v != 2)
r0 = M._reduit
res = []
def r1(V, F, *a, **k): res.append((len(F), bords(F))); return r0(V, F, *a, **k)
M._reduit = r1
for x0 in (".78", ".79", ".80", ".81", ".77", ".7925"):
    for xb in (".868", ".866", ".870"):
        s = src.replace("(.78, y - d", "(%s, y - d" % x0).replace(".868", xb); ns = M.__dict__; exec(s.replace("def mastic_genou", "def mg_"), ns); res.clear(); ns["mg_"](); print("ESSAI", x0, xb, res)
