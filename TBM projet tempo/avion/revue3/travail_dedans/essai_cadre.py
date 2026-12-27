import sys,numpy as np
from unittest.mock import MagicMock
for _m in ("bpy","bmesh","mathutils","mathutils.bvhtree","mathutils.geometry","bpy.types","bpy.props"): sys.modules[_m]=MagicMock()
sys.path[:0]=sys.argv[1:3]
import pieces_fus_vitrage as V
F=V.F; k,c=F.contour("vitre_droite"); eye=np.array([-11,25,-135.])
def test(nom,suite,fins):
    b,W,N,h=V.bord_droite(k,c); bas=np.clip((-N[:,1]-.45)/.3,0,1); lev=.35+.25*np.clip(-N[:,2],0,1)+.05*bas-.13*np.clip(N[:,1],0,1); un=np.ones(len(b)); w=bas[:,None,None]
    tete=np.stack([np.stack([-.015*un,-.022*un],1),np.stack([-.11*un,-.37*un],1),np.stack([-lev,-.50*un],1)],1); s=np.broadcast_to(np.array(suite),(len(b),len(suite),2))
    r=np.concatenate([tete,(1-w)*np.array(V.FOND_DROITE)+w*np.array(V.FOND_DROITE_BAS),s],1); r[:,3:,0]+=h[:,None]; m=r.shape[1]
    P=k.point((b[:,None]+r[...,:1]*W[:,None]).reshape(-1,2),r[...,1].reshape(-1)).reshape(len(b),m,3); n=len(b); A,B,C,col=[],[],[],[]
    for j in range(m):
        q0,q1,q2,q3=P[:,j],P[np.r_[1:n,0],j],P[np.r_[1:n,0],(j+1)%m],P[:,(j+1)%m]
        for t in ((q0,q1,q2),(q0,q2,q3)): A.append(t[0]);B.append(t[1]);C.append(t[2]);col.append(np.full(n,j))
    A,B,C,col=map(np.concatenate,(A,B,C,col)); vis=(col>=2)&(col<=5); rng=np.random.default_rng(1); S=[]
    for _ in range(12): u,v=rng.random((2,vis.sum())); g=u+v>1; u[g],v[g]=1-u[g],1-v[g]; S.append(A[vis]+u[:,None]*(B[vis]-A[vis])+v[:,None]*(C[vis]-A[vis]))
    S=np.concatenate(S); cache=np.zeros(len(S),bool); rec=np.zeros(len(S)); d=S-eye; L=np.linalg.norm(d,axis=1)
    for i in np.nonzero(col>=6)[0]:
        e1,e2=B[i]-A[i],C[i]-A[i]; p=np.cross(d,e2); de=p@e1; ok=np.abs(de)>1e-9; de=np.where(ok,de,1); tv=eye-A[i]; u=(p@tv)/de; q=np.cross(tv,e1); v=(d@q)/de; t=(q@e2)/de; z=ok&(u>=0)&(v>=0)&(u+v<=1)&(t<1-1e-4)&(t>.9); cache|=z; rec=np.maximum(rec,np.where(z,(1-t)*L,0))
    print("%-34s %d points de la face vue, dont %d derriere le dos (%.1f %%), recul max %.2f"%(nom,len(S),cache.sum(),100*cache.mean(),rec.max()),flush=True)
E,G=V.E_DROITE,F.GARNI
test("actuel",((E,-G),(E-.09,-G+.13)),0)
test("deux points de plus",((E,-G),(E-.09,-G+.13),(.80,-2.10),(.50,-1.45)),0)
test("deux points, plus loin",((E,-G),(E-.05,-G+.25),(.95,-2.00),(.70,-1.40)),0)
test("trois points",((E,-G),(E-.05,-G+.25),(.95,-2.00),(.70,-1.40),(.15,-.55)),0)
