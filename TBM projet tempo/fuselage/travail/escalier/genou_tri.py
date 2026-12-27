import sys; sys.path.insert(0,".")
import numpy as np
from PIL import Image
from scipy.optimize import least_squares
import pj
from rect_n2 import H
from plan_n2 import v, k
IM=dict(S=(322,662),K=(629,1047.5),K2=(810,1225),I=(1042.5,1457.5))
def bary(ph,x,y,r=2.6):
    im=np.asarray(Image.open("../../pointage/photos/%s.jpg"%ph).convert("L")).astype(float); i=np.arange(int(x-5),int(x+6)); j=np.arange(int(y-5),int(y+6)); I,J=np.meshgrid(i,j); z=im[J,I]; f=np.percentile(z,40); w=np.clip(z-f,0,None)*(np.hypot(I-x,J-y)<r); return np.array([(w*I).sum()/w.sum(),(w*J).sum()/w.sum()]),z.max()
def orig(ph,X,Y,dec):
    q={n:pj.px(ph,H(*[np.array([float(t)]) for t in p]))[0] for n,p in {"S":(30.97,5.31,0),"I":(22.55,-.93,0)}.items()}; c=(q["S"]+q["I"])/2+(0,-20); L=62; o=(int(c[0]-L),int(c[1]-L*.9)); return o[0]+(X-dec-4)/8.,o[1]+(Y-4)/8.
D={}
for nom,ph,X,Y,dec in (("K ecrou HAHF","fhahf651",462,628,0),("K ecrou DH","n960dh",1493,625,1000),("2e point DH","n960dh",1528,635,1000),("bouton DH","n960dh",1605,500,1000)):
    o=orig(ph,X,Y,dec); b,m=bary(ph,*o); D[nom]=(ph,b); print(nom,np.round(o,1),"barycentre",np.round(b,2),"max",m)
n2={n:np.array(IM[n])/k+(v["x0"],v["y0"]) for n in IM}
def res(q):
    s,y,za,zf=q; P=lambda z:H(np.array([s]),np.array([y]),np.array([z])); return np.r_[(pj.px("n2_H",P(za))[0]-n2["K"])/2.,pj.px("fhahf651",P(zf))[0]-D["K ecrou HAHF"][1],pj.px("n960dh",P(zf))[0]-D["K ecrou DH"][1]]
if __name__=="__main__":
    r=least_squares(res,[27.4,2.4,0,-.5]); J=np.linalg.inv(r.jac.T@r.jac); print("K (s, y, z tete arriere, z ecrou avant)",np.round(r.x,2),"sigma",np.round(np.sqrt(np.diag(J)),2),"residus",np.round(res(r.x),1))
    for za in (-.3,-.1,.1,.3):
        f=lambda q:res([q[0],q[1],za,q[2]]); r=least_squares(f,[27.4,2.4,-.5]); print("tete imposee z=%.1f"%za,np.round(r.x,2),"residus",np.round(r.fun,1),"cout %.1f"%r.cost)
