import sys; sys.path.insert(0,"H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/poste/sieges/src")
import numpy as np, siege as SG, sangles as G, cuirs as C
from noyau import vue, u
from mailles import Noeud
from PIL import Image
def lot(P,B,c,pose=None):
    n=Noeud("x"); [n.panneau(p,bavard=False) for p in P]; [n.bouchon(*b) for b in B]; n.fini(); d=n.d; f=d["f"]; v=d["v"]; no=d["n"].reshape(-1,4,3); 
    if pose is not None: v=pose(v); no=pose(no.reshape(-1,3))-pose(np.zeros(3)); no=no.reshape(-1,4,3)
    T=np.vstack([f[:,:3],f[f[:,3]>=0][:,[0,2,3]]]); N=np.vstack([no[:,:3],no[f[:,3]>=0][:,[0,2,3]]]); P_=v[T]; return (P_.reshape(-1,3),np.arange(len(P_)*3).reshape(-1,3),N,c)
L=[]
c,ts,P,B=SG.assise(); L.append(lot(P,B,(222,211,200)))
c,ts,P,B=SG.dossier(); L.append(lot(P,B,(215,204,193),C.pose_dossier))
for s,ts in G.toutes(): P,B=s.panneaux(ts); L.append(lot(P,B,(150,146,140)))
V=[((420,260,330),(185,-110,0),4.5),((40,320,330),(120,-105,20),4.0),((-420,260,330),(-185,-110,0),4.5)]
W=Image.new("RGB",(2100,700))
for i,(o,ci,f) in enumerate(V): W.paste(vue(L,o,ci,f=f,L=695,H=700,aretes=True),(i*700,0))
W.save("H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/poste/sieges/travail/ap_ventrale.jpg",quality=92)
