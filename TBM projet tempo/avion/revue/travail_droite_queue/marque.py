import sys; sys.dont_write_bytecode=True
sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/revue/travail_droite_queue")
from ras import *
M=Modele().geo(); V=M.V; F=M.F; e1,e2=V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]; g=np.cross(e1,e2); ar=np.linalg.norm(g,axis=1)/2; g/=np.maximum(2*ar,1e-12)[:,None]; c=V[F].mean(1)
# triangles du dessus du plan dont une normale de sommet s'ecarte de plus de 25 degres de la face
z=(np.abs(c[:,0])>6)&(np.abs(c[:,0])<92)&(c[:,2]<-335)&(c[:,2]>-383)&(c[:,1]>20)&(c[:,1]<34)&(ar>.03)&(np.abs(g[:,1])>.8); co=(M.NO[F]*g[:,None]).sum(2).min(1); t=np.nonzero(z&(co<.9))[0]; print(len(t),"triangles du plan a normale douteuse")
for i in t[np.argsort(-ar[t])][:14]: print(M.nds[M.nd[i]],M.mats[M.ma[i]][7:],"aire %.2f cos %.2f"%(ar[i],co[i]),np.round(V[F[i]],2).tolist())
v=Vue(M,(50,28,-358),(.15,.75,.6),44,soleil=(-.75,.6,.35),ss=1,largeur=1300); v.quoi([(500,445),(505,449),(496,441),(520,440),(480,440)])
