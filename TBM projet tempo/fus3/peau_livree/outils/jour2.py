import sys; W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/"; sys.path.insert(0,W+"fus3/peau_livree/src")
import numpy as np, decoration as D, collections
z=np.load(sys.argv[1]); R,nom=z["R"],z["nom"]; C=D.couleur(R[:,:3].astype(np.float32),.05)[0]; noir=C.max(1)<.05
c=collections.Counter()
for k in range(len(nom)):
    m=R[:,4]==k; q=R[m]; print("%-50s %6d rayons, noir %.2f, prof %.2f..%.2f, x %.1f..%.1f y %.1f..%.1f a %.1f..%.1f"%(nom[k],m.sum(),noir[m].mean(),q[:,3].min(),q[:,3].max(),q[:,0].min(),q[:,0].max(),q[:,1].min(),q[:,1].max(),q[:,2].min(),q[:,2].max()))
