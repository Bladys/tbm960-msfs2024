import os,sys,numpy as np
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
T="H:/TBM 980/TBM 960/TBM projet tempo/refonte"; os.environ["RS_TRAVAIL"]=T+"/raccords/controle_livrees/travail"
sys.path.insert(0,T+"/livree/outils"); import avion as A
NEW=T+"/livree/sortie/Raystudio_N530VX/texture"; OLD=A.PROJET+"/texture.RAYSTUDIO_N530VX"
L=A.complet(modules=("TBM960_AILE_GAUCHE",),garde=lambda m,n,ma,al: al in ("TBM960_VOILURE_ALBD.png","TBM960_MECANISME_AILE_ALBD.png"))
al=np.array([L.groupes[i]["alb"][7:-9] for i in L.g])
c=L.P.mean(1)
for pl in ("VOILURE","MECANISME_AILE"):
    new=np.asarray(Image.open(NEW+"/TBM960_%s_ALBD.png"%pl).convert("RGB")); old=np.asarray(Image.open(OLD+"/TBM960_%s_ALBD.png"%pl).convert("RGB"))
    n=new.shape[0]
    zone=(al==pl)&(c[:,0]>170)&(c[:,0]<196)&(c[:,1]>-14)&(c[:,1]<8)&(c[:,2]>-140)&(c[:,2]<-120)
    idx=np.flatnonzero(zone); uv=L.UV[idx]
    bary=np.array([[1/3,1/3,1/3],[.6,.2,.2],[.2,.6,.2],[.2,.2,.6]])
    q=np.einsum("bk,tkc->tbc",bary,uv); x=(q[...,0]%1*n).astype(int)%n; y=(q[...,1]%1*n).astype(int)%n
    hn=new[y,x].max(2); ho=old[y,x].max(2)
    clair_o=np.median(ho,1)>135; clair_n=np.median(hn,1)>135
    print(pl,"triangles dans la zone elargie",len(idx),"| clairs avant",clair_o.sum(),"| encore clairs apres",clair_n.sum())
    if clair_n.any():
        p=c[idx[clair_n]]
        for lo,hi in ((170,175),(175,180),(180,185),(185,190),(190,196)):
            m=(p[:,0]>=lo)&(p[:,0]<hi)
            if m.any(): print("    x %d..%d : %4d triangles clairs  y %.1f..%.1f  a %.1f..%.1f"%(lo,hi,m.sum(),p[m,1].min(),p[m,1].max(),p[m,2].min(),p[m,2].max()))
    inbox=(c[idx,0]>180)&(c[idx,0]<185)
    print("    dans la boite x 180..185 :",inbox.sum(),"clairs avant",(clair_o&inbox).sum(),"apres",(clair_n&inbox).sum())
