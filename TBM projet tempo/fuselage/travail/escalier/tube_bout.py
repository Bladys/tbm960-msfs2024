# bouts du tube (racine et embout) sur les deux 960, axe propre a chaque photo puis axe commun
import sys; sys.path.insert(0,".")
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import pj, mouv_fus_escalier as K
from tube_bords import SRC
f=ImageFont.truetype("arial.ttf",16); O=[]
AX={"fhahf651":(8.42,-3.75),"n960dh":(8.99,-2.76)}; COMMUN=(8.65,-3.07)
def bande(ph,yy,s,e):
    A,B=np.array([25.86,yy[0],K.A_R]),np.array([41.40,yy[1],K.A_R]); d=(B-A)/np.linalg.norm(B-A); im,x0,y0,k=SRC[ph]; im=np.asarray(im).astype(float); c=pj.C[ph]
    P=A+s[:,None]*d; q=(pj.px(ph,P)-(x0,y0))*k; t=np.gradient(q,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]; n=np.stack([-t[:,1],t[:,0]],1); ech=c["f"]*k/np.abs((P-np.array(c["pos"]))@np.array(c["R"])[2])
    U=q[:,None,:]+n[:,None,:]*(e[None,:,None]*ech[:,None,None]); x,y=U[...,0],U[...,1]; i,j=np.clip(x.astype(int),0,im.shape[1]-2),np.clip(y.astype(int),0,im.shape[0]-2); a,b=(x-i)[...,None],(y-j)[...,None]; return ((im[j,i]*(1-a)+im[j,i+1]*a)*(1-b)+(im[j+1,i]*(1-a)+im[j+1,i+1]*a)*b).transpose(1,0,2)
for ph in AX:
    for (a,b) in ((-1.5,3.0),(17.5,22.0)):
        s=np.arange(a,b,1/150); e=np.arange(-1.3,1.3,1/150); z=bande(ph,AX[ph],s,e); w=Image.fromarray((255*(z/255)**.6).clip(0,255).astype("uint8")); g=ImageDraw.Draw(w); g.text((4,370),"%s"%ph,font=f,fill="yellow")
        for x in np.arange(np.ceil(a*2)/2,b,.5): g.line(((x-a)*150,0,(x-a)*150,10),fill="yellow"); g.text(((x-a)*150+2,0),"%.1f"%x,font=f,fill="yellow")
        for y in (-1,-.5,0,.5,1): g.line((0,(y+1.3)*150,10,(y+1.3)*150),fill="yellow")
        O.append(w)
        m=np.abs(e)<.35; l=z[m].mean((0,2)); print(ph,"profil le long",("%.1f.."%a)," ".join("%.2f:%d"%(s[i],l[i]) for i in range(0,len(s),20)))
o=Image.new("RGB",(2*O[0].width+8,2*O[0].height+8),"white")
for i,w in enumerate(O): o.paste(w,((i%2)*(O[0].width+8),(i//2)*(O[0].height+8)))
o.save("vues/tube_bouts.png"); print(o.size)
