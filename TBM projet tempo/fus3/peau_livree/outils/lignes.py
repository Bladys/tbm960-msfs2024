"""exerce LIGNES() : la construction brute ne l'appelle pas."""
import sys; W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/"; sys.path.insert(0,W+"fus3/peau_livree/src"); import file_attente
import numpy as np, pieces_fus_peau as PE
L=PE.LIGNES(); print("LIGNES",len(L), {g:sum(1 for d in L if d["genre"]==g) for g in {d["genre"] for d in L}})
for d in L:
    P=np.asarray(d["P"],float)
    if d["genre"]=="joint" and np.ptp(P[:,2])<3 and np.ptp(P[:,1])>4: print("JOINT transversal a %.2f..%.2f  x %.1f..%.1f  y %.1f..%.1f"%(P[:,2].min(),P[:,2].max(),P[:,0].min(),P[:,0].max(),P[:,1].min(),P[:,1].max()))
R=[np.asarray(d["P"],float) for d in L if d["genre"]!="joint"]
for a in (-94.9,-106.4,-146.1,-146.8,-170.5,-274.1,-344.9):
    n=sum(1 for P in R if abs(np.median(P[:,2])-a)<1.2 and np.ptp(P[:,2])<1.5 and np.ptp(P[:,1])>4); print("RIVETS transversaux a moins de 1,2 po de",a,":",n)
