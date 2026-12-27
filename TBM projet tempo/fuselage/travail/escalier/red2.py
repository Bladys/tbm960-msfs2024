# -*- coding: utf-8 -*-
"""rectifie photo et rendu sur un plan du repere local (K.E0) : red2.py plan val a0,a1,b0,b1 k sortie vue [vue...]   plan f : axes u, v a f = val ; plan s : face avant de la semelle avant (abscisse f, ordonnee s le long du bord) ; plan t : idem limon arriere"""
import sys, numpy as np
sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/src")
import calage as C, mouv_fus_escalier as K, cotes_fuselage as F
from PIL import Image, ImageDraw
W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/"
def prend(im,U):
    A=np.asarray(im,float); X,Y=U[...,0],U[...,1]; ok=(X>1)&(Y>1)&(X<A.shape[1]-2)&(Y<A.shape[0]-2); xi,yi=np.where(ok,X,1).astype(int),np.where(ok,Y,1).astype(int); fx,fy=(np.where(ok,X,1)-xi)[...,None],(np.where(ok,Y,1)-yi)[...,None]
    B=A[yi,xi]*(1-fx)*(1-fy)+A[yi,xi+1]*fx*(1-fy)+A[yi+1,xi]*(1-fx)*fy+A[yi+1,xi+1]*fx*fy; B[~ok]=0; return B.astype(np.uint8)
def grille(plan,val,z,k):
    a0,a1,b0,b1=z; na,nb=int((a1-a0)*k),int((b1-b0)*k); a=a0+(np.arange(na)+.5)/k; b=b1-(np.arange(nb)+.5)/k; A,B=np.meshgrid(a,b)
    if plan=="f": P=np.stack([A,B,np.full_like(A,val)],-1)
    else:
        E=[(3.9,.15),(5.5,-3.4),(12.4,-10.45),(16.0,-14.71)] if plan=="s" else [(4.17,.40),(5.33,-2.83),(6.83,-5.17),(9.0,-8.42),(10.67,-10.0),(12.17,-11.5),(13.83,-13.33),(15.42,-15.33)]
        E=np.array(E); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(E,axis=0),axis=1))]; P=np.stack([np.interp(-B,s,E[:,0]),np.interp(-B,s,E[:,1]),A],-1)
    return P
def planche(plan,val,z,k,sortie,vues,dos="vues"):
    P=grille(plan,val,z,k); H=(P@K.E0[:3,:3].T+K.E0[:3,3]); L=[]
    for v in vues:
        U=C.projv(v,H.reshape(-1,3)).reshape(H.shape[:2]+(2,))
        for im in (Image.open(W+"vues_fus/%s.jpg"%v).convert("RGB"),Image.open(W+"travail/escalier/%s/r_%s.png"%(dos,v)).convert("RGB").resize((1200,936))):
            I=Image.fromarray(prend(im,U)); d=ImageDraw.Draw(I); f=(255,0,255); a0,a1,b0,b1=z
            for t in np.arange(np.ceil(a0),a1): X=(t-a0)*k; d.line([(X,0),(X,10)],fill=f); d.text((X+2,0),"%d"%t,fill=f)
            for t in np.arange(np.ceil(b0),b1): Y=(b1-t)*k; d.line([(0,Y),(10,Y)],fill=f); d.text((2,Y),"%d"%t,fill=f)
            L.append(I)
    im=Image.new("RGB",(sum(q.width for q in L)+8*len(L),L[0].height),"white"); x=0
    for q in L: im.paste(q,(x,0)); x+=q.width+8
    im.save(sortie,quality=91); print(sortie,im.size)
if __name__=="__main__":
    a=sys.argv; planche(a[1],float(a[2]),[float(q) for q in a[3].split(",")],float(a[4]),a[5],a[6:])
