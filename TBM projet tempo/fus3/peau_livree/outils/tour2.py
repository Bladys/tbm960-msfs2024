import sys; W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/"; sys.path.insert(0,W+"fus3/peau_livree/src")
import numpy as np, decoration as D, collections
z=np.load(sys.argv[1]); R,nom=z["R"],z["nom"]; F=np.array([n.split("|")[1] for n in nom]); C=D.couleur(R[:,:3].astype(np.float32),.05)[0]; noir=C.max(1)<.05; tot=collections.Counter()
for i,f in enumerate(F): tot[f]+=int((R[:,4]==i).sum())
print(dict(tot)); motifs=sys.argv[2].split(",")
for i in np.argsort(F):
    if not any(m in F[i] for m in motifs): continue
    m=R[:,4]==i; X=R[m]
    if m.sum()>=2: print("%-46s %5d noir %.2f x %.1f..%.1f y %.1f..%.1f a %.1f..%.1f"%(nom[i],m.sum(),noir[m].mean(),X[:,0].min(),X[:,0].max(),X[:,1].min(),X[:,1].max(),X[:,2].min(),X[:,2].max()))
