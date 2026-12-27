import sys; sys.dont_write_bytecode=True
sys.path.insert(0,"H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/coque/travail/ext")
import numpy as np, surface_fuselage as S, tolerie as T, cotes_fuselage as F
from PIL import Image, ImageDraw
L0=lambda th,a: T._long(np.asarray(th,float),np.asarray(a,float))-T._long(np.zeros(np.shape(a)),np.asarray(a,float))
def sa(P):  # points H -> (s,a)
    P=np.asarray(P,float); th=np.arctan2(P[:,0],P[:,1]-S.YC(P[:,2])); return np.stack([L0(th,P[:,2]),P[:,2]],1)
def cont(n,d=0):
    k,C=F.contour(n,d); return sa(k.point(C))
ech=16; s0,s1,a0,a1=-62,62,-158,-94
im=Image.new("RGB",(int((s1-s0)*ech),int((a1-a0)*ech)),"white"); dr=ImageDraw.Draw(im); q=lambda P:[((p[0]-s0)*ech,(a1-p[1])*ech) for p in P]
for g in range(s0,s1+1,5): dr.line([((g-s0)*ech,0),((g-s0)*ech,im.size[1])],fill=(225,225,225)); dr.text(((g-s0)*ech+2,2),str(g),fill="black")
for g in range(-155,a1+1,5): dr.line([(0,(a1-g)*ech),(im.size[0],(a1-g)*ech)],fill=(225,225,225)); dr.text((2,(a1-g)*ech),str(g),fill="black")
for n,c in (("pilote","red"),("vitre_pilote","blue"),("vitre_droite","blue"),("pare_brise_g","blue"),("pare_brise_d","blue"),("F1","blue"),("R1","blue")):
    C=cont(n); dr.line(q(np.r_[C,C[:1]]),fill=c,width=2); print(n,C.min(0).round(2),C.max(0).round(2))
A=np.arange(-158,-94,1.0)
for y in (-15.6,-10,-5,0,5,10,15,20,25,30):
    for c in (1,-1):
        th=S.theta_y(np.full(len(A),float(y)),A,c); P=np.stack([L0(th,A),A],1); P=P[np.isfinite(P).all(1)]; dr.line(q(P),fill=(150,200,150)); dr.text(q(P[:1])[0],"y%g"%y,fill=(0,120,0))
for x in (0,5,10,15,20,-5,-10,-15,-20):
    th=S.theta_x(np.full(len(A),float(x)),A); P=np.stack([L0(th,A),A],1); dr.line(q(P),fill=(220,190,120)); dr.text(q(P[:1])[0],"x%g"%x,fill=(150,90,0))
im.save("H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/coque/travail/plan2d.png"); print(im.size)
