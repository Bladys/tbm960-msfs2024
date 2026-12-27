# porte neuve (reunion du 27/12) ouverte de 0 a 100 % : distance a la casquette neuve ; mouvement de la copie 6 (animation inchangee)
import sys, numpy as np; T="H:/TBM 980/TBM 960/TBM projet tempo/"; sys.path.insert(0,T+"refonte/avion/src"); import gltf_np as G; from scipy.spatial import cKDTree
m=G.Modele(T+"cockpit_d/integration/final/projet/model/TBM960_PORTES_LOD0.gltf"); an=[a["name"] for a in m.j["animations"] if "PILOT" in a["name"].upper()][0]
z=np.load("pose.npz"); C=z["T"].astype(float)*.0254; C=C[(z["F"]==0)&(C[:,:,0].max(1)>.45)]
def seme(X,p=.003):
    o=[]
    for t in X:
        n=int(np.clip(np.ceil(max(np.linalg.norm(t[1]-t[0]),np.linalg.norm(t[2]-t[0]),np.linalg.norm(t[2]-t[1]))/p),1,60)); i,j=np.mgrid[0:n+1,0:n+1]; g=i+j<=n; a,b=i[g]/n,j[g]/n; o.append(t[0]*(1-a-b)[:,None]+t[1]*a[:,None]+t[2]*b[:,None])
    return np.concatenate(o)
K=cKDTree(seme(C)); lo,hi=C.min((0,1))-.06,C.max((0,1))+.06; d=np.load("../porte/mobile_neuf.npz"); X,N=d["T"].astype(float),d["N"]
nom=[n.get("name","") for n in m.j["nodes"]]; cand=[i for i,n in enumerate(nom) if n=="PORTE_PILOTE" or n.endswith("_PORTE_PILOTE")]; print("noeud",[nom[i] for i in cand]); i=cand[0]
fin=max(float(m.lit(s["input"]).max()) for a in m.j["animations"] if a["name"]==an for s in a["samplers"]); inv=np.linalg.inv(m.mondes({an:0.})[i])
print("boite casquette",lo.round(2),hi.round(2),"porte",X.min((0,1)).round(2),X.max((0,1)).round(2))
for t in np.r_[0,.005,.01,.02,.03,.04,.06,.08,.1,.15,.2,.3,.5,.75,1]:
    M=m.mondes({an:t*fin})[i]@inv; Y=X@M[:3,:3].T+M[:3,3]; g=((Y.max(1)>lo)&(Y.min(1)<hi)).all(1); r="plus de 60 mm"
    if g.any():
        n=N[g]; b=[]
        for k in set(n):
            S=seme(Y[g][n==k]); q,_=K.query(S,distance_upper_bound=.06); j=q.argmin(); b.append((q[j]*1000,k,(S[j]/.0254).round(1).tolist()))
        b.sort(key=lambda u:u[0]); r=" | ".join("%.1f mm %s %s"%u for u in b[:3] if u[0]<60) or r
    print("%5.1f %%"%(t*100),r)
