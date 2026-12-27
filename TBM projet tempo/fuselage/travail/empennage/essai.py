# essai.py : appelle chaque fonction de forme et dit ce qui casse
import sys, traceback; sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/src"); sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src")
import numpy as np, time
import pieces_fus_empennage as E
for n in sys.argv[sys.argv.index("--") + 1:]:
    t = time.time()
    try:
        r = getattr(E, n)(); r = r if isinstance(r, tuple) else (r,)
        for k, p in enumerate(r):
            if hasattr(p, "f"): print("%-18s %d : %5d faces, %5d tri, x %.1f..%.1f y %.1f..%.1f a %.1f..%.1f  %.1f s" % ((n, k, len(p.f), sum(len(f) - 2 for f in p.f)) + tuple(np.stack([p.v.min(0), p.v.max(0)], 1).ravel()) + (time.time() - t,)))
            else: print(n, k, type(p), len(p) if hasattr(p, "__len__") else "")
    except Exception: print("*** " + n); traceback.print_exc(limit=-3)
