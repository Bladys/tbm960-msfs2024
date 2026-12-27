from raster import *
g = lod("POSTE", 0, PK + "/attachments/Rays/TBM960_Poste/model")
s = Scene([g])
print("poste tri", len(s.X), s.lo.min(0).round(3), s.hi.max(0).round(3))
import collections
for nd in sorted(set(s.node)):
    i = s.node == nd
    lo = s.lo[i].min(0); hi = s.hi[i].max(0)
    if np.prod(np.maximum(hi - lo, .01)) > .01: print("  ", nd, lo.round(2), hi.round(2), int(i.sum()))
