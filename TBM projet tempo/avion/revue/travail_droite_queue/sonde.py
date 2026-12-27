import sys, time; sys.dont_write_bytecode=True
sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/revue/travail_droite_queue")
from ras import *
M=Modele().geo()
# triangles du pied de la derive, a gauche, entre a -335 et -344, y 28..32
C=M.V[M.F].mean(1); k=np.nonzero((C[:,0]>1.5)&(C[:,0]<5)&(C[:,1]>28)&(C[:,1]<33)&(C[:,2]<-334)&(C[:,2]>-345)&(M.nds[M.nd]=="FUSELAGE_MESH"))[0]
ar=np.linalg.norm(np.cross(M.V[M.F[k,1]]-M.V[M.F[k,0]],M.V[M.F[k,2]]-M.V[M.F[k,0]]),axis=1)/2
k=k[np.argsort(-ar)][:40]; ar=np.sort(ar)[::-1][:40]
comp=tex("TBM960_EMPENNAGE","COMP"); nor=tex("TBM960_EMPENNAGE","NORM")
for i,s in zip(k,ar):
    f=M.F[i]; g=np.cross(M.V[f[1]]-M.V[f[0]],M.V[f[2]]-M.V[f[0]]); g/=np.linalg.norm(g); uv=M.UV[f].mean(0)[None]
    print("aire %.2f"%s, M.mats[M.ma[i]][7:], "sommets", " ".join("(%.2f %.2f %.2f)"%tuple(p) for p in M.V[f]), "geo %.2f %.2f %.2f"%tuple(g), "norm", " ".join("(%.2f %.2f %.2f)"%tuple(p) for p in M.NO[f]), "comp", np.round(lire(comp,uv)[0,:3],2), "nm", np.round(lire(nor,uv)[0,:3],2))
