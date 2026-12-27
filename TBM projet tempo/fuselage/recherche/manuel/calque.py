import numpy as np, sys
from PIL import Image, ImageDraw
src=open('porte.py').read(); a=src.index('# --- fuselage section'); b=src.index('win=None'); exec(src[a:b])
def fixfit(S,a_,e_,r=0.0,Xf=6.05,zt=.89):
    p=np.array([S,np.radians(a_),np.radians(e_),np.radians(r),0,0,Xf,zt])
    q=proj(p,np.array([[5.785,Yc(.6,5.785),.6]]))[0]; p[4]=60.5-q[0]; p[5]=196.9-q[1]; return p
def rot(P,yh,zh,th):
    y,z=P[:,1]-yh,P[:,2]-zh; c,s=np.cos(th),np.sin(th); return np.c_[P[:,0],yh+y*c-z*s,zh+y*s+z*c]
def door(p,th):
    Xf,zt=p[6],p[7]; Xr=Xf+1.08; zs=zt-1.19; z=np.linspace(zt,zs,40); yh=Yc(zt,Xf)
    F=np.c_[np.full(40,Xf),Yc(z,Xf),z]; A=np.c_[np.full(40,Xr),Yc(z,Xr),z]; x=np.linspace(Xf,Xr,20)
    B=np.c_[x,Yc(np.full(20,zs),x),np.full(20,zs)]; T=np.c_[x,Yc(np.full(20,zt),x),np.full(20,zt)]
    M=np.c_[x,Yc(np.full(20,.3),x),np.full(20,.3)]
    return [rot(C,yh,zt,th) for C in (F,A,B,T,M)]
def over(p,ths,nm):
    im=Image.open('z657d.png').convert('RGB'); d=ImageDraw.Draw(im)
    def pl(P,col,w=2): d.line([((u-50)*9,(v-90)*9) for u,v in proj(p,P)],fill=col,width=w)
    for C in door(p,0): pl(C,(0,160,0),2)
    for th,col in zip(ths,((230,0,0),(0,80,255),(230,120,0))):
        for C in door(p,np.radians(th)): pl(C,col,2)
    im.crop((0,60,1170,1450)).save(nm); print(nm)
if __name__=='__main__':
    pa=np.load('porte_pa.npy')
    over(fixfit(69,48,32.8),(110,125),'k1.png'); over(pa,(110,125),'k2.png')
