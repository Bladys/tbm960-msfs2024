from com import *
import json
V=["vitre_porte","vitre_droite","pare_brise_g","pare_brise_d","F1","F2","F3","R1","R2","R3","R4"]
E="H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/"
import re
T0=eval("dict("+re.search(r"TETES=dict\((.*)\)",open(E+"jours.py",encoding="utf-8").read()).group(1)+")")
def sort(R,P):
    O=np.array([T0[r["tete"]] for r in R])/.0254; u=P-O; u/=np.linalg.norm(u,axis=1,keepdims=True); s=np.arange(4,75,.25); Q=O[:,None]+u[:,None]*s[None,:,None]; q,e=K.vers_carte(Q.reshape(-1,3)); e=e.reshape(len(P),-1)
    i=np.where((e<0).any(1),(e<0).argmax(1),0) if np.median(e[:,0])>0 else np.where((e>0).any(1),(e>0).argmax(1),0); return Q[np.arange(len(P)),i]
for nm,d in (("avant",E+"essai_montage/jours/"),("apres",C+"essai/jours/")):
    R=sum((json.load(open(d+"apres_%d.json"%k)) for k in range(3)),[]) if "json" in globals() else None
    P=np.array([r["point"] for r in R])/.0254; P=sort(R,P); q,e=K.vers_carte(P); n=0; hors=[]
    D=np.stack([K.C(v).proche(q)[1] for v in V]); 
    ins=(D<1.5).any(0)   # signe : negatif = dedans, verifie ci-dessous
    print(nm,len(R),"dans une vitre",ins.sum(),"signe au centre",[round(float(K.C(v).proche(np.atleast_2d(K.C(v).a(K.C(v).stations(20)).mean(0)))[1][0]),1) for v in V[:2]])
    for r,i,h,dm in zip(R,ins,P,D.min(0)):
        if not i and -152<h[2]<-104: hors.append((r["cm2"],r["epais_mm"],r["long_mm"],r["tete"],r["dir"],h.round(1).tolist(),round(float(dm),1)))
    hors.sort(reverse=True); print("  hors vitres, a -152..-104 :",len(hors)); [print("    ",x) for x in hors[:22]]
