# profils transversaux du tube deploye : F-HAHF, N960DH (originaux), N2PD (recadrage). Sortie : planche eclaircie + courbes
import sys, json; sys.path.insert(0,".")
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import pj, mouv_fus_escalier as K
v=json.load(open("n2_vues.json",encoding="utf8"))["vues"]["n2_rampe"]; r=Image.open("ref/n2_rampe.jpg").convert("RGB")
SRC={"fhahf651":(Image.open("../../pointage/photos/fhahf651.jpg").convert("RGB"),0,0,1.0),"n960dh":(Image.open("../../pointage/photos/n960dh.jpg").convert("RGB"),0,0,1.0),"n2_H":(r,v["x0"],v["y0"],r.width/v["w"])}
A,B=np.array([*K.R_RAC,K.A_R]),np.array([*K.R_BOUT,K.A_R]); d=(B-A)/np.linalg.norm(B-A); O=[]; f=ImageFont.truetype("arial.ttf",16)
for ph,(im,x0,y0,k) in SRC.items():
    im=np.asarray(im).astype(float); c=pj.C[ph]; s=np.linspace(-.5,19.6 if ph!="n2_H" else 6.0,1400); P=A+s[:,None]*d; q=(pj.px(ph,P)-(x0,y0))*k; t=np.gradient(q,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]; n=np.stack([-t[:,1],t[:,0]],1); ech=c["f"]*k/np.abs((P-np.array(c["pos"]))@np.array(c["R"])[2])
    e=np.linspace(-1.5,1.5,300); U=q[:,None,:]+n[:,None,:]*(e[None,:,None]*ech[:,None,None]); x,y=U[...,0],U[...,1]; ok=(x>1)&(y>1)&(x<im.shape[1]-2)&(y<im.shape[0]-2); x=np.clip(x,0,im.shape[1]-2); y=np.clip(y,0,im.shape[0]-2); i,j=x.astype(int),y.astype(int); a,b=(x-i)[...,None],(y-j)[...,None]
    z=((im[j,i]*(1-a)+im[j,i+1]*a)*(1-b)+(im[j+1,i]*(1-a)+im[j+1,i+1]*a)*b); z[~ok]=0; z=z.transpose(1,0,2); g=255*(z/255)**.5; w=Image.fromarray(g.clip(0,255).astype("uint8")); dr=ImageDraw.Draw(w); dr.text((4,4),"%s  %.1f px/in"%(ph,ech[0]/1),font=f,fill="yellow")
    for m in np.arange(-1.5,1.51,.5): yy=(m+1.5)*100; dr.line((0,yy,12,yy),fill="yellow"); dr.text((14,yy-8),"%.1f"%m,font=f,fill="yellow")
    O.append(w)
o=Image.new("RGB",(1400,310*3),"white")
for i,w in enumerate(O): o.paste(w,(0,310*i))
o.save("vues/tube_prof.png")
