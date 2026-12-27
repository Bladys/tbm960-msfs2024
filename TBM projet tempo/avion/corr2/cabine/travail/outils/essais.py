import sys,numpy as np
from unittest.mock import MagicMock
for _m in ("bpy","bmesh","mathutils","mathutils.bvhtree","mathutils.geometry","bpy.types","bpy.props"): sys.modules[_m]=MagicMock()
sys.path[:0]=[sys.argv[1]]
import pieces_fus_cabine as K
np.set_printoptions(precision=2,suppress=True,linewidth=200)
# soute : ecart face/dos le long de la normale de chaque facette
A=(-241.1,-249.4,-253.7,-258.4,-263.5,-268.5,-273.6); G=[K.section_soute(a) for a in A]; Gi=np.array([g[0] for g in G]); Ge=np.array([g[1] for g in G])
print("section -241.1 gauche (t, x,y,a):"); print(np.c_[K.T_SOUTE[:12],Gi[0][:12]])
print("section -249.4 :"); print(np.c_[K.T_SOUTE[:12],Gi[1][:12]])
def quadtri(G):
    m,n,_=G.shape; T=[]
    for i in range(m-1):
        for j in range(n-1): a,b,c,d=G[i,j],G[i,j+1],G[i+1,j+1],G[i+1,j]; T+= [(a,b,c,i,j),(a,c,d,i,j)]
    return T
def test(Gi,Ge,nom):
    Ti,Te=quadtri(Gi),quadtri(Ge); rng=np.random.default_rng(1); rec={}
    A_=np.array([t[0] for t in Te]);B_=np.array([t[1] for t in Te]);C_=np.array([t[2] for t in Te]); e1,e2=B_-A_,C_-A_; bad=0; tot=0
    for a,b,c,i,j in Ti:
        n=np.cross(b-a,c-a); n/=np.linalg.norm(n)+1e-12; m=(a+b+c)/3; w=np.array([0.,8.,m[2]])-m; n=n if n@w>0 else -n
        for _ in range(12):
            u,v=rng.random(2); 
            if u+v>1: u,v=1-u,1-v
            p=a+u*(b-a)+v*(c-a); q=np.cross(n,e2); de=(q*e1).sum(1); ok=np.abs(de)>1e-9; de=np.where(ok,de,1); tv=p-A_; uu=(tv*q).sum(1)/de; r=np.cross(tv,e1); vv=(r@n)/de; t=(r*e2).sum(1)/de; z=ok&(uu>=0)&(vv>=0)&(uu+vv<=1)&(t>1e-6)&(t<1.5); tot+=1
            if z.any(): bad+=1; k=(i,j); rec.setdefault(k,[]).append((t[z].min(),p))
    print(nom,"points %d, derriere le dos %d (%.2f %%)"%(tot,bad,100*bad/tot)); 
    for k,L in sorted(rec.items(),key=lambda q:-len(q[1]))[:14]: P=np.array([x[1] for x in L]); print("   facette",k,len(L),"recul max %.2f"%max(x[0] for x in L),P.min(0),P.max(0))
test(Gi,Ge,"soute actuel")
for e in (.25,.35,.45,.6):
    L=[]
    for a in A:
        P0=K.section_soute(a); L.append(P0)
    # dos deplace : refait la section a l'epaisseur e
    Gx=[]
    for g in G: pass
    print("ecart",e)
