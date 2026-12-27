# -*- coding: utf-8 -*-
"""abscisses x des languettes blanches vues dans la fente du volet, photo N910ZB (fisheye equidistant r = f th) : la levre est une droite, trois points connus (bouts de la levre, pied de la cloison)"""
import sys; sys.dont_write_bytecode=True
sys.path[:0]=["C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile"]
import numpy as np, cotes_aile as G
np.set_printoptions(suppress=True,precision=1,linewidth=170)
def dire(u,v,f):
    x,y=u-512.0,v-348.5; r=np.hypot(x,y); th=r/f; return np.array([np.sin(th)*x/r,np.sin(th)*y/r,np.cos(th)])
LIP=lambda u:np.interp(u,[125,150,200,250,300,350,384,400,440,461.7,471.7],[424.3,429.3,440.3,449.4,456.3,462.8,467.0,468.6,472.0,473.6,474.0])      # hauteur de la fente relevee sur l'agrandissement
xa,xb,xc=30.75,143.2,200.95
for f in (380,410,440,470,520,600):
    A,B,C=dire(471.7,473.6,f),dire(236.5,446.8,f),dire(125.0,424.6,f); n=np.cross(A,C); n/=np.linalg.norm(n); e=np.degrees(np.arcsin(B@n)); s=(xb-xa)/(xc-xa)      # B = k((1-s) A + s q C)
    w=np.linalg.lstsq(np.stack([A,C],1),B,rcond=None)[0]; q=w[1]/w[0]*(1-s)/s; out=[]
    for u in (205.5,228.5,249.0,302.5,384.0,461.7):
        d=dire(u,LIP(u),f); w=np.linalg.lstsq(np.stack([A,C],1),d,rcond=None)[0]; r=w[1]/w[0]/q; t=r/(1+r); out.append(xa+t*(xc-xa))
    print("f",f,"ecart de B au plan (deg) %.2f"%e,"distances relatives",round(q,3),"x des taches (px 205 228 249 302 384 462) :",np.array(out))
print("ferrures du logement",G.FERRURES_LOGEMENT,"rails, plaque : I",G.RAIL_I.pt(300,370)[0],"C",G.RAIL_C.pt(0,260)[0])
