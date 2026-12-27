# biellette + barre sur N2PD : bandes redressees dans le plan a, photo contre rendu, graduees en pouces
import sys, json; sys.path.insert(0,".")
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import pj, mouv_fus_escalier as K
v=json.load(open("n2_vues.json",encoding="utf8"))["vues"]["n2_rampe"]; R=[Image.open("ref/n2_rampe.jpg").convert("RGB"),Image.open("vues/r_n2_rampe.png").convert("RGB").resize((1200,1698))]; k=1200/v["w"]; f=ImageFont.truetype("arial.ttf",15); ph="n2_H"
def plan(pts,a=K.A_R): return (pj.px(ph,np.array([[*p,a] for p in pts]))-(v["x0"],v["y0"]))*k
def redresse(im,P0,P1,s0,s1,e,ech,a=K.A_R):
    """im rectifiee : x le long de P0->P1 (pouces s0..s1), y perpendiculaire (+ vers la gauche de la direction, donc vers le haut)"""
    d=(P1-P0)/np.linalg.norm(P1-P0); n=np.array([-d[1],d[0]]); n=n if n[1]>0 else -n; s=np.arange(s0,s1,1/ech); t=np.arange(e,-e,-1/ech); X=P0+s[None,:,None]*d+t[:,None,None]*n; q=plan(X.reshape(-1,2),a).reshape(X.shape); x,y=q[...,0],q[...,1]; im=np.asarray(im).astype(float)
    ok=(x>0)&(y>0)&(x<im.shape[1]-1)&(y<im.shape[0]-1); x=np.clip(x,0,im.shape[1]-2); y=np.clip(y,0,im.shape[0]-2); i,j=x.astype(int),y.astype(int); a_,b=(x-i)[...,None],(y-j)[...,None]; z=(im[j,i]*(1-a_)+im[j,i+1]*a_)*(1-b)+(im[j+1,i]*(1-a_)+im[j+1,i+1]*a_)*b; z[~ok]=0; return z
def planche(P0,P1,s0,s1,e,ech,nom,a=K.A_R,gamma=.7):
    O=[]
    for im in R:
        z=255*(redresse(im,P0,P1,s0,s1,e,ech,a)/255)**gamma; w=Image.fromarray(z.clip(0,255).astype("uint8")); g=ImageDraw.Draw(w)
        for x in np.arange(np.ceil(s0),s1,1): xx=(x-s0)*ech; g.line((xx,0,xx,10),fill="yellow"); g.text((xx+2,0),"%g"%x,font=f,fill="yellow")
        for y in np.arange(-np.floor(e),e+.01,.5): yy=(e-y)*ech; g.line((0,yy,12,yy),fill="yellow"); g.text((14,yy-8),"%.1f"%y,font=f,fill="yellow")
        O.append(w)
    o=Image.new("RGB",(O[0].width,2*O[0].height+8),"white"); o.paste(O[0],(0,0)); o.paste(O[1],(0,O[0].height+8)); o.save(nom,quality=93); print(nom,o.size)
if __name__=="__main__":
    planche(K.R_S,K.R_K,-.9,K.L_BIEL+.9,1.0,200,"vues/bd_bielle.jpg"); planche(K.R_K,K.R_I,-.9,K.L_BAR+.9,1.0,200,"vues/bd_barre.jpg")
