import sys; sys.dont_write_bytecode=True
sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/revue/travail_droite_queue")
from ras import *
M=Modele().geo(); V=M.V; F=M.F
e1,e2=V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]; g=np.cross(e1,e2); ar=np.linalg.norm(g,axis=1)/2; g/=np.maximum(2*ar,1e-12)[:,None]
p=np.array((3.058,28.2,-343.265)); t=np.nonzero((np.linalg.norm(V[F]-p,axis=2)<.02).any(1))[0]
print("triangles qui touchent le sommet :")
for i in t: print(" aire %.3f"%ar[i],"normale face",np.round(g[i],2),"normales aux 3 sommets",np.round(M.NO[F[i]],2).tolist(),"sommets",np.round(V[F[i]],2).tolist())
# grille droite : triangles de la plaque
c=V[F].mean(1); z=(c[:,0]<-5)&(c[:,1]>-12)&(c[:,1]<4)&(c[:,2]<-275)&(c[:,2]>-296); from collections import Counter; print(Counter((M.nds[a],M.mats[b][7:]) for a,b in zip(M.nd[z],M.ma[z])).most_common(12)); d=z&(ar<1.5); print(np.round(c[d].min(0),1),np.round(c[d].max(0),1),d.sum())
