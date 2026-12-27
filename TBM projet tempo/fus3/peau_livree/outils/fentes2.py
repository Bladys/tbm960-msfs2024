import sys; W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/"; sys.path.insert(0,W+"fus3/peau_livree/src")
import numpy as np, decoration as D
z=np.load(sys.argv[1]); R,nom,bd=z["R"],z["nom"],z["bords"]; C=D.couleur(R[:,:3].astype(np.float32),.05)[0]; noir=C.max(1)<.05
for b in range(len(bd)):
    m=R[:,5]==b
    if not m.any(): continue
    print("== %s : %d rayons sous la peau"%(bd[b],m.sum()))
    for k in np.unique(R[m,4]).astype(int):
        q=m&(R[:,4]==k); X=R[q]
        if q.sum()>=3: print("   %-46s %5d, noir %.2f, prof %.2f a %.2f, y %.1f..%.1f a %.1f..%.1f"%(nom[k],q.sum(),noir[q].mean(),X[:,3].min(),X[:,3].max(),X[:,1].min(),X[:,1].max(),X[:,2].min(),X[:,2].max()))
