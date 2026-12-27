# -*- coding: utf-8 -*-
"""marquages lus sur l'image c_pale de la video, ramenes sur la surface courbe de la pale (et non sur la corde)"""
import sys; sys.dont_write_bytecode=True
import numpy as np, json
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Rot
W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/"
sys.argv=["x",W+"cone",W+"refs"]; src=open(W+"cone/echelle.py").read().split("R0=Rot.from_rotvec")[0]
import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): exec(src)
z=np.load(D+"/fit2.npy"); OFF=2.5; ech=(45.5-OFF)/44.0; f,rv,t=np.exp(z[0]),z[1:4],z[4:7]; Rb,ab,b30,k1,k2=z[7:12]
sys.path.insert(0,W+"nez3/helice/src"); import cotes as K
print("Rb %.2f a %.2f calage30 %.1f vrillage %.2f %.2f /10in"%(Rb,ab,b30,k1,k2))
def local(r,q):
    """point (x vers BA, y vers extrados) sur l'extrados du modele a la distance q du BA le long de la corde, repere corde non vrille"""
    ex,inn=K.section(r,80); d=np.radians(float(K.vrillage(r))); c,s=np.cos(d),np.sin(d); L=np.stack([ex[:,0]*c+ex[:,1]*s,-ex[:,0]*s+ex[:,1]*c],1); a=L[0]; o=np.argsort(a[0]-L[:,0]); u=(a[0]-L[:,0])[o]
    return np.array([a[0]-q,np.interp(q,u,L[o,1])]),a[0]-L[-1,0]
def P3(r,q,plat=False):
    (x,y),c=local(r,q); y=0. if plat else y; zz=(r-30)/10; b=np.deg2rad(b30-(k1*zz+k2*zz*zz)); th=PH+2*s72
    ax=ab+x*np.sin(b)+y*np.cos(b); tg=x*np.cos(b)-y*np.sin(b); return np.array([[ax,r*np.cos(th)-tg*np.sin(th),r*np.sin(th)+tg*np.cos(th)]])/Rb,c
def inv3(P,plat=False):
    X=np.array([151.35+0.6*P[0],56.76+0.6*P[1]]); best=None
    for r0,q0 in ((44,2),(35,3),(24,3),(16,3)):
        s=least_squares(lambda v: proj(P3(v[0],max(v[1],0),plat)[0],f,rv,t)[0]-X,[r0,q0])
        if best is None or s.cost<best.cost: best=s
    r,q=best.x; c=P3(r,max(q,0))[1]; return round(r,2),round(q,2),round(q/c,3),round(float(np.sqrt(2*best.cost)),2)
def u(px): return (180+(px[0]-121)/9,360+(px[1]-151)/9)
G={"bout du degivreur BA->coin":[u((95,170)),u((200,155)),u((330,150)),u((420,190))],
 "bord caoutchouc":[u((640,340)),u((840,520)),u((1021,740)),u((1230,910))],
 "bord zone epaisse":[u((860,640)),u((1021,770)),u((1201,930))],
 "bord du film":[u((1130,691)),u((1310,871)),u((1430,1000))],
 "metal, bord interieur":[(75,120),(71.7,140),(70.3,180),(72.3,200),(78.3,221.7),(100,260),(128.3,300),(156.7,331.7),(179.3,355)],
 "autocollant bouts":[(188.7,298),(248.7,350)],"autocollant cotes":[(228,313),(208,330)],
 "argent/noir":[(72.7,148.3),(120,142.5),(165,137.3)],"noir/blanc":[(70.7,156),(120,153),(173.3,151.7)],"blanc/noir":[(70,165),(120,166),(186.7,170.7)]}
for k,v in G.items(): print(k); print("   courbe (R, pouces depuis BA, fraction, residu px) :",[inv3(P) for P in v]); print("   corde plate                                      :",[inv3(P,True)[:3] for P in v])
