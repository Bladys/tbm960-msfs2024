import sys; sys.argv=["apercu.py"]; sys.path.insert(0,"H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/planche_cotes/src")
import apercu as Q, numpy as np, structure as S, repere as R
B,C=R.PLANS["bas"],R.PLANS["colonne"]
def H(p,M):
    v=np.asarray(p.v); M=np.asarray(M); return (np.c_[v,np.ones(len(v))]@M.T)[:,:3]
b,c=S.fonds()
L=[("PLC_BAS",S.face_bas(False),B.M(0,0)),("PLC_FOND",S.tole_fond(False),C.M(0,0)),("PLC_NOIR_BAS",b,B.M(0,0)),("PLC_NOIR_COL",c,C.M(0,0))]
for n,p,M in L:
    X=H(p,M); print(n,"x %.3f a %.3f"%(X[:,0].min(),X[:,0].max()),"y %.3f a %.3f"%(X[:,1].min(),X[:,1].max()),"a %.3f a %.3f"%(X[:,2].min(),X[:,2].max()))
    for y in (4.3,4.6,6,8,9,9.5,11,13,15,17,18.5):
        g=[]
        for f in p.f:
            for i in range(len(f)):
                a,d=X[f[i]],X[f[(i+1)%len(f)]]
                if (a[1]-y)*(d[1]-y)<0: t=(y-a[1])/(d[1]-a[1]); g.append((abs(a[0]+t*(d[0]-a[0])),a[2]+t*(d[2]-a[2])))
        if g: m=max(g); print("   y",y,"x max %.3f (a %.3f)"%m)
