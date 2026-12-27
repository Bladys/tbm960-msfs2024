import sys, numpy as np
sys.path.insert(0, sys.argv[1]); sys.path.insert(0, sys.argv[1]+"/..")
import cotes_fuselage as F, surface_fuselage as S, tolerie as T
KI=T.Carte(-75)
def _vh(c,W):
    N=KI.normale(c); e=KI.point(c+W*.05)-KI.point(c-W*.05); e/=np.linalg.norm(e,axis=1,keepdims=True); return e
import re
src=open(sys.argv[1]+"/pieces_fus_vitrage.py",encoding="utf8").read(); i=src.index("def _vers_le_haut"); print(src[i:src.index("\n\n\n",i)][:900])
ns=dict(np=np,T=T,F=F,S=S,KI=KI); exec(src[i:src.index("\n\n\n",i)],ns); i=src.index("def coupe_garniture_issue"); exec(src[i:src.index("\n\n\n",i)],ns)
for nom,k in (("cabine",T.Carte(60)),("issue",T.Carte(-60))):
    c=F.dans(k,nom,F.BORD_GARNI) if nom=="cabine" else ns["coupe_garniture_issue"](k); P=k.point(c,-2.6); print(nom,len(c),"a",P[:,2].min().round(2),P[:,2].max().round(2),"y",P[:,1].min().round(2),P[:,1].max().round(2),"|x|",np.abs(P[:,0]).min().round(2),np.abs(P[:,0]).max().round(2))
    A=P[:,2]; 
    for a0 in ((-197.2,-200,-210,-220,-230,-238,-239.2) if nom=="cabine" else (-170.5,-172,-182.9,-192,-193.6,-194)):
        z=[]; 
        for i in range(len(c)):
            j=(i+1)%len(c)
            if (A[i]-a0)*(A[j]-a0)<0: t=(a0-A[i])/(A[j]-A[i]); z.append(np.round(P[i]+t*(P[j]-P[i]),2)[:2])
        print("   a",a0,[tuple(float(v) for v in q) for q in z])
    for y0 in (12,16,20,24,27):
        z=[]
        for i in range(len(c)):
            j=(i+1)%len(c); Y=P[:,1]
            if (Y[i]-y0)*(Y[j]-y0)<0: t=(y0-Y[i])/(Y[j]-Y[i]); z.append(round(float(A[i]+t*(A[j]-A[i])),2))
        print("   y",y0,z)
