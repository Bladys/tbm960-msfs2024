import sys; sys.path.insert(0,"H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src")
import numpy as np, pieces6_fente as PF, json
o=json.loads(sys.argv[2])
for k in("RECUL","BORD","BORD_M"): setattr(PF,k,o.get(k,getattr(PF,k)))
if "c" in o:
    import peau as K; a,b=o["c"]
    def cl(x,cote):
        L=K.C("vitre_porte" if cote>0 else "vitre_droite").longueur_mm; d=(np.asarray(x,float)-PF.CENTRE[cote]+L/2)%L-L/2; return PF._s(d,*a)*(1-PF._s(d,*b))
    PF.cloche=cl
if "r" in o:
    a2,b2=o["r"]
    def rc(x,cote):
        L=K.C("vitre_porte" if cote>0 else "vitre_droite").longueur_mm; d=(np.asarray(x,float)-PF.CENTRE[cote]+L/2)%L-L/2; return PF.RECUL*PF._s(d,*a2)*(1-PF._s(d,*b2))
    PF.recul=rc
import pieces6_porte as M
m=M.garniture_haut(); L=[]
for tag in sorted(set(m.T.astype(str))):
    g=m.garde(tag); T=g.triangles(); L.append(dict(nom="G|"+tag,P=g.V[T]*.0254,N=g.N[T],U=np.zeros((len(T),3,2)),col=np.array([.55,.48,.38,1.]) if tag!="noir_mat" else np.array([.02,.02,.02,1.]),ru=.7,alb=None,comp=None,norm=None))
print(sys.argv[1],PF.mesures()); np.savez("H:/TBM 980/TBM 960/TBM projet tempo/refonte/retours_copie6/porte/r2/tfg.npz",pieces=np.array(L,object))
