# N2PD redressee dans le plan de la rampe (lace), graduee en pouces ; meme chose pour un rendu sous la meme camera
import sys; sys.path.insert(0,".")
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import pj
from plan_n2 import v, k
f=ImageFont.truetype("arial.ttf",15); PSI,X0,A0=3.64,24.2,-197.06
def H(s,y,z,psi=PSI,x0=X0,a0=A0):
    c,t=np.cos(np.radians(psi)),np.sin(np.radians(psi)); return np.stack([x0+(s-x0)*c+z*t,y,a0+(s-x0)*t-z*c],-1)     # z vers l'arriere (vers la camera)
def rect(im,s0,s1,y0,y1,z,ech,pas=1.,lo=15,hi=110,g=.8,psi=PSI,a0=A0,grille=True,miroir=False):
    s=np.arange(s0,s1,1/ech); y=np.arange(y1,y0,-1/ech); S,Y=np.meshgrid(s,y); q=(pj.px("n2_H",H(S,Y,np.full_like(S,z),psi,X0,a0).reshape(-1,3))-(v["x0"],v["y0"]))*k; q=q.reshape(S.shape+(2,)); x,yy=q[...,0],q[...,1]; A=np.asarray(im).astype(float)
    ok=(x>0)&(yy>0)&(x<A.shape[1]-2)&(yy<A.shape[0]-2); x=np.clip(x,0,A.shape[1]-2); yy=np.clip(yy,0,A.shape[0]-2); i,j=x.astype(int),yy.astype(int); u,w=(x-i)[...,None],(yy-j)[...,None]; Z=(A[j,i]*(1-u)+A[j,i+1]*u)*(1-w)+(A[j+1,i]*(1-u)+A[j+1,i+1]*u)*w; Z[~ok]=0
    o=Image.fromarray((255*np.clip((Z-lo)/(hi-lo),0,1)**g).astype("uint8")); d=ImageDraw.Draw(o)
    if grille:
        for t in np.arange(np.ceil(s0/pas)*pas,s1,pas): d.line(((t-s0)*ech,0,(t-s0)*ech,8),fill="yellow"); d.text(((t-s0)*ech+2,0),"%g"%t,font=f,fill="yellow")
        for t in np.arange(np.ceil(y0/pas)*pas,y1,pas): d.line((0,(y1-t)*ech,8,(y1-t)*ech),fill="yellow"); d.text((10,(y1-t)*ech-8),"%g"%t,font=f,fill="yellow")
    return o
if __name__=="__main__":
    im=Image.open("ref/n2_rampe.jpg").convert("RGB")
    rect(im,21.6,26.8,7.4,10.6,.15,220,.5).save("vues/rc_col.png"); rect(im,21.4,32.0,-2.0,6.4,.30,110,.5).save("vues/rc_genou.png")
