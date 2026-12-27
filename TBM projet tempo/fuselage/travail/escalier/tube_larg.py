# bande redressee le long du tube deploye, sur chaque photo calee ; traits a +-RT
import sys; sys.path.insert(0,".")
import numpy as np
from PIL import Image, ImageDraw
import pj, mouv_fus_escalier as K
SRC={"fhahf651":"../../pointage/photos/fhahf651.jpg","n960dh":"../../pointage/photos/n960dh.jpg","n330kt":"../../pointage/photos/n330kt.jpg","n2_H":sys.argv[1] if len(sys.argv)>1 else None}
A,B=np.array([*K.R_RAC,K.A_R]),np.array([*K.R_BOUT,K.A_R]); d=(B-A)/np.linalg.norm(B-A); L=np.linalg.norm(B-A); print("longueur",round(L,2)); O=[]; RT=.415
for ph,f in SRC.items():
    if not f: continue
    im=np.asarray(Image.open(f).convert("RGB")).astype(float); c=pj.C[ph]; k=im.shape[1]/c["w"]; s=np.linspace(-.6,L+.5,1500); P=A+s[:,None]*d; q=pj.px(ph,P)*k; t=np.gradient(q,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]; n=np.stack([-t[:,1],t[:,0]],1)
    prof=np.linalg.norm((P-np.array(c["pos"]))@np.array(c["R"]).T[:, 2:3],axis=1); ech=c["f"]*k/np.abs((P-np.array(c["pos"]))@np.array(c["R"])[2])      # px par pouce
    e=np.linspace(-1.2,1.2,240); U=q[:,None,:]+n[:,None,:]*(e[None,:,None]*ech[:,None,None]); x,y=U[...,0],U[...,1]; ok=(x>1)&(y>1)&(x<im.shape[1]-2)&(y<im.shape[0]-2); x=np.clip(x,0,im.shape[1]-2); y=np.clip(y,0,im.shape[0]-2); i,j=x.astype(int),y.astype(int); u,v=(x-i)[...,None],(y-j)[...,None]
    z=(im[j,i]*(1-u)+im[j,i+1]*u)*(1-v)+(im[j+1,i]*(1-u)+im[j+1,i+1]*u)*v; z[~ok]=0; z=z.transpose(1,0,2); print(ph,"px/in au tube",np.round(ech[[0,-1]],1),"hors image",round(1-ok.mean(),2)); w=Image.fromarray(z.clip(0,255).astype("uint8")); g=ImageDraw.Draw(w)
    for r,co in ((RT,"lime"),(-RT,"lime"),(.385,"yellow"),(-.385,"yellow")): yy=np.interp(r,e,np.arange(240)); g.line((0,yy,60,yy),fill=co); g.line((1440,yy,1500,yy),fill=co); g.line((700,yy,760,yy),fill=co)
    O.append(w)
    # largeur par les flancs du profil, tous les 1.5 in
    for s0 in np.arange(.5,L,2.5):
        m=(np.abs(s-s0)<.25); p=z[:,m].mean((1,2)); dp=np.gradient(p); a=np.argsort(-np.abs(dp))[:8]; print("   s %.1f flancs"%s0,sorted(round(float(e[i]),2) for i in a))
o=Image.new("RGB",(1500,250*len(O)),"white")
for i,w in enumerate(O): o.paste(w,(0,250*i))
o.save("vues/tube_larg.png")
