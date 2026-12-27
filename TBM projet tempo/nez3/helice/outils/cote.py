# -*- coding: utf-8 -*-
"""photo redressee a gauche / visionneur a droite, meme camera"""
from pose import *
import json
POSE=json.load(open(D+'/poses.json'))
def cam_hel(k):
    C=cam(k); p=POSE[k]; Rt=rotv(p[2],p[3]); C2=dict(C); C2["R"]=C["R"]@Rt; C2["pos"]=Rt.T@(C["pos"]-np.array(p[4:7])); return C2
def cote(k, mode, boite, ech, n=3000, dos='vue1', C=None, vert=False, gr=None):
    C=C or (cam(k) if mode=='fus' else cam_hel(k)); az,el,r,d=reglage(C["pos"],(0,0,0),n,n); V=vcam(az,el,r,(0,0,0),n,n)
    a=redresse(k,V,boite,ech,C); m=Image.open(D+'/%s/%s_%s.png'%(dos,k,mode)).convert('RGB'); b=m.crop(boite).resize(a.size,Image.LANCZOS)
    if gr: a=grille(a,boite[0],boite[1],ech,gr); b=grille(b,boite[0],boite[1],ech,gr)
    w,h=a.size
    if vert: im=Image.new('RGB',(w,2*h+10),(255,0,255)); im.paste(a,(0,0)); im.paste(b,(0,h+10))
    else: im=Image.new('RGB',(2*w+10,h),(255,0,255)); im.paste(a,(0,0)); im.paste(b,(w+10,0))
    return im
