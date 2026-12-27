import sys,os,numpy as np
os.environ["TBM960_COPIE"]="final"; I="H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/integration"; sys.path[:0]=[I+"/outils",I]; os.chdir(I)
import tablette as T
from tablette import *
t=T.Tablette(); V,K,N=[],[],[]
for f in ["TBM960_%s_LOD0.gltf"%m for m in ["COCKPIT",*lieux.VUS_DU_POSTE]]: v,k,x,y=degage.triangles(f); V.append(v); K.append(k+len(N)); N+=x
V,K=np.vstack(V),np.concatenate(K); g=(V[...,2].max(1)>-146)&(V[...,2].min(1)<-115)&(V[...,1].max(1)>8)&(V[...,0].max(1)>15); V,K=V[g],K[g]; A0=t.pose("TAB_SUPPORT",100); u=T.HAUT/np.linalg.norm(T.HAUT); dd=[N[i] for i in range(len(N))]
print("support",A0.reshape(-1,3).min(0).round(2),A0.reshape(-1,3).max(0).round(2),"MONTE",T.MONTE)
for mm in (0,1,2,3,4,5,6,8,10):
    A=A0+u*mm/25.4; lo,hi=A.reshape(-1,3).min(0)-.05,A.reshape(-1,3).max(0)+.05; q=np.nonzero(((V.min(1)<=hi)&(V.max(1)>=lo)).all(1))[0]; a=[int(i) for i in perce(A,V[q])]; r={}
    for i in a: r.setdefault(N[K[q[i]]],[]).append(V[q[i]].mean(0))
    print(mm,{k:(len(v),np.min(v,0).round(2).tolist(),np.max(v,0).round(2).tolist()) for k,v in r.items()},flush=True)
