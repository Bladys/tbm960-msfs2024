# porte.py : distance entre la casquette neuve et tout ce qui bouge avec la porte du pilote, de 0 a 100 % (points semes tous les 3 mm)
import sys, numpy as np; T="H:/TBM 980/TBM 960/TBM projet tempo/"; sys.path.insert(0,T+"refonte/avion/src"); import gltf_np as G; from scipy.spatial import cKDTree
m=G.Modele(T+"cockpit_d/integration/final/projet/model/TBM960_PORTES_LOD0.gltf"); N=[a["name"] for a in m.j["animations"]]; AN=[n for n in N if "PILOT" in n.upper()]; print("animations",AN)
z=np.load("pose.npz"); C=z["T"].astype(float)*.0254; C=C[(z["F"]==0)&(C[:,:,0].max(1)>.45)]
def seme(X,p=.003):
    o=[]
    for t in X:
        n=int(np.clip(np.ceil(max(np.linalg.norm(t[1]-t[0]),np.linalg.norm(t[2]-t[0]),np.linalg.norm(t[2]-t[1]))/p),1,60)); i,j=np.mgrid[0:n+1,0:n+1]; g=i+j<=n; a,b=i[g]/n,j[g]/n; o.append(t[0]*(1-a-b)[:,None]+t[1]*a[:,None]+t[2]*b[:,None])
    return np.concatenate(o)
K=cKDTree(seme(C)); lo,hi=C.min((0,1))-.06,C.max((0,1))+.06
for an in AN:
    fin=max(float(m.lit(s["input"]).max()) for a in m.j["animations"] if a["name"]==an for s in a["samplers"]); W0=m.mondes({an:0.}); W1=m.mondes({an:fin}); Wm=m.mondes({an:fin/2}); mob={i for i in range(len(W0)) if max(np.abs(W1[i]-W0[i]).max(),np.abs(Wm[i]-W0[i]).max())>1e-4}; P=[]
    for n,(i,k),mat,X,I in m.morceaux({an:0.}):
        if i in mob and not n.startswith(("COL_","TBM960_COL")) and "invisible" not in str(mat.get("extensions","")): P.append((i,n,X[I].astype(float),np.linalg.inv(W0[i])))
    print(an,"pieces mobiles",len(P)); r=[]
    for t in np.r_[0,.01,.02,.04,.06,.08,.1,.15,.2,.3,.4,.5,.6,.7,.8,.9,1]:
        W=m.mondes({an:t*fin}); best=(9,"")
        for i,n,X,inv in P:
            M=W[i]@inv; Y=X@M[:3,:3].T+M[:3,3]; g=((Y.max(1)>lo)&(Y.min(1)<hi)).all(1)
            if g.any():
                S=seme(Y[g]); d,_=K.query(S,distance_upper_bound=.06); q=d.argmin()
                if d[q]<best[0]: best=(d[q],n,(S[q]/.0254).round(1).tolist())
        r.append((round(float(t),2),"plus de 60 mm" if best[0]>=.06 else "%.1f mm"%(best[0]*1000),*best[1:])); print("  ",r[-1])
