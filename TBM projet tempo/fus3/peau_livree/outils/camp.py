# cameras des photos (photos_fus.json, comme les vues) : projection avec distorsion, rayons, retour sur la peau de reference
import json, sys, os, numpy as np
W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/"; SRC=W+"fus3/peau_livree/src"
sys.dont_write_bytecode=True; sys.path.insert(0,SRC)
import surface_fuselage as S
J=json.load(open(SRC+"/photos_fus.json",encoding="utf-8"))["cameras"]
def proj(ph,X):
    c=J[ph]; q=(np.asarray(X,float).reshape(-1,3)-c["pos"])@np.array(c["R"]).T; u=q[:,:2]/q[:,2:]; r=(u**2).sum(1,keepdims=True); u=u*(1+c["k1"]*r); return np.c_[c["w"]/2+c["f"]*u[:,0],c["h"]/2+c["f"]*u[:,1]]
def rayon(ph,P):
    c=J[ph]; P=np.asarray(P,float).reshape(-1,2); d=np.stack([(P[:,0]-c["w"]/2)/c["f"],(P[:,1]-c["h"]/2)/c["f"]],1); u=d.copy()
    for _ in range(12): u=d/(1+c["k1"]*(u**2).sum(1,keepdims=True))
    D=np.c_[u,np.ones(len(u))]@np.array(c["R"]); return np.array(c["pos"],float),D/np.linalg.norm(D,axis=1,keepdims=True)
def sur_peau(ph,P):
    """points (x, y, a) de la peau de reference vus aux pixels P ; nan si le rayon passe a cote"""
    o,D=rayon(ph,P); L=np.linalg.norm(o-np.array([0,0,-200.])); t=np.linspace(max(10,L-330),L+330,900); X=o+D[:,None]*t[None,:,None]; a=np.clip(X[...,2],-403.9,-74); yc=S.YC(a); r=np.hypot(X[...,0],X[...,1]-yc); th=np.arctan2(np.abs(X[...,0]),X[...,1]-yc); ok=(X[...,2]<-74)&(X[...,2]>-403.9); R=np.full(r.shape,-1.0); m=ok&(r<40); R[m]=S.rayon(th[m],a[m]); g=np.where(ok,r-R,1.0); out=np.full((len(D),3),np.nan)
    for i in range(len(D)):
        k=np.nonzero(g[i]<0)[0]
        if not len(k) or k[0]==0: continue
        lo,hi=t[k[0]-1],t[k[0]]
        for _ in range(26):
            m=(lo+hi)/2; x=o+D[i]*m; yc=float(S.YC(x[2])); v=np.hypot(x[0],x[1]-yc)-float(S.rayon(np.arctan2(abs(x[0]),x[1]-yc),x[2])); lo,hi=(m,hi) if v>0 else (lo,m)
        out[i]=o+D[i]*(lo+hi)/2
    return out
_h=json.load(open(W+"relecture_fus/travail_arriere_contre/cam_hf22.json")); J["fhahf22"]=_h      # F-HAHF en 2022, cote droit
