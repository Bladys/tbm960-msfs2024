# N2PD, tube entier : bords mesures sur n2pd_rampe.png (1,2 px par px d'origine, origine 420,2500), pixels ramenes sans distorsion
import sys; sys.path.insert(0,".")
import numpy as np
from PIL import Image, ImageDraw
import pj, mouv_fus_escalier as K
c=np.load("cam_n2_8_4.npy")[:8]; print("k1 %.4f f %.1f"%(c[7],c[6]))
IM=np.asarray(Image.open("../../recherche/photos/vues/n2pd_rampe.png").convert("RGB")).astype(float); E,X0,Y0=1.2,420.,2500.
def ideal(p):
    """px de l'image -> px d'origine sans distorsion"""
    p=np.atleast_2d(np.asarray(p,float))/E+(X0,Y0); d=(p-(1920,2880))/c[6]; u=d.copy()
    for _ in range(8): u=d/(1+c[7]*(u**2).sum(1))[:,None]
    return u*c[6]+(1920,2880)
def reel(q):
    u=(np.atleast_2d(q)-(1920,2880))/c[6]; return (u*(1+c[7]*(u**2).sum(1))[:,None]*c[6]+(1920,2880)-(X0,Y0))*E
def coupe(p0,p1,s,L=60,n=481,ds=6):
    """luminance le long de la perpendiculaire au segment p0 p1 (px image) a la fraction s ; moyenne sur 2 ds px"""
    p0,p1=np.array(p0,float),np.array(p1,float); t=(p1-p0)/np.linalg.norm(p1-p0); m=np.array([-t[1],t[0]]); q=p0+(p1-p0)*s; e=np.linspace(-L,L,n); w=np.arange(-ds,ds+.1,1.); P=q+e[None,:,None]*m+w[:,None,None]*t; x,y=P[...,0],P[...,1]; i,j=x.astype(int),y.astype(int); a,b=(x-i)[...,None],(y-j)[...,None]
    return e,((IM[j,i]*(1-a)+IM[j,i+1]*a)*(1-b)+(IM[j+1,i]*(1-a)+IM[j+1,i+1]*a)*b).mean(0),q,m
if __name__=="__main__":
    p0,p1=(730,285),(118,968)      # racine (centre du bord du tube), centre de l'embout, px image 1200x1800
    im=Image.fromarray(IM.astype("uint8")); O=[]; k=6
    for a,b,n in ((0,.5,"a"),(.5,1.06,"b")):
        t=np.array(p1,float)-p0; L=np.linalg.norm(t); t/=L; m=np.array([-t[1],t[0]]); s=np.arange(a*L,b*L,1/2.5); e=np.arange(-45,45,1/4.); P=np.array(p0)+s[None,:,None]*t+e[:,None,None]*m; x,y=P[...,0],P[...,1]; i,j=x.astype(int),y.astype(int); u,v=(x-i)[...,None],(y-j)[...,None]; z=(IM[j,i]*(1-u)+IM[j,i+1]*u)*(1-v)+(IM[j+1,i]*(1-u)+IM[j+1,i+1]*u)*v; w=Image.fromarray(z.astype("uint8")); g=ImageDraw.Draw(w)
        for q in range(-40,41,10): g.line((0,(q+45)*4,14,(q+45)*4),fill="lime")
        for q in range(int(a*L/50)*50,int(b*L)+1,50): g.line(((q-a*L)*2.5,0,(q-a*L)*2.5,12),fill="lime"); g.text(((q-a*L)*2.5+2,0),str(q),fill="lime")
        O.append(w)
    o=Image.new("RGB",(max(w.width for w in O),O[0].height*2+8),"white"); o.paste(O[0],(0,0)); o.paste(O[1],(0,O[0].height+8)); o.save("vues/n2_tube.png"); print(o.size,"L px %.0f"%L)
