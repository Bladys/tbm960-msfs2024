import os,sys,numpy as np
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
T="H:/TBM 980/TBM 960/TBM projet tempo/refonte"
sys.path.insert(0,T+"/livree/outils"); import avion as A
NEW=T+"/livree/sortie/Raystudio_N530VX/texture"; OLD=A.PROJET+"/texture.RAYSTUDIO_N530VX"
bary=np.array([[1/3,1/3,1/3],[.6,.2,.2],[.2,.6,.2],[.2,.2,.6]])
for pl in ("MECANISME_AILE","VOILURE"):
    imgs={k:np.asarray(Image.open(d+"/TBM960_%s_ALBD.png"%pl).convert("RGB")) for k,d in (("avant",OLD),("apres",NEW))}
    for m in ("TBM960_AILE_GAUCHE","TBM960_AILE_DROITE"):
        L=A.complet(modules=(m,),garde=lambda a,b,c,d: d=="TBM960_%s_ALBD.png"%pl)
        n=imgs["avant"].shape[0]; q=np.einsum("bk,tkc->tbc",bary,L.UV); x=(q[...,0]%1*n).astype(int)%n; y=(q[...,1]%1*n).astype(int)%n
        area=np.linalg.norm(np.cross(L.P[:,1]-L.P[:,0],L.P[:,2]-L.P[:,0]),axis=1)/2
        out=[]
        for k in ("avant","apres"):
            cl=np.median(imgs[k][y,x].max(2),1)>135; out.append(area[cl].sum())
        nn=np.array([g["noeud"] for g in L.groupes])[L.g]
        cl=np.median(imgs["apres"][y,x].max(2),1)>135
        tops=sorted({k:area[cl&(nn==k)].sum() for k in set(nn)}.items(),key=lambda v:-v[1])[:4]
        print(pl,m[7:],"surface claire avant %.0f po2, apres %.0f po2"%tuple(out),"|",", ".join("%s %.0f"%(k,v) for k,v in tops if v>0.5))
