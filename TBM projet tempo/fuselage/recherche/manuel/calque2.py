import numpy as np
from PIL import Image, ImageDraw
src=open('porte5.py').read(); i=src.index('out={}'); exec(src[:i])
p=np.load('p_persp.npy'); Xf,zt=p[7],p[8]; Xr=Xf+1.08; zs=zt-1.19
def rot(P,yh,zh,th):
    y,z=P[:,1]-yh,P[:,2]-zh; c,s=np.cos(th),np.sin(th); return np.c_[P[:,0],yh+y*c-z*s,zh+y*s+z*c]
za=zs+.17   # rear lower corner higher (belly taper)
def door(th,yh,zh):
    z=np.linspace(zt,zs,40); F=np.c_[np.full(40,Xf),Yc(z,Xf),z]
    z=np.linspace(zt,za,40); A=np.c_[np.full(40,Xr),Yc(z,Xr),z]
    x=np.r_[np.linspace(Xf,Xf+.55,10),np.linspace(Xf+.55,Xr,10)]; zb=np.r_[np.full(10,zs),np.linspace(zs,za,10)]
    B=np.c_[x,[Yc(a,b) for a,b in zip(zb,x)],zb]; x2=np.linspace(Xf,Xr,20); T=np.c_[x2,Yc(np.full(20,zt),x2),np.full(20,zt)]
    return [rot(C,yh,zh,th) for C in (F,A,B,T)]
def over(ths,nm,yh,zh):
    im=Image.open('z657d.png').convert('RGB'); d=ImageDraw.Draw(im)
    def pl(P,col,w=2): d.line([((u-50)*9,(v-90)*9) for u,v in P3(p,P)],fill=col,width=w)
    for C in door(0,yh,zh): pl(C,(0,160,0),2)
    for th,col in zip(ths,((230,0,0),(0,80,255),(230,120,0))):
        for C in door(np.radians(th),yh,zh): pl(C,col,2)
    im.crop((0,60,1170,1450)).save(nm)
yh=float(Yc(zt,Xf)); print('hinge',yh,zt)
over((120,125,130),'k4.png',yh,zt)
