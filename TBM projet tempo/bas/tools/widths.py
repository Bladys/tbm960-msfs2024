import sys, os, glob, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from edges import *
TR=sys.argv[1]
def f(s): return glob.glob(TR+'/webfetch-*-'+s+'.jpg')[0]
def circle(g,cx,cy,r0,r1,th,sectors):
    """dark tyre on a brighter background: radial threshold crossing from outside, then least-squares circle"""
    pts=[]
    for a in sectors:
        t=np.radians(a); rr=np.arange(r1,r0,-0.25)
        xs=cx+rr*np.cos(t); ys=cy-rr*np.sin(t)
        x0=np.floor(xs).astype(int); y0=np.floor(ys).astype(int); fx=xs-x0; fy=ys-y0
        v=(g[y0,x0]*(1-fx)*(1-fy)+g[y0,x0+1]*fx*(1-fy)+g[y0+1,x0]*(1-fx)*fy+g[y0+1,x0+1]*fx*fy)
        k=np.gradient(np.convolve(v,np.ones(5)/5,'same')); k[:6]=0; k[-6:]=0
        i=int(np.argmin(k)); pts.append((xs[i],ys[i]))
    p=np.array(pts)
    m=np.ones(len(p),bool)
    for _ in range(8):
        A=np.c_[2*p[m],np.ones(m.sum())]; b=(p[m]**2).sum(1)
        s=np.linalg.lstsq(A,b,rcond=None)[0]; R=np.sqrt(s[2]+s[0]**2+s[1]**2)
        d=np.abs(np.hypot(p[:,0]-s[0],p[:,1]-s[1])-R); m=d<max(1.0,2*np.median(d[m]))
    return s[0],s[1],R,m.sum(),len(p),d[m].mean()
def profile(g,cx,cy,ang,dist,half,n=9,step=0.25):
    """profile perpendicular to the strut axis; ang = axis angle from vertical (lower end toward +x if positive); dist = px above wheel centre along the axis"""
    t=np.radians(ang); ax=np.array([-np.sin(t),-np.cos(t)]); nx=np.array([np.cos(t),-np.sin(t)])
    u=np.arange(-half,half+step,step); acc=0
    for j in np.linspace(-1.5,1.5,n):
        c=np.array([cx,cy])+ax*(dist+j); xs=c[0]+nx[0]*u; ys=c[1]+nx[1]*u
        x0=np.floor(xs).astype(int); y0=np.floor(ys).astype(int); fx=xs-x0; fy=ys-y0
        acc=acc+(g[y0,x0]*(1-fx)*(1-fy)+g[y0,x0+1]*fx*(1-fy)+g[y0+1,x0]*(1-fx)*fy+g[y0+1,x0+1]*fx*fy)
    return u,acc/n
if __name__=='__main__':
    from PIL import Image
    for name in ('63ocux','hyurkj'):
        p=f(name); print(name,p,Image.open(p).size)
