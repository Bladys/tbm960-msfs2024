"""camera de chaque photo, retrouvee par des reperes du modele de la copie 5 (repere modele, metres)"""
import sys; T="H:/TBM 980/TBM 960/TBM projet tempo/"; sys.path.insert(0,T+"refonte/porte6/src"); import numpy as np, peau as K, json
from scipy.optimize import least_squares
z=np.load(T+"refonte/porte6/src/travail/modele_actuel.npz",allow_pickle=True); P,M,n=z["P"],z["M"],list(z["noms"])
def piece(s): i=[k for k,x in enumerate(n) if s in x]; return P[np.isin(M,i)].reshape(-1,3)
c=lambda s:(lambda p:(p.min(0)+p.max(0))/2)(piece(s))
v=piece("PP_VOYANTS_VERRE"); cl=[]
for p in v:
    for q in cl:
        if np.linalg.norm(p-q[0])<.03: q.append(p); break
    else: cl.append([p])
vo=[np.mean(q,0) for q in cl]; print("voyants (po)",[np.round(q/.0254,1).tolist() for q in vo])
ar=min(vo,key=lambda p:p[2]+(-9 if p[1]>.5 else 0)); ob=max([p for p in vo if p[1]>.45],key=lambda p:p[2]); print(ar/.0254,ob/.0254)
pic={"17":((2000,860),[(ar,361,376),(ob,1457,371),(c("PP_PENE_AR_MESH"),310,462)]),
"16":((2000,870),[(ar,441,485),(ob,1005,405),(c("PP_PENE_AR_MESH"),440,570),(c("SIE_016_04"),194,527),(c("SIE_016_03"),72,425)]),
"20":((2000,1065),[(ob,369,252),(c("GAU_001|"),716,650),(c("GAU_002|"),707,700),(c("GAU_012|"),702,752),(c("GAU_005|CKP_PL"),921,515),(c("GAU_006|CKP_PL"),966,515),(c("PP_PENE_AV"),540,702)]),
"21":((955,1266),[(c("SIE_016_04"),380,322),(c("SIE_019_02"),221,173),(c("SIE_018_02"),221,173)])}
q=K.verre("F1").q; i=(q[:,0]*1.0+q[:,1]*1.0).argmax(); co=K.exterieur(q[i:i+1],10)[0]*.0254; pic["21"][1].append((co,537,955)); 
R={}; vc=K.exterieur(K.verre("vitre_porte").q[::15],15)*.0254; vf=K.exterieur(K.verre("F1").q[::15],15)*.0254
bordv={"17":(vc,[(662,412),(681,600),(702,800),(800,300),(900,298)]),"16":(vc,[(700,515),(720,765),(780,415)]),"21":(vf,[(200,300),(262,560),(330,760),(480,985),(538,900)])}; horiz={"16":(1100,575),"17":(1100,230),"20":(800,327)}
from itertools import product
def proj(x,p,S):
    e,(yw,pi,f,ro)=x[:3],x[3:7]; F=np.array([np.sin(yw)*np.cos(pi),np.sin(pi),np.cos(yw)*np.cos(pi)]); r=np.cross(F,[0,1,0]); r/=np.linalg.norm(r); u=np.cross(r,F); r,u=r*np.cos(ro)+u*np.sin(ro),u*np.cos(ro)-r*np.sin(ro); d=p-e; w=d@F; return np.stack([S[0]/2+f*S[0]*(d@r)/w, S[1]/2-f*S[0]*(d@u)/w],1)
def extra(k,x,S):
    r=[]
    if k in bordv: C,b=bordv[k]; q=proj(x,C,S); r+=[np.linalg.norm(q-np.array(p),axis=1).min()/25 for p in b]
    if k in horiz:
        X,Y=horiz[k]; yw,pi,f=x[3:6]; r.append((np.degrees(np.arctan2(np.sin(pi)*f*S[0]+np.cos(pi)*(S[1]/2-Y),np.hypot(X-S[0]/2,np.cos(pi)*f*S[0]-np.sin(pi)*(S[1]/2-Y)))))/1.5)
    return r
for k,(S,L) in pic.items():
    p=np.array([l[0] for l in L]); t=np.array([l[1:] for l in L],float); best=None
    for x0,y0,z0 in product((.05,.32),(.55,.8),(-3.9,-3.6,-3.3)):
        e=np.array([x0,y0,z0]); d=p.mean(0)-e; g=np.r_[e,np.arctan2(d[0],d[2]),np.arcsin(d[1]/np.linalg.norm(d)),.7,0.]
        def f(x): return np.r_[((proj(x,p,S)-t)/12).ravel(),(x[0]-.3)/.12,(x[1]-(.72 if k in ("17","21") else .62))/.1,(x[2]+3.62)/.15,(x[5]-.5)/.15,x[6]/.01, extra(k,x,S)]
        try: s=least_squares(f,g,x_scale=[.1,.1,.1,.3,.3,.3,.02])
        except Exception: continue
        if best is None or s.cost<best.cost: best=s
    x=best.x; print(k,"oeil (m) %.3f %.3f %.3f"%tuple(x[:3]),"cap %.1f site %.1f focale/largeur %.3f"%(np.degrees(x[3]),np.degrees(x[4]),x[5]),"erreur px",np.abs(proj(x,p,S)-t).max(1).round(0)); R[k]=(list(S),x.tolist())
json.dump(R,open(T+"refonte/porte6/src/travail/cameras.json","w"))
