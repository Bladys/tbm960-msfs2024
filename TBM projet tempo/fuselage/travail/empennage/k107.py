# k107.py : sections et joints du cone, bord du plan biais, contour du plan et des profondeurs projetes sur la photo arriere du 960 (guide p.45)
import numpy as np, sys
from sansblender import E
from cam45 import pr, tourne, M
from PIL import Image, ImageDraw
v=np.load("cam45.npy"); x0,y0,x1,y1=(float(t) for t in (sys.argv[1:5] if len(sys.argv)>4 else (300,60,460,302))); W=1500 if x1-x0>200 else 1100; s=W/(x1-x0)
i=Image.open("../../recherche/empennage/g960/p45_1.png").convert("RGB").transform((W,int((y1-y0)*s)),Image.EXTENT,(x0,y0,x1,y1),Image.BICUBIC); o=i.copy(); d=ImageDraw.Draw(i)
def tr(P,c,w=2,vis=None):
    q=(pr(v,P)-[x0,y0])*s; d.line([tuple(t) for t in q],fill=c,width=w)
t=np.linspace(0,2*np.pi,181)
def sec(a): return np.stack([*np.moveaxis(E.coque(np.where(t<np.pi,t,2*np.pi-t),np.full(181,a)),-1,0)],-1)*np.stack([np.where(t<np.pi,1,-1),np.ones(181),np.ones(181)],-1)
for a,c in ((-365.3,(255,0,255)),(-375,(255,160,0)),(-380,(255,160,0)),(-386.3,(255,0,0)),(-392,(0,160,255)),(-398,(0,160,255))): tr(sec(a),c)
P=sec(-400.); 
for _ in range(40): a=E.A_BOUT(P[:,1]); P=np.stack([*np.moveaxis(E.coque(np.where(t<np.pi,t,2*np.pi-t),a),-1,0)],-1); P[:,0]*=np.where(t<np.pi,1,-1)
tr(P,(0,255,0))
for r in (1.05,.80,.985): f=np.linspace(0,2*np.pi,61); n=E.N_FEU; u=np.array([1.,0,0]); w=np.cross(n,u); tr(E.C_FEU+r*(np.cos(f)[:,None]*u+np.sin(f)[:,None]*w),(255,255,0),1)
q=Image.new("RGB",(2*W+6 if W<1400 else W,i.height*(1 if W<1400 else 2)+6)); q.paste(o,(0,0)); q.paste(i,(W+6,0) if W<1400 else (0,i.height+6)); q.save("ref/q5.jpg",quality=92); print(q.size)
