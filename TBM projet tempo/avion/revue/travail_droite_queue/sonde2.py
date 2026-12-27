import sys; sys.dont_write_bytecode=True
sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/revue/travail_droite_queue")
from ras import *
M=Modele().geo(); V=M.V
for p in ((3.06,28.20,-343.27),(-3.06,28.20,-343.27)):
    k=np.nonzero(np.linalg.norm(V-np.array(p),axis=1)<.02)[0]
    for i in k:
        f=np.nonzero((M.F==i).any(1))[0]; print(i,np.round(V[i],3),"n",np.round(M.NO[i],2),"triangles",len(f),[ (round(float(np.linalg.norm(np.cross(V[M.F[t,1]]-V[M.F[t,0]],V[M.F[t,2]]-V[M.F[t,0]]))/2),4), np.round(V[M.F[t]].mean(0),1).tolist()) for t in f])
# toutes les normales exactement (0,1,0) sur des triangles non horizontaux
e1,e2=V[M.F[:,1]]-V[M.F[:,0]],V[M.F[:,2]]-V[M.F[:,0]]; g=np.cross(e1,e2); ar=np.linalg.norm(g,axis=1)/2; g/=np.maximum(2*ar,1e-12)[:,None]
b=(np.abs(M.NO-[0,1,0]).max(1)<1e-4)[M.F]&(np.abs(g[:,1])<.8)[:,None]; t=np.nonzero(b.any(1)&(ar>.01))[0]; print(len(t),"triangles avec une normale (0,1,0) a tort")
from collections import Counter
print(Counter((M.nds[M.nd[i]],M.mats[M.ma[i]][7:]) for i in t).most_common(12)); 
for i in t[np.argsort(-ar[t])][:14]: print(M.nds[M.nd[i]],M.mats[M.ma[i]][7:],"aire %.2f"%ar[i],np.round(V[M.F[i]].mean(0),1))
