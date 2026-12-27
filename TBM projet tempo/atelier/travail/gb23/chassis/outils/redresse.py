# -*- coding: utf-8 -*-
"""redresse un morceau de la photo du constructeur sur un plan x = constante (camera calee par le module carrosserie) : image en (a, h), avec grille en mm"""
import sys, json, numpy as np
from PIL import Image, ImageDraw
A='C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/'
C=json.load(open(A+'travail/gb23/carrosserie/camera_photo.json')); R=np.array(C['R']); t=np.array(C['t']); f,cx,cy=C['f'],C['cx'],C['cy']
IM=np.asarray(Image.open(A+'gb23/refs/photo_gb23.png').convert('RGB'),float)
def proj(X):
    Y=np.asarray(X,float)@R.T+t; return cx+f*Y[...,0]/Y[...,2], cy+f*Y[...,1]/Y[...,2]
def redresse(nom,x,a0,a1,h0,h1,k=3,pas=20,du=0,dv=0):
    a=np.arange(a0,a1,1/k); h=np.arange(h1,h0,-1/k); AA,HH=np.meshgrid(a,h); u,v=proj(np.stack([np.full(AA.shape,float(x)),HH,AA],-1)); u=u+du; v=v+dv
    i=np.clip(np.floor(v-.5).astype(int),0,IM.shape[0]-2); j=np.clip(np.floor(u-.5).astype(int),0,IM.shape[1]-2); fv=np.clip(v-.5-i,0,1)[...,None]; fu=np.clip(u-.5-j,0,1)[...,None]
    Z=(IM[i,j]*(1-fu)+IM[i,j+1]*fu)*(1-fv)+(IM[i+1,j]*(1-fu)+IM[i+1,j+1]*fu)*fv
    q=Image.fromarray(np.clip(Z*1.25+8,0,255).astype('uint8')); d=ImageDraw.Draw(q)
    for g in range(int(np.ceil(a0/pas))*pas,int(a1)+1,pas):
        X=(g-a0)*k; d.line((X,0,X,q.height),fill=(255,90,90) if g%100 else (255,0,0),width=1); d.text((X+2,1),str(g),fill=(255,255,0))
    for g in range(int(np.ceil(h0/pas))*pas,int(h1)+1,pas):
        Y=(h1-g)*k; d.line((0,Y,q.width,Y),fill=(90,220,90) if g%100 else (0,255,0),width=1); d.text((1,Y+1),str(g),fill=(255,255,0))
    q.save(A+'travail/gb23/chassis/refs/'+nom+'.png'); print(nom,q.size)
if __name__=='__main__':
    redresse('r_roue_ar',-290,-450,-90,-20,330,3)
    redresse('r_chape',-60,400,650,-20,350,4)
    redresse('r_batterie',-181,-650,-290,90,480,3)
    redresse('r_equerre',-227,-130,430,90,240,2)
