import sys, traceback; sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/src"); sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src")
import numpy as np, time
import pieces_fus_empennage as E
t=time.time()
try:
    L=E.LIGNES()
    for d in L: P=np.array(d["P"]); s=np.linalg.norm(np.diff(P,axis=0),axis=1); print("%-7s n %3d long %6.1f pas max %.2f  x %.2f..%.2f y %.2f..%.2f a %.2f..%.2f %s"%(d["genre"],len(P),s.sum(),s.max(),P[:,0].min(),P[:,0].max(),P[:,1].min(),P[:,1].max(),P[:,2].min(),P[:,2].max(),"NAN" if not np.isfinite(P).all() else ""))
except Exception: traceback.print_exc(limit=-3)
print("%.1f s"%(time.time()-t))
