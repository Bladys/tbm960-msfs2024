import sys, time; sys.dont_write_bytecode=True
sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/revue/travail_droite_queue")
from ras import *
M=Modele().geo(); V,F,N=M.V,M.F,M.NO
e1,e2=V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]; g=np.cross(e1,e2); ar=np.linalg.norm(g,axis=1)/2; g=g/np.maximum(2*ar,1e-12)[:,None]
d=(N[F]*g[:,None]).sum(2); mi=d.min(1); ex=np.array(["EMPENNAGE" in m or "FUSELAGE_A" in m or "OUVRANTS" in m for m in M.mats])[M.ma]
L=np.array([np.linalg.norm(e1,axis=1),np.linalg.norm(e2,axis=1),np.linalg.norm(e2-e1,axis=1)]).max(0); larg=2*ar/np.maximum(L,1e-9)
k=np.nonzero((mi<.35)&(ar>.12)&(larg>.12)&ex)[0]; print(len(k),"triangles suspects")
C=V[F].mean(1); k=k[np.argsort(-ar[k])]
for i in k[:110]: print("%-22s %-13s aire %6.2f larg %.2f  x %7.2f y %6.2f a %8.2f  cos %s"%(M.nds[M.nd[i]],M.mats[M.ma[i]][7:],ar[i],larg[i],*C[i],np.round(d[i],2)))
