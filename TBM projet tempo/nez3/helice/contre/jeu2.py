# -*- coding: utf-8 -*-
"""jeux contrepoids / moyeu / cone / pales aux trois pas, maillage livre LOD0"""
import sys; sys.dont_write_bytecode=True
sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/relecture_nez/helice")
from maille import *
from scipy.spatial import cKDTree
def dense(V,T,pas=.06):
    A,B,C=V[T[:,0]],V[T[:,1]],V[T[:,2]]; ar=np.linalg.norm(np.cross(B-A,C-A),axis=1)/2; n=np.maximum(1,np.ceil(ar/pas**2).astype(int)); i=np.repeat(np.arange(len(T)),n); rng=np.random.default_rng(0); u=rng.random((len(i),2)); s=u.sum(1)>1; u[s]=1-u[s]
    N_=np.cross(B-A,C-A); N_/=np.linalg.norm(N_,axis=1)[:,None]+1e-12
    return A[i]+u[:,:1]*(B-A)[i]+u[:,1:]*(C-A)[i],N_[i]
sel=(LOC[:,1]>1.80)&(LOC[:,2]<7.65)&(np.abs(LOC[:,0])<1.75)
TF=PF[sel[PF].all(1)]; cw,_=dense(LOC,TF); print("contrepoids : points",len(cw),"boite x",np.round([cw[:,0].min(),cw[:,0].max()],2),"y",np.round([cw[:,1].min(),cw[:,1].max()],2),"z",np.round([cw[:,2].min(),cw[:,2].max()],2))
FX=F[(OS[F]==0).all(1)]; hub,hn=dense(P,FX); print("fixe",len(hub)); kh=cKDTree(hub)
cone,cn=dense(CP,CF); kc=cKDTree(cone)
pied=PF[(~sel[PF]).any(1)]; pp,_=dense(LOC,pied,.12); pp=pp[pp[:,2]>7.3]     # pale composite
for nom,b in (("drapeau",86.1),("milieu",38.4),("petit pas",19.5),("ralenti sol",0.),("reverse",-9.3)):
    A=pale(90,b,cw); d,i=kh.query(A); s=((A-hub[i])*hn[i]).sum(1); k=d.argmin(); pen=(s<-.02)&(d<.25)
    A2=np.vstack([pale(90+72,b,cw),pale(90-72,b,cw)]); dv=cKDTree(A2).query(A)[0].min(); B=np.vstack([pale(90+72*j,b,pp) for j in (1,4)]); dp=cKDTree(B).query(A)[0].min()
    dc,ic=kc.query(A); m=pale(90,b,np.array([[cw[:,0].mean(),cw[:,1].mean(),cw[:,2].mean()]]))[0]; ang=np.degrees(np.arctan2(m[0],m[2]))
    print("%-12s jeu moyeu %.2f a"%(nom,d.min()),np.round(A[k],2),"pts dans la matiere",int(pen.sum()),"| jeu voisin %.2f"%dv,"| pale voisine %.2f"%dp,"| cone %.2f"%dc.min(),"| centre x %.2f a %.2f, angle depuis l'avant %.1f deg"%(m[0],m[2],ang))
