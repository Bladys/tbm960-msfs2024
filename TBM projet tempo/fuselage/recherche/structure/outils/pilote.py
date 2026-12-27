import sys; sys.path.insert(0,sys.argv[1])
import numpy as np, pickle
from camera import *
from scipy.optimize import least_squares
from PIL import Image, ImageDraw
def charge(n):
    f,C,R,cx,cy,m=pickle.load(open(f"{sys.argv[1]}/{n}.pkl","rb")); c=Cam(2*cx,2*cy,m); c.f,c.C,c.R=f,C,R; return c
xa=np.array([3.0,5.9,6.6,7.15,8.05,9.0,9.82,10.3]); fa=np.array([.96,.96,.93,.90,.763,.55,.36,.25])
def Y(z,x): return H(z)*np.interp(x,xa,fa)/.96
poly=[(4.02,1.01),(4.26,1.21),(4.49,1.41),(4.77,1.39),(4.80,.99),(4.67,.61),(4.36,.42),(4.14,.42),(4.06,.54)]
A0=np.array([4.03,Y(.57,4.03),.57]); A1=np.array([3.985,Y(.87,3.98),.87]); ax=(A1-A0)/np.linalg.norm(A1-A0)
def tourne(P,th,d=(0,0,0)):
    a=np.radians(th); v=np.array(P)-A0; R=np.eye(3)*np.cos(a)+np.sin(a)*np.array([[0,-ax[2],ax[1]],[ax[2],0,-ax[0]],[-ax[1],ax[0],0]])+(1-np.cos(a))*np.outer(ax,ax)
    return A0+R@v+np.array(d)
def dense(n=14):
    out=[]
    for i in range(len(poly)):
        a,b=np.array(poly[i]),np.array(poly[(i+1)%len(poly)])
        for t in np.linspace(0,1,n,endpoint=False): q=a+(b-a)*t; out.append((q[0],Y(q[1],q[0]),q[1]))
    return out
Dn=dense()
obsA=np.array([(832,410),(840,392),(860,383),(890,377),(910,379),(940,390),(1000,418),(1030,436),(1042,455),(1046,480),(1046,560),(1046,590),(1020,612),(990,622),(960,615),(920,600),(900,592),(885,570),(866,530),(852,500),(845,470),(838,440)],float)
c=charge("ain")
def err(th,sens,obs,c):
    k=np.array([c.proj(tourne(p,sens*th)) for p in Dn]); k2=np.vstack([k[i]+(k[(i+1)%len(k)]-k[i])*t for i in range(len(k)) for t in (0,.5)])
    return np.array([np.min(np.hypot(*(k2-o).T)) for o in obs]),k
for sens in (1,-1):
    e=[(np.mean(err(th,sens,obsA,c)[0]),th) for th in range(40,181,2)]; print("AIN sens",sens,min(e))
    if sens==(-1): pass
best=min((np.mean(err(th,s,obsA,c)[0]),th,s) for s in (1,-1) for th in range(40,181,1)); print("AIN meilleur",best)
im=Image.open(sys.argv[2]+"/ain_grand.jpg").convert("RGB"); d=ImageDraw.Draw(im)
for th,col in ((best[1]-10,(255,0,0)),(best[1],(0,255,0)),(best[1]+10,(0,0,255))):
    k=err(th,best[2],obsA,c)[1]; d.line([tuple(p) for p in k]+[tuple(k[0])],fill=col,width=1)
im.crop((800,340,1140,660)).resize((1700,1600),Image.LANCZOS).save(sys.argv[2]+"/v_pilote_ain.png")
print("--- sensibilite AIN"); 
for th in range(80,131,5): print(th, round(np.mean(err(th,1,obsA,c)[0]),1), end=" | ")
print()
c2=charge("7tc"); obsT=np.array([(283.75,165),(262.5,205),(247.5,250),(240,310),(237,375),(237.5,437.5),(240,487.5),(247.5,540),(255,575)],float)
print("--- 7TC")
for th in range(60,141,5): print(th, round(np.mean(err(th,1,obsT,c2)[0]),1), end=" | ")
print()
im=Image.open(sys.argv[2]+"/alamy_7TC.jpg").convert("RGB"); d=ImageDraw.Draw(im)
for th,col in ((90,(255,0,0)),(100,(0,255,0)),(110,(0,0,255)),(0,(255,0,255))):
    k=err(th,1,obsT,c2)[1]; d.line([tuple(p) for p in k]+[tuple(k[0])],fill=col,width=1)
im.crop((180,130,520,650)).resize((1360,2080),Image.LANCZOS).save(sys.argv[2]+"/v_pilote_7tc.png")
