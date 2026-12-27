import sys,numpy as np,types
from unittest.mock import MagicMock
for _m in ("bpy","bmesh","mathutils","mathutils.bvhtree","mathutils.geometry","bpy.types","bpy.props"): sys.modules[_m]=MagicMock()
sys.path[:0]=sys.argv[1:3]
src=open(sys.argv[1]+"/pieces_fus_porte_pilote.py",encoding="utf-8").read(); eye=np.array([-11,25,-135.])
def test(nom,rep):
    s=src
    for a,b in rep: assert a in s,a; s=s.replace(a,b)
    s=s.replace("V.append(v)\n        fo = fo + coque(","V.append(v)\n        QQ.append((a, np.stack(V, 1)))\n        fo = fo + coque(",1); m=types.ModuleType("pp"); m.__file__=sys.argv[1]+"/pieces_fus_porte_pilote.py"; m.QQ=[]; exec(compile(s,"pp","exec"),m.__dict__); m.habillage()
    for a,P in m.QQ:
        if a>60: continue
        n,k=len(P)-1,P.shape[1]; res=[]
        for dg in (0,1):
            A,B,C,col=[],[],[],[]
            for j in range(k):
                q0,q1,q2,q3=P[:-1,j],P[1:,j],P[1:,(j+1)%k],P[:-1,(j+1)%k]
                for t in (((q0,q1,q2),(q0,q2,q3)) if dg==0 else ((q0,q1,q3),(q1,q2,q3))): A.append(t[0]);B.append(t[1]);C.append(t[2]);col.append(np.full(n,j))
            A,B,C,col=map(np.concatenate,(A,B,C,col)); vis=col==1; rng=np.random.default_rng(1); S=[]
            for _ in range(60): u,v=rng.random((2,vis.sum())); g=u+v>1; u[g],v[g]=1-u[g],1-v[g]; S.append(A[vis]+u[:,None]*(B[vis]-A[vis])+v[:,None]*(C[vis]-A[vis]))
            S=np.concatenate(S); cache=np.zeros(len(S),bool); rec=np.zeros(len(S)); d=S-eye; L=np.linalg.norm(d,axis=1)
            for i in np.nonzero(col==3)[0]:
                e1,e2=B[i]-A[i],C[i]-A[i]; p=np.cross(d,e2); de=p@e1; ok=np.abs(de)>1e-9; de=np.where(ok,de,1); tv=eye-A[i]; u=(p@tv)/de; q=np.cross(tv,e1); v=(d@q)/de; t=(q@e2)/de; z=ok&(u>=0)&(v>=0)&(u+v<=1)&(t<1-1e-4)&(t>.9); cache|=z; rec=np.maximum(rec,np.where(z,(1-t)*L,0))
            res.append("%.0f %% (max %.2f)"%(100*cache.mean(),rec.max()))
        print(nom,"| stations",n+1,"| face vue passee derriere le dos :",res,flush=True)
test("actuel",[])
test("pas 1.2",[("s = pas_s(a, b, pas=3.8, tol=.03, fin=.7)","s = pas_s(a, b, pas=1.2 if a <= 60 else 3.8, tol=.03, fin=.7)")])
test("dos a .60",[("(1.15, xi - .01), (.10, xi - .01)","(1.15, xi - .01), (.10, xi + .45)"),("(.02 if x < xi - .1 else .16)","(.02 if x < xi - .1 else .62)")])
