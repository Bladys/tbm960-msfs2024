# -*- coding: utf-8 -*-
"""ecrit n2_vues.json : cameras N2PD (dans H, et ramenee sur la pose deployee du modele) au format de photos_fus.json, et les photos detourees non distordues n2_<vue>.jpg"""
import sys, json, numpy as np
sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/src")
import calage as C, mouv_fus_escalier as K
from PIL import Image
q=np.load("cam_n2_8_4.npy"); c=q[:8]; print("camera",np.round(c,3)); R=C.rx("z",c[5])@C.rx("x",c[4])@C.rx("y",c[3])
Ro,o=C.pose(q[8:14]); print("pose n2",np.round(o,3)); print(np.round(Ro,4)); print("E0"); print(np.round(K.E0,4))
P=np.eye(4); P[:3,:3]=Ro; P[:3,3]=o; D=K.E0@np.linalg.inv(P); pos=D[:3,:3]@c[:3]+D[:3,3]; R2=R@D[:3,:3].T
cams={"n2_H":dict(pos=c[:3].tolist(),R=R.tolist(),f=float(c[6]),w=3840,h=5760),"n2_E":dict(pos=pos.tolist(),R=R2.tolist(),f=float(c[6]),w=3840,h=5760)}
V=C.W+"/fuselage/recherche/photos/vues/"; SRC=[(V+"n2pd_pied.png",814.4,4270.,1.6),(V+"n2pd_marches.png",651.,3720.,1.0625),(V+"n2pd_rampe.png",None,None,None)]
CADRE={"n2_bas":("n2_E",830,4270,1500,1170,"cabine:1"),"n2_mi":("n2_E",800,3720,1600,1248,"cabine:1"),"n2_tout":("n2_E",660,3600,2000,1560,"cabine:1")}
vues={}
for n,(ph,x0,y0,w,h,e) in CADRE.items():
    vues[n]=dict(photo=ph,x0=x0,y0=y0,w=w,h=h,etat=e,centre=[36,-30,-208],large=22); W_=1200; H_=int(W_*h/w); X,Y=np.meshgrid(x0+(np.arange(W_)+.5)*w/W_,y0+(np.arange(H_)+.5)*h/H_)
    x,y=(X-1920)/c[6],(Y-2880)/c[6]; g=1+c[7]*(x*x+y*y); Xd,Yd=1920+c[6]*x*g,2880+c[6]*y*g      # pixel distordu de chaque pixel ideal
    out=np.zeros(X.shape+(3,)); fait=np.zeros(X.shape,bool)
    for f,sx,sy,k in SRC:
        if sx is None: continue
        A=np.asarray(Image.open(f).convert("RGB"),float); U,Vv=(Xd-sx)*k,(Yd-sy)*k; ok=(U>1)&(Vv>1)&(U<A.shape[1]-2)&(Vv<A.shape[0]-2)&~fait; xi,yi=U[ok].astype(int),Vv[ok].astype(int); fx,fy=(U[ok]-xi)[:,None],(Vv[ok]-yi)[:,None]
        out[ok]=A[yi,xi]*(1-fx)*(1-fy)+A[yi,xi+1]*fx*(1-fy)+A[yi+1,xi]*(1-fx)*fy+A[yi+1,xi+1]*fx*fy; fait|=ok
    Image.fromarray(out.astype(np.uint8)).save("ref/%s.jpg"%n,quality=92); print(n,W_,H_)
json.dump(dict(cameras=cams,vues=vues),open("n2_vues.json","w"),indent=1)
