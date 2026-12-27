# -*- coding: utf-8 -*-
"""longueur du cone dans le repere helice (pose tiree des pales) et dans le repere capot : bord arriere, pointe"""
from fente_moi import *
import json
POSE=json.load(open(W+"/relecture_nez/helice/poses.json"))
def cam_h(k):
    C=cam(k); p=POSE[k]; Rt=Rot.from_euler("xy",[-p[2],p[3]],degrees=True).as_matrix(); C2=dict(C); C2["R"]=C["R"]@Rt; C2["pos"]=Rt.T@(C["pos"]-np.array(p[4:7])); return C2
TIP=dict(n330kt=(246.7,2258.7),fhahf651=(307.4,1176.7),fhahf554=(255,1114.5),n961pg=(5699.5,2017),n960dh=(414.6,1293.7),oeemh=(758.9,1629.1))
Y=dict(n330kt=(2076,2200,8),fhahf651=(1136,1230,6),fhahf554=(1076,1176,6),n961pg=(1888,1934,6),n960dh=(1258,1286,4),oeemh=(1564,1632,6))
XG=dict(n330kt=([2018,2048,2077,2107,2136,2166,2192,2240],[939,951.6,959.5,964.5,968.4,970.9,972,972.8],16),
 fhahf651=([1091,1116.7,1130,1140,1150,1160,1170,1180,1190,1200,1210,1220,1230,1240],[550.6,544.8,543.7,543.1,542.8,542.7,543.1,543.6,544,544.6,545.4,546.4,547.9,549.4],7),
 fhahf554=([1050,1060,1070,1080,1090,1100,1110,1120,1130,1140,1150,1160,1170,1180],[468.1,466.7,465,463.6,462.9,462.6,462.6,462.7,463.1,464.1,465.2,466.3,468,470],7),
 n961pg=([1868,1886,1904,1922,1937],[5277,5272,5268.7,5266.5,5265.5],10),n960dh=([1240,1290],[670,670],7),oeemh=([1542,1554,1562,1571,1580,1589,1597,1606,1615,1624,1632],[947,960,968.5,975,979.7,983,985.6,987.5,988.2,988.5,987.7],7))
t=np.linspace(0,2*np.pi,2881)
def a_cercle(C,R,x,y):
    """station a du cercle (R, axe du repere) dont le bord visible passe par (x,y)"""
    f=lambda a: (lambda q,v:(lambda o: np.interp(y,q[v][o,1],q[v][o,0])-x)(np.argsort(q[v][:,1])))(*vis(C,R,a))
    A=np.linspace(-9,1,41); F=np.array([f(a) for a in A]); i=np.where(np.sign(F[:-1])!=np.sign(F[1:]))[0]
    if not len(i): return np.nan
    i=i[0]; return A[i]-F[i]*(A[i+1]-A[i])/(F[i+1]-F[i])
def vis(C,R,a):
    X=np.stack([R*np.cos(t),R*np.sin(t),0*t+a],1); v=((C["pos"]-X)*np.stack([np.cos(t),np.sin(t),0*t],1)).sum(1)>0; q=proj(C,X); 
    s=np.sign(C["pos"][0]); v&=(np.cos(t)*s>-.2); return q,v
def a_pointe(C,T):
    A=np.linspace(15,30,301); q=proj(C,np.stack([0*A,0*A,A],1)); return np.interp(0,(q[:,0]-T[0])*np.sign(q[-1,0]-q[0,0]),A)
if __name__=="__main__":
    for nom,cm in (("repere helice (pales)",cam_h),("repere fuselage",cam)):
        print(nom)
        for k in TIP:
            C=cm(k); L=[]
            for y in range(*Y[k]):
                x0=np.interp(y,XG[k][0],XG[k][1]); r=ligne(k,y,x0-XG[k][2],x0+XG[k][2],h=2 if k in("n330kt","n961pg") else 1); s=1 if C["pos"][0]>0 else -1
                xc,xk=(r[0],r[1]) if s>0 else (r[1],r[0]); L.append((a_cercle(C,9.92,xc,y),a_cercle(C,10.1,xk,y)))
            L=np.array(L); m=np.nanmedian(L,0); sd=np.nanstd(L,0); at=a_pointe(C,TIP[k]); print("  %-9s bord arriere cone a %.2f (+-%.2f)  bord capot a %.2f (+-%.2f)  fente %.2f  pointe a %.2f  longueur %.2f"%(k,m[0],sd[0],m[1],sd[1],m[0]-m[1],at,at-m[0]))
