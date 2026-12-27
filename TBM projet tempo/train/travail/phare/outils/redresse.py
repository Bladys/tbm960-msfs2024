# image orthographique du plan de la glace, a partir des captures les plus fines ; z : decalage du plan suivant la normale
import sys
from photo import *
from scipy.ndimage import gaussian_filter
CAP={"06":(TR+"/aopa/06_qu84w6.jpg",1341.5,2236.0,1.0,(0,0,1158,924)),"07":(TR+"/aopa/07_qvp61u.jpg",1340.5,3114.2,1.0,(0,0,1158,924)),"10":(TR+"/aopa/10_abylut.jpg",2011.3,2122.0,1.0,(0,0,1158,924)),"28":(TR+"/vues/28kemb.jpg",1250,2000,1500/1172,(0,0,1172,938)),"7b":(TR+"/vues/7b222a.jpg",1350,2950,1150/1172,(0,0,1172,938)),"3l":(TR+"/vues/3l95vt.jpg",900,1900,2300/1172,(0,0,1172,938)),"03":(TR+"/aopa/03_i03yh3.jpg",955.5,1377.4,2.47,(0,0,1158,924))}
def capture(k):
    f_,x0,y0,e,b=CAP[k]; im=np.asarray(Image.open(f_).convert("RGB"),float); return im,x0,y0,e,b
def redresse(sources, u0,v0,u1,v1,ppp=300,z=0.0):
    """mosaique : la premiere source qui couvre le point gagne"""
    W_,H_=int(round((u1-u0)*ppp)),int(round((v1-v0)*ppp)); U,V=np.meshgrid(u0+(np.arange(W_)+.5)/ppp,v1-(np.arange(H_)+.5)/ppp); q=px(de_glace(np.stack([U.ravel(),V.ravel()],1),z)); out=np.zeros((H_*W_,3)); fait=np.zeros(H_*W_,bool)
    for k in sources:
        im,x0,y0,e,b=capture(k); x,y=(q[:,0]-x0)/e,(q[:,1]-y0)/e; m=~fait&(x>b[0]+1)&(x<b[2]-2)&(y>b[1]+1)&(y<b[3]-2)
        if m.any(): out[m]=lit(im,x[m],y[m]); fait|=m
    return np.clip(out.reshape(H_,W_,3),0,255)
def grille(im,u0,v1,ppp,pas=.5):
    from PIL import ImageDraw,ImageFont
    p=Image.fromarray(im.astype(np.uint8)); d=ImageDraw.Draw(p); H_,W_=im.shape[:2]; f_=ImageFont.truetype("C:/Windows/Fonts/arial.ttf",20)
    k=np.ceil(u0/pas)*pas
    while (k-u0)*ppp<W_:
        x=(k-u0)*ppp; d.line((x,0,x,H_),fill=(0,255,255) if abs(k)>1e-6 else (255,0,255),width=1); d.text((x+3,2),"%.1f"%k,fill=(255,255,0),font=f_); k+=pas
    k=np.floor(v1/pas)*pas
    while (v1-k)*ppp<H_:
        y=(v1-k)*ppp; d.line((0,y,W_,y),fill=(0,255,255) if abs(k)>1e-6 else (255,0,255),width=1); d.text((2,y+2),"%.1f"%k,fill=(255,255,0),font=f_); k-=pas
    return p
if __name__=="__main__":
    S=TR+"/travail/phare/ref/"
    im=redresse(["06","07","7b","28"],-2.7,-2.7,2.7,2.7,300); Image.fromarray(im.astype(np.uint8)).save(S+"face_300.png"); grille(im,-2.7,2.7,300).save(S+"face_300g.png")
