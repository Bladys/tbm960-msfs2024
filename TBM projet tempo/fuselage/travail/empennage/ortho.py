# ortho.py : redresse une photo calee sur un plan quelconque de H ; grille graduee en pouces
import json, numpy as np, sys, os
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import map_coordinates
Image.MAX_IMAGE_PIXELS=None
W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/"
CAMS=json.load(open(W+"src/photos_fus.json",encoding="utf8"))["cameras"]; _I={}; FO=ImageFont.truetype("C:/Windows/Fonts/arial.ttf",15)
def img(ph):
    if ph not in _I: _I[ph]=np.asarray(Image.open(W+"pointage/photos/%s.jpg"%ph).convert("RGB")).astype(np.float32)
    return _I[ph]
def pix(ph,P):
    """H -> pixel de la photo d'origine (distorsion comprise), profondeur"""
    C=CAMS[ph]; X=(np.asarray(P,float)-C["pos"])@np.array(C["R"]).T; u=X[...,:2]/X[...,2:]; r2=(u**2).sum(-1,keepdims=True); u=u*(1+C["k1"]*r2); return np.stack([C["w"]/2+C["f"]*u[...,0],C["h"]/2+C["f"]*u[...,1]],-1)
def ortho(ph,O,U,V,lu,lv,ppp=14):
    """O : coin haut gauche (H) ; U, V : vecteurs unitaires droite et bas ; lu, lv en pouces"""
    O,U,V=(np.asarray(t,float) for t in (O,U,V)); w,h=int(lu*ppp),int(lv*ppp); i,j=np.meshgrid((np.arange(w)+.5)/ppp,(np.arange(h)+.5)/ppp); P=O+U*i[...,None]+V*j[...,None]; p=pix(ph,P)-.5; I=img(ph); s=I.shape; C=CAMS[ph]; ex,ey=s[1]/C["w"],s[0]/C["h"]
    a=np.stack([map_coordinates(I[...,c],[p[...,1]*ey,p[...,0]*ex],order=1,cval=128) for c in range(3)],-1); return Image.fromarray(a.clip(0,255).astype(np.uint8))
def grille(im,ppp,u0,su,v0,sv,pas=5,col=(255,255,0),nu="",nv=""):
    """u = u0 + su*px/ppp ; v = v0 + sv*py/ppp"""
    d=ImageDraw.Draw(im,"RGBA"); w,h=im.size
    k=np.ceil(min(u0,u0+su*w/ppp)/pas)*pas
    while k<=max(u0,u0+su*w/ppp):
        X=(k-u0)/su*ppp; g=abs(k%(2*pas))<1e-6; d.line([(X,0),(X,h)],fill=col+(110 if g else 60,)); d.text((X+2,2),"%s%g"%(nu,k),fill=(255,0,0,255),font=FO); k+=pas
    k=np.ceil(min(v0,v0+sv*h/ppp)/pas)*pas
    while k<=max(v0,v0+sv*h/ppp):
        Y=(k-v0)/sv*ppp; g=abs(k%(2*pas))<1e-6; d.line([(0,Y),(w,Y)],fill=col+(110 if g else 60,)); d.text((2,Y+1),"%s%g"%(nv,k),fill=(255,0,0,255),font=FO); k+=pas
    return im
def profil(ph,a0,a1,y0,y1,x=0,ppp=14,sortie=None,pas=5,lignes=()):
    """plan x = cte, nez a gauche si vu de gauche ; toujours a0 (grand) a gauche"""
    im=ortho(ph,(x,y1,a0),(0,0,-1),(0,-1,0),a0-a1,y1-y0,ppp); grille(im,ppp,a0,-1,y1,-1,pas); d=ImageDraw.Draw(im)
    for c,L in lignes: d.line([((a0-a)*ppp,(y1-y)*ppp) for y,a in L],fill=c,width=1)
    if sortie: im.save(sortie,quality=92); print(sortie,im.size)
    return im
if __name__=="__main__":
    D=W+"travail/empennage/ref/"
    for ph in ("fhahf554","n330kt","n961pg","n960dh"): profil(ph,-350,-410,60,108,0,28,D+"o_haut_%s.jpg"%ph,2)
