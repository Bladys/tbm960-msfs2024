# -*- coding: utf-8 -*-
"""bande claire (tranche superieure du rail) sur la photo DGA : ramenee sur le cylindre de rayon R autour de l'axe virtuel -> (angle, t)"""
import sys; sys.dont_write_bytecode=True
sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/volet")
from retour_dga import *
def cyl(u,v,R,r):
    C,D=rayon_px(u,v); c0=R.sht(C)/25.4; d=np.array([D@G.R_VOLET,D@G.H_VOLET,D@G.U_VOLET]); r=r/25.4; a=d[0]**2+d[1]**2; b=c0[0]*d[0]+c0[1]*d[1]; q=c0[0]**2+c0[1]**2-r*r; e=b*b-a*q
    if e<0: return None
    k=(-b-np.sqrt(e))/a; p=c0+k*d; return np.degrees(np.arctan2(p[0],p[1])),p[2]*25.4,p[0]*25.4,p[1]*25.4
for nom,R,o,k,L,rr in (("rail E",G.RAIL_E,(690,1505),10.,{"clair haut":(345,245),"clair 1":(385,310),"clair 2":(440,410),"clair 3":(490,510),"clair 4":(545,620),"brun haut":(280,250),"brun 2":(400,440),"brun 3":(480,560),"vert 1":(450,330),"vert 2":(530,460),"vert 3":(600,570)},(270,282,290,300)),
    ("rail I",G.RAIL_I,(1640,1175),8.,{"clair haut":(350,130),"clair 1":(400,190),"clair 2":(450,260),"clair 3":(510,345),"clair 4":(570,440)},(455,471,480))):
    print(nom)
    for n,(x,y) in L.items():
        u,v=o[0]+x/k,o[1]+y/k; print("  %-11s px (%.1f, %.1f)"%(n,u,v)," ; ".join("R %d : ang %.1f t %.0f (s %.0f h %.0f)"%((r,)+q) if (q:=cyl(u,v,R,r)) else "R %d : rien"%r for r in rr))
