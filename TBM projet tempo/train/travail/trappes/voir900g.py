# -*- coding: utf-8 -*-
"""voir900.py -- <blend> <dossier> nom=... (camera recalee m_porte900g, centre optique libre) : la porte droite du modele vue du point de vue calcule de la photo z1ljcq (TBM 900), cadre 1280 x 720."""
import sys, json, numpy as np
W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/"; T=W+"travail/trappes/"; sys.path.insert(0,W+"src")
B=[a for a in sys.argv if a.startswith("b900=")]; [sys.argv.remove(a) for a in B]
src=open(W+"src/voir_train.py",encoding="utf-8").read(); __file__=W+"src/voir_train.py"; exec(compile(src,__file__,"exec"),globals())
import cotes_train as K
def norme(v): return np.asarray(v)/np.linalg.norm(v)
def cadre(c,a):
    p,d=K._charniere(c); o=p+(a-p[2])/d[2]*d; U=np.array([-c,0,0.0]); U=norme(U-(U@d)*d); V=-c*np.cross(d,U); return np.c_[U,V,d],o
def R_(d,roll):
    d=d/np.linalg.norm(d); up=np.array([0,-1.0,0]); r=np.cross(d,up); r/=np.linalg.norm(r); dn=np.cross(d,r); co,si=np.cos(roll),np.sin(roll); return np.array([co*r+si*dn,-si*r+co*dn,d])
X=json.load(open(T+"cam900g.json"))["1"][0]; MM=R_(np.array([np.cos(X[3])*np.cos(X[4]),np.sin(X[4]),np.sin(X[3])*np.cos(X[4])]),X[5])
for i,q in enumerate([dict(C=X[:3],M=MM.tolist(),f=X[6])]):
    R0,o=cadre(-1,K.A_AVANT); H=K.m_porte(-1,K.ouverture(-1)); R0=np.asarray(H)[:3,:3]@R0; o=np.asarray(H)[:3,:3]@o+np.asarray(H)[:3,3]
    a,u,v=q["C"]; pos=o+R0@np.array([u,v,a-K.A_AVANT]); Mr=np.array(q["M"])          # lignes : droite, bas, avant, en (a,u,v)
    ax=[R0@np.array([r[1],r[2],r[0]]) for r in Mr]; M=Matrix(np.c_[ax[0],-ax[1],-ax[2]].tolist()); M=(VB3@M).to_4x4(); M.translation=(VB3@Vector(pos))*IN; cam.matrix_world=M
    print("DET",np.linalg.det(np.c_[ax[0],-ax[1],-ax[2]]))
    cam.data.sensor_fit="HORIZONTAL"; cam.data.sensor_width=36; cam.data.lens=q["f"]/1280*36; cam.data.shift_x=.5-X[8]/1280; cam.data.shift_y=(X[9]-360)/1280; cam.data.clip_start=.005
    ce=Vector(o+R0@np.array([3,0,-35.])); lumiere(ce,(Vector(pos)-ce).normalized(),20); r=SC.render
    if B: x0,y0,x1,y1,k=map(float,B[0][5:].split(":")); r.use_border=True; r.use_crop_to_border=True; r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=x0/1280,x1/1280,1-y1/720,1-y0/720
    else: k=1.25
    rend(OUT+"/%s%d.png"%(Q.get("nom","z900_"),i),int(1280*k),int(720*k))
