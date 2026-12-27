# -*- coding: utf-8 -*-
"""mon ajustement : milieu de la fente cone/capot (cercle R 10.0) + pointe du cone, camera calee sur le fuselage"""
import sys; sys.dont_write_bytecode=True
sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/relecture_nez/helice")
from outils import *
from scipy.optimize import least_squares
def z(x0,y0,e,L): return np.array([(x0+x/e,y0+y/e) for x,y in L],float)
OBS={}
OBS["n330kt"]=(z(880,1960,3.4,[(202,200),(243,300),(270,400),(287,500),(300,600),(309,700),(313,790),(303,1420),(294,1500),(278,1600),(246,1700)]),(246.7,2258.7))
OBS["fhahf651"]=(z(510,1080,9,[(313,330),(303,450),(298,540),(295,630),(294,720),(298,810),(302,900),(306,990),(311,1080),(319,1170),(328,1260),(341,1350),(355,1440)]),(307.4,1176.7))
OBS["fhahf554"]=(z(440,1020,9,[(253,270),(240,360),(225,450),(212,540),(206,630),(203,720),(203,810),(204,900),(208,990),(217,1080),(227,1170),(237,1260),(252,1350),(270,1440)]),(255,1114.5))
OBS["n961pg"]=(z(5230,1850,5.5,[(231,200),(213,300),(201,400),(194,470),(192,1060)]),(5699.5,2017))
OBS["n960dh"]=(z(630,1200,8,[(322,380),(320,450),(319,520),(320,600),(320,680),(327,1080),(327,1180),(328,1250)]),(414.6,1293.7))
OBS["oeemh"]=(z(890,1520,8,[(462,180),(560,275),(628,340),(680,410),(718,480),(745,550),(765,620),(780,690),(786,760),(788,830),(782,900)]),(758.9,1629.1))
def axe(rx,ry): return Rot.from_euler("xy",[-rx,ry],degrees=True).as_matrix()
t=np.linspace(0,2*np.pi,1441)
def modele(C,p,R=10.0,lt=26.9):
    ac,rx,ry,tx,ty=p; M=axe(rx,ry); X=np.stack([R*np.cos(t),R*np.sin(t),0*t],1)@M.T+[tx,ty,ac]; c=np.array([tx,ty,ac]); vis=((C["pos"]-X)*(X-c)).sum(1)>0; q=proj(C,X); T=proj(C,[c+M@np.array([0,0,lt])])[0]; return q,vis,T
def resid(p,C,P,T,sx,R,wt=1.0,sig=(1e3,2,1e3,1.0,.6)):
    q,vis,Tm=modele(C,p,R); q=q[vis]; 
    d=np.sqrt(((P[:,None]-q[None])**2).sum(2)); i=d.argmin(1); e=(P[:,0]-q[i,0])
    # ecart horizontal interpole
    o=np.argsort(q[:,1]); e=P[:,0]-np.interp(P[:,1],q[o,1],q[o,0]); return np.r_[e/sx,wt*(Tm-np.array(T))/sx/2,np.array(p)/np.array(sig)-np.array([0,0,0,0,0])]
if __name__=="__main__":
    for R in (9.95,10.1):
        print("R",R)
        for k,(P,T) in OBS.items():
            C=cam(k); sx=1.0 if k in("n330kt",) else .5
            r=least_squares(resid,[-4.5,0,0,0,0],args=(C,P,T,sx,R),x_scale=[1,1,1,.3,.3]); J=r.jac; cov=np.sqrt(np.diag(np.linalg.inv(J.T@J))); e=r.fun[:len(P)]*sx
            print("%-9s a %.2f rx %+.2f ry %+.2f tx %+.2f ty %+.2f  +- ry %.2f  rx %.2f  eqm %.2f px  pointe %s" % (k,*r.x,cov[2],cov[1],np.sqrt((e**2).mean()),np.round(modele(C,r.x,R)[2]-np.array(T),1)))
