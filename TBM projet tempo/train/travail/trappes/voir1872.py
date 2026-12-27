# -*- coding: utf-8 -*-
"""voir1872.py -- <blend> <dossier> nom=... : la porte droite du modele vue par la camera recalee sur l'image 1872 de la video du 960 (cam1872_1800.json), cadre 1172 x 659 (proportions vraies)."""
import sys, json, numpy as np
W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/"; T=W+"travail/trappes/"; sys.path.insert(0,W+"src")
src=open(W+"src/voir_train.py",encoding="utf-8").read(); __file__=W+"src/voir_train.py"; exec(compile(src,__file__,"exec"),globals())
import cotes_train as K
def norme(v): return np.asarray(v)/np.linalg.norm(v)
def cadre(c,a):
    p,d=K._charniere(c); o=p+(a-p[2])/d[2]*d; U=np.array([-c,0,0.0]); U=norme(U-(U@d)*d); V=-c*np.cross(d,U); return np.c_[U,V,d],o
def R_(d,roll):
    d=d/np.linalg.norm(d); up=np.array([0,-1.0,0]); r=np.cross(d,up); r/=np.linalg.norm(r); dn=np.cross(d,r); co,si=np.cos(roll),np.sin(roll); return np.array([co*r+si*dn,-si*r+co*dn,d])
X=json.load(open(T+"cam1872_1800.json")); Mr=R_(np.array([np.cos(X[3])*np.cos(X[4]),np.sin(X[4]),np.sin(X[3])*np.cos(X[4])]),X[5]); LW,LH=1172.,938/1.4237
R0,o=cadre(-1,K.A_AVANT); H=np.asarray(K.m_porte(-1,K.ouverture(-1))); R0=H[:3,:3]@R0; o=H[:3,:3]@o+H[:3,3]
a,u,v=X[:3]; pos=o+R0@np.array([u,v,a-K.A_AVANT]); ax=[R0@np.array([r[1],r[2],r[0]]) for r in Mr]; M=Matrix(np.c_[ax[0],-ax[1],-ax[2]].tolist()); M=(VB3@M).to_4x4(); M.translation=(VB3@Vector(pos))*IN; cam.matrix_world=M
cam.data.sensor_fit="HORIZONTAL"; cam.data.sensor_width=36; cam.data.lens=X[6]/LW*36; cam.data.shift_x=.5-789.6/LW; cam.data.shift_y=(626/1.4237-LH/2)/LW; cam.data.clip_start=.005
ce=Vector(o+R0@np.array([2,0,-39.])); lumiere(ce,(Vector(pos)-ce).normalized()+Vector((0,-.6,0)),14); rend(OUT+"/%s.png"%Q.get("nom","v1872"),int(LW*1.4),int(LH*1.4))
