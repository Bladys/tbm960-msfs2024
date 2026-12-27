import sys; sys.path.insert(0,sys.argv[1])
import numpy as np, pickle
from camera import *
from scipy.optimize import least_squares
from scipy.ndimage import map_coordinates, gaussian_filter1d
from PIL import Image
def charge(n):
    f,C,R,cx,cy,m=pickle.load(open(f"{sys.argv[1]}/{n}.pkl","rb")); c=Cam(2*cx,2*cy,m); c.f,c.C,c.R=f,C,R; return c
xa=np.array([3.0,5.9,6.6,7.15,8.05,9.0,9.82,10.3]); fa=np.array([.96,.96,.93,.90,.763,.55,.36,.25])
def Y(z,x): return H(z)*np.interp(x,xa,fa)/.96
c=charge("7rn")
def pt(p,s=1,off=0.,x0=5.8,z0=.9):
    r=least_squares(lambda q:c.proj((q[0],s*(Y(q[1],q[0])-off),q[1]))-np.array(p,float),[x0,z0]); x,z=r.x; return np.array([x,s*(Y(z,x)-off),z])
def pas(L,o,f,s,off=0.,x0=5.8,z0=.9,nom=""):
    P=[pt((o[0]+a/f,o[1]+b/f),s,off,x0,z0) for a,b in L]
    d=[np.linalg.norm(P[i+1]-P[i])*1000 for i in range(len(P)-1)]
    print(nom,"| Z",round(P[0][2],3),"->",round(P[-1][2],3),"| bras",round(P[0][0],3),"->",round(P[-1][0],3)); print("   pas mm",np.round(d,1))
    return np.array(d)
F=[(55,160),(92,230),(125,292),(152,364),(178,434),(204,506),(227,578),(248,650),(262,724),(277,798),(290,873),(303,950),(314,1024),(324,1101),(330,1147),(338,1197),(344,1250),(350,1302),(354,1352),(363,1397),(369,1471),(376,1546),(381,1621),(387,1697),(393,1772)]
d=pas(F,(880,255),9,-1,.02,5.45,1.2,"cadre AV issue de secours, aile AR"); print("   moyenne haut",round(d[:13].mean(),1),"serre",round(d[13:19].mean(),1),"bas",round(d[19:].mean(),1))
H1=[(270+42*i,222+ (240-222)*i/16*.2) for i in range(17)]
d=pas(H1,(655,575),10,1,0,5.7,.33,"recouvrement bas, rang superieur (points blancs)"); print("   moyenne",round(d.mean(),1))
H2=[(1015,240),(1070,240),(1127,240),(1185,240),(1240,240),(1305,238),(1385,238),(1455,240)]
d=pas(H2,(655,575),10,1,0,5.9,.33,"recouvrement bas, rang superieur (points noirs, partie AR)"); print("   moyenne",round(d.mean(),1))
H3=[(322,300),(380,300),(437,300),(493,300),(562,298),(640,298),(720,296),(815,298),(905,298)]
d=pas(H3,(655,575),10,1,0,5.7,.33,"recouvrement bas, rang inferieur"); print("   moyenne",round(d.mean(),1))
a=pt((700,597)); b=pt((700,604.6)); e=pt((700,608.8)); print("ecart rangs mm",round(np.linalg.norm(a-b)*1000,1),"rang inferieur -> bord de tole",round(np.linalg.norm(b-e)*1000,1))
J1=[(290,600),(290,718),(288,830),(285,942),(297,1055),(288,1160),(288,1268),(292,1380),(298,1500),(302,1615),(311,1722)]
d=pas(J1,(740,270),9,1,0,6.03,.9,"montant AV porte, rang milieu"); print("   moyenne",round(d.mean(),1))
J2=[(362,630),(372,683),(368,745),(370,800)]; d=pas(J2,(740,270),9,1,0,6.05,.9,"montant AV porte, rang bord 1"); print("   moyenne",round(d.mean(),1))
J3=[(360,988),(362,1040),(370,1105),(362,1175),(372,1235),(362,1300)]; d=pas(J3,(740,270),9,1,0,6.05,.9,"montant AV porte, rang bord 2"); print("   moyenne",round(d.mean(),1))
J4=[(204,465),(197,577),(192,683)]; d=pas(J4,(740,270),9,1,0,6.0,.9,"montant AV porte, rang AV"); print("   moyenne",round(d.mean(),1))
for n,p in (("rang AV",(192,683)),("rang 2",(236,683)),("rang milieu",(290,718)),("rang bord",(372,683)),("bord ouverture",(402,683))): q=pt((740+p[0]/9,270+p[1]/9),1,0,6.0,.9); print("   ",n,"bras",round(q[0],3),"Z",round(q[2],3))
S1=[(40,1112),(92,1100),(137,1087)]; d=pas(S1,(740,270),9,1,0,6.0,.8,"lisse haute, points noirs"); print("   moyenne",round(d.mean(),1))
# spectre sur le recouvrement
im=np.asarray(Image.open(sys.argv[2]).convert("L"),float)
def spectre(p0,p1,s,off,nom,lo=8,hi=60):
    t=np.linspace(0,1,1200); X=p0[0]+(p1[0]-p0[0])*t; Yp=p0[1]+(p1[1]-p0[1])*t
    v=np.mean([map_coordinates(im,[Yp+k,X],order=3) for k in (-.7,0,.7)],0)
    G=np.array([pt((X[i],Yp[i]),s,off,5.8,.35 if p0[1]>550 else .9) for i in range(0,1200,60)]); a=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(G,axis=0),axis=1))])*1000
    A=np.interp(np.arange(1200),np.arange(0,1200,60),a); g=np.linspace(0,A[1139],2048); w=np.interp(g,A,v); w=w-gaussian_filter1d(w,len(g)*40/g[-1]); w*=np.hanning(len(w))
    P=np.linspace(lo,hi,1500); E=np.array([abs(np.sum(w*np.exp(-2j*np.pi*g/p))) for p in P]); k=[i for i in range(1,len(P)-1) if E[i]>E[i-1] and E[i]>E[i+1]]; k=sorted(k,key=lambda i:-E[i])[:5]
    print(nom,"longueur mm",round(g[-1]),"pas dominants",[(round(P[i],1),round(E[i])) for i in k])
spectre((672,597.2),(752,597.6),1,0,"recouvrement rang sup AV"); spectre((672,599.2),(752,599.4),1,0,"recouvrement rang sup, ombre"); spectre((672,604.6),(752,605),1,0,"recouvrement rang inf AV"); spectre((754,598.8),(800,599),1,0,"recouvrement rang sup AR"); spectre((754,604.8),(800,605.6),1,0,"recouvrement rang inf AR")
