"""Cameras calees (repere avion H : x gauche, y haut, a avant, pouces). proj(photo, X) -> px ; rayon(photo, P) -> origine, direction."""
import json, numpy as np
C=json.load(open(r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/final/src/photos_fus.json"))["cameras"]
def proj(ph,X):
    c=C[ph]; X=np.asarray(X,float).reshape(-1,3); R=np.array(c["R"]); Y=(X-np.array(c["pos"]))@R.T
    u=Y[:,:2]/Y[:,2:]; r2=(u**2).sum(1,keepdims=True); u=u*(1+c["k1"]*r2)
    return u*c["f"]+[c["w"]/2,c["h"]/2]
def rayon(ph,P):
    c=C[ph]; P=np.asarray(P,float).reshape(-1,2); d=(P-[c["w"]/2,c["h"]/2])/c["f"]; u=d.copy()
    for _ in range(12): u=d/(1+c["k1"]*(u**2).sum(1,keepdims=True))
    D=np.c_[u,np.ones(len(u))]@np.array(c["R"]); return np.array(c["pos"]),D/np.linalg.norm(D,axis=1,keepdims=True)
def coupe(ph,P,n,d):
    """intersection avec le plan n.X = d"""
    o,D=rayon(ph,P); n=np.asarray(n,float); t=(d-n@o)/(D@n); return o+D*t[:,None]
