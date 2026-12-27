# mesures sans Blender : dos qui passe devant la face vue ; orientation des rubans et sangles
import sys,numpy as np
from unittest.mock import MagicMock
for _m in ("bpy","bmesh","mathutils","mathutils.bvhtree","mathutils.geometry","bpy.types","bpy.props"): sys.modules[_m]=MagicMock()
import math
class _M:
    @staticmethod
    def Translation(t): m=np.eye(4); m[:3,3]=t; return m
    @staticmethod
    def Rotation(a,n,ax):
        c,s=math.cos(a),math.sin(a); u=dict(X=(1,0,0),Y=(0,1,0),Z=(0,0,1)).get(ax,ax); u=np.array(u,float); u=u/np.linalg.norm(u); k=np.array([[0,-u[2],u[1]],[u[2],0,-u[0]],[-u[1],u[0],0]]); r=np.eye(3)+s*k+(1-c)*(k@k); m=np.eye(4); m[:3,:3]=r; return m
    @staticmethod
    def Identity(n): return np.eye(n)
    @staticmethod
    def Diagonal(d): return np.diag(d)
sys.modules["mathutils"].Matrix=_M
sys.path[:0]=[sys.argv[1]]
import pieces_fus_cabine as K
from scipy.spatial import cKDTree
np.set_printoptions(precision=2,suppress=True,linewidth=200)
def tris(p):
    T,F=[],[]
    for i,f in enumerate(p.f):
        for k in range(1,len(f)-1): T.append((f[0],f[k],f[k+1])); F.append(i)
    return np.array(T),np.array(F)
def dos(p,nom,sel=None,n=6,lim=.6,eye=None):
    """part des points de la face vue (faces sel) dont le rayon le long de la normale, ou vers l'oeil, traverse une face du meme objet vue de dos a moins de lim"""
    T,F=tris(p); V=p.v; A,B,C=V[T[:,0]],V[T[:,1]],V[T[:,2]]; e1,e2=B-A,C-A; N=np.cross(e1,e2); ar=np.linalg.norm(N,axis=1)/2; N/=np.maximum(np.linalg.norm(N,axis=1),1e-12)[:,None]
    ok=ar>1e-4; ii=np.nonzero(ok&(sel(p,T,F,N) if sel else True))[0]; rng=np.random.default_rng(1); bad=[]; tot=0
    for i in ii:
        k=max(1,int(min(n,ar[i]*n))); u,v=rng.random((2,k)); g=u+v>1; u[g],v[g]=1-u[g],1-v[g]; P=A[i]+u[:,None]*e1[i]+v[:,None]*e2[i]; d=N[i]; tot+=k*1.0
        de=-(N@d)*1.0; m=(N@d)>1e-3          # triangles tournes comme d : le rayon sort par leur face avant ; pour un dos on cherche N.d<0 ? non : rayon parti de la face, vers l'exterieur, qui touche une face regardant comme lui = vue de dos
        J=np.nonzero(m&ok)[0]; J=J[J!=i]
        q=np.cross(d,e2[J]); det=(q*e1[J]).sum(1); s=np.abs(det)>1e-12
        for x in P:
            tv=x-A[J]; uu=(tv*q).sum(1)/np.where(s,det,1); r=np.cross(tv,e1[J]); vv=(r@d)/np.where(s,det,1); t=(r*e2[J]).sum(1)/np.where(s,det,1); z=s&(uu>=-1e-6)&(vv>=-1e-6)&(uu+vv<=1+1e-6)&(t>1e-4)&(t<lim)
            if z.any(): bad.append((t[z].min(),*x,F[i]))
    print("%-24s points %6d derriere un dos %5d (%.2f %%)"%(nom,tot,len(bad),100*len(bad)/max(tot,1)),end=" "); 
    if bad: b=np.array(bad); print("recul median %.2f max %.2f  boite %s %s"%(np.median(b[:,0]),b[:,0].max(),b[:,1:4].min(0),b[:,1:4].max(0)))
    else: print()
    return bad
def oriente(r,siege,nom):
    """part de l'aire des rubans tournee vers le cuir, et enfoncee dessous"""
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    T,F=tris(siege); V=siege.v; A,B,C=V[T[:,0]],V[T[:,1]],V[T[:,2]]; nc,lab=connected_components(coo_matrix((np.ones(2*len(T)),(np.r_[T[:,0],T[:,1]],np.r_[T[:,1],T[:,2]])),(len(V),len(V))),False); lt=lab[T[:,0]]; vol=np.bincount(lt,(A*np.cross(B,C)).sum(1),nc)
    fl=vol[lt]<0; T[fl]=T[fl][:,::-1]; A,B,C=V[T[:,0]],V[T[:,1]],V[T[:,2]]; N=np.cross(B-A,C-A); ar=np.linalg.norm(N,axis=1)/2; N/=np.maximum(np.linalg.norm(N,axis=1),1e-12)[:,None]; rng=np.random.default_rng(1); S,SN=[],[]
    for i in range(len(T)):
        k=int(min(60,2+ar[i]*30)); u,v=rng.random((2,k)); g=u+v>1; u[g],v[g]=1-u[g],1-v[g]; S.append(A[i]+u[:,None]*(B-A)[i]+v[:,None]*(C-A)[i]); SN.append(np.repeat(N[i:i+1],k,0))
    S,SN=np.concatenate(S),np.concatenate(SN); t=cKDTree(S); T,F=tris(r); V=r.v; A,B,C=V[T[:,0]],V[T[:,1]],V[T[:,2]]; M=np.cross(B-A,C-A); a=np.linalg.norm(M,axis=1)/2; M/=np.maximum(np.linalg.norm(M,axis=1),1e-12)[:,None]; c=(A+B+C)/3; d,j=t.query(c,k=6); s=(SN[j]*M[:,None]).sum(2).mean(1)
    print("%-24s aire %.1f, tournee vers le cuir %.1f %%"%(nom,a.sum(),100*a[s<0].sum()/a.sum())); return s,a,c,F
if __name__=="__main__":
    q=sys.argv[2:] 
    if "soute" in q: dos(K.soute()[0],"soute paroi",n=24); dos(K.soute()[1],"soute cloison",n=8)
    if "poste" in q: dos(K.cotes_poste(),"cotes poste",n=8); dos(K.cote_droit()[0],"cote droit",n=6)
    if "sieges" in q:
        for nom,f in (("passagers",K.sieges_passagers),("pilotes",K.sieges_pilotes)):
            L=f(); D={d["nom"]:d["p"] for d in L}; s,a,c,F=oriente(D["CABINE_SURPIQURES_"+nom.upper()],D["CABINE_SIEGES_"+nom.upper()],"coutures "+nom)
        L=K.sieges_passagers()
