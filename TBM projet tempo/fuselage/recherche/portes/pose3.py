"""Third version: right-handed frame (X aft, R right, Z up), section scaled between crown and belly lines of the official side drawing."""
import numpy as np, json, sys, time
from scipy.optimize import least_squares
sys.path.insert(0,'.')
import pose_portes as pp
j=json.load(open(r"C:\Users\Rays\AppData\Local\Temp\claude\s\422729026642\scratchpad\fuselage\vecteur\sirocco.json",encoding='utf-8'))
A=lambda x:5.900+(np.asarray(x)-1160.6)/59.8
Zf=lambda y:(366.6-np.asarray(y))/59.8
def poly(L):
    p=np.concatenate([np.array(j[a][b]) for a,b in L]); x=A(p[:,0]); z=Zf(p[:,1]); o=np.argsort(x); return x[o],z[o]
bx,bz=poly([('12',19),('20',20),('20',32),('20',0)]); 
cx,cz=poly([('12',11),('12',10)]); m=np.array(j['12'][16]); mx,mz=A(m[:,0]),Zf(m[:,1]); o=np.argsort(mx); cx=np.r_[cx,mx[o]]; cz=np.r_[cz,mz[o]]
ZS,HW,XA,FA=pp.ZS/1.62,pp.HW,pp.XA,pp.FA
def Ysec(X,Z,k=1.):
    b=np.interp(X,bx,bz); c=np.interp(X,cx,cz); t=(Z-b)/(c-b); return float(np.interp(t,ZS,HW)*np.interp(X,XA,FA))*k
if __name__=='__main__':
    for x in (3.85,4.44,4.64,5.0,5.9,6.44,6.986): print('arm %.2f crown %.3f belly %.3f'%(x,np.interp(x,cx,cz),np.interp(x,bx,bz)),'half width at -0.197/-0.355/-0.513/-0.75/-1.0/-1.266:',[round(Ysec(x,z),3) for z in (-.197,-.355,-.513,-.75,-1.0,-1.266)])
