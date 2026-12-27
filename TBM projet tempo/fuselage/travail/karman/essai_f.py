import sys, time
sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/src"); sys.dont_write_bytecode=True
import file_attente, numpy as np, pieces_fus_karman as K
for i in (0,1):
    t=time.time(); p=K.ferrure(i,1); print(i, len(p.f), sum(len(f)-2 for f in p.f), "%.1f s"%(time.time()-t)); e={}
    for f in p.f:
        for k in range(len(f)): a=(f[k],f[(k+1)%len(f)]); e[a]=e.get(a,0)+1
    print("aretes sans vis-a-vis", sum(1 for (a,b) in e if (b,a) not in e), "doubles", sum(v>1 for v in e.values()))
