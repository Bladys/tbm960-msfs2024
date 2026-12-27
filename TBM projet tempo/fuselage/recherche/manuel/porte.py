import numpy as np, fitz, warnings
from scipy.optimize import least_squares
warnings.filterwarnings('ignore')
d=fitz.open(r'C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/refs/pim960/pim960.pdf')
# --- fuselage section (rel. spinner axis), cabin
zz=np.array([1.010,1.000,0.957,0.913,0.869,0.825,0.781,0.737,0.693,0.649,0.605,0.561,0.517,0.473,0.429,0.385,0.340,0.0,-0.14,-0.19,-0.35,-0.45,-0.55,-0.60])
hh=np.array([0.0,0.291,0.351,0.415,0.476,0.509,0.541,0.578,0.597,0.605,0.618,0.625,0.640,0.648,0.657,0.661,0.662,0.664,0.650,0.645,0.60,0.54,0.40,0.0])
# half width scale along the arm
ax=np.array([5.0,6.0,6.25,6.5,6.75,7.0,7.25,7.5]); ah=np.array([.666,.666,.665,.655,.640,.627,.603,.580])/.666
Yc=lambda z,X: np.interp(-z,-zz,hh)*np.interp(X,ax,ah)
def proj(p,P):
    S,a,e,r,u0,v0=p[:6]; X,Y,Z=P.T
    x= S*(np.cos(a)*(X-6.0)+np.sin(a)*Y)
    y= S*(-np.sin(a)*np.sin(e)*(X-6.0)+np.cos(a)*np.sin(e)*Y-np.cos(e)*Z)
    return np.c_[u0+x*np.cos(r)-y*np.sin(r), v0+x*np.sin(r)+y*np.cos(r)]
fwd=np.array([(63.55,169.36),(65.4,171.9),(67.12,174.5),(69.18,178.51),(70.86,182.71),(72.21,186.79),(73.34,190.96),(74.53,196.42),(75.36,201.96),(75.92,209.24),(76.13,216.54),(76.13,222.31),(75.81,228.02),(75.4,231.55)])
aft=np.array([(119.1,142.77),(120.41,145.15),(122.27,149.57),(123.66,154.19),(124.77,159.39),(125.54,164.65),(126.13,170.78),(126.39,176.94),(126.28,184.58),(125.86,192.25),(125.51,196.48)])
top=np.array([(66.39+(106.64-66.39)*t,165.77-(165.77-142.09)*t) for t in np.linspace(0.05,.95,7)])
win=None
for g in d[656].get_drawings():
    r=g['rect']
    if abs(r.x0-52.45)<.05 and abs(r.y1-208.9)<.05:
        L=[]
        for it in g['items']:
            if it[0]=='l': L+=[(it[1].x,it[1].y),(it[2].x,it[2].y)]
            elif it[0]=='c': L+=[(q.x,q.y) for q in it[1:]]
        win=np.array(L)[::6]
print('window pts',len(win))
def dist(pts,curve):
    a=curve[:-1]; b=curve[1:]; out=[]
    for p in pts:
        t=np.clip(((p-a)*(b-a)).sum(1)/np.maximum(((b-a)**2).sum(1),1e-12),0,1)
        q=a+(b-a)*t[:,None]; out.append(np.sqrt(((p-q)**2).sum(1)).min())
    return np.array(out)
W,H=1.08,1.19
def geom(p):
    Xf,zt=p[6],p[7]; z=np.linspace(zt,zt-H,80)
    F=np.c_[np.full(80,Xf),Yc(z,Xf),z]; A=np.c_[np.full(80,Xf+W),Yc(z,Xf+W),z]
    x=np.linspace(Xf,Xf+W,20); T=np.c_[x,Yc(np.full(20,zt),x),np.full(20,zt)]
    # window: rounded rect .26x.31 r .06 centre 5.785, z .60
    w,h,r=.13,.155,.06; q=[]
    for cx,cz,a0 in ((w-r,h-r,0),(-w+r,h-r,90),(-w+r,-h+r,180),(w-r,-h+r,270)):
        for t in np.radians(np.linspace(a0,a0+90,8)): q.append((5.785+cx+r*np.cos(t),cz+r*np.sin(t)+.60))
    q=np.array(q+[q[0]]); Wn=np.c_[q[:,0],Yc(q[:,1],q[:,0]),q[:,1]]
    return F,A,T,Wn
def res(p):
    F,A,T,Wn=[proj(p,c) for c in geom(p)]
    return np.r_[dist(fwd,F),dist(aft,A),dist(top,T),dist(win,Wn)]
best=None
lo=[50,np.radians(30),np.radians(15),np.radians(-6),-60,100,5.85,.78]; hi=[90,np.radians(65),np.radians(50),np.radians(6),200,400,6.25,.985]
import itertools
for S0,a0,e0,x0 in itertools.product((62,70,78),(42,48,54),(28,34,40),(6.0,6.1)):
    # place the window centre at once for the start
    p0=np.array([S0,np.radians(a0),np.radians(e0),0.0,0,0,x0,.9])
    q=proj(p0,np.array([[5.785,Yc(.6,5.785),.6]]))[0]; p0[4]=60.5-q[0]; p0[5]=196.9-q[1]
    s=least_squares(res,p0,bounds=(lo,hi),x_scale=[10,.2,.2,.05,10,10,.1,.1])
    if best is None or s.cost<best.cost: best=s; print('cost',s.cost)
p=best.x; R=res(p)
print('S %.2f pt/m  a %.1f  e %.1f  roll %.2f  Xf %.3f  ztop %.3f  zsill %.3f'%(p[0],np.degrees(p[1]),np.degrees(p[2]),np.degrees(p[3]),p[6],p[7],p[7]-H))
n=np.cumsum([len(fwd),len(aft),len(top),len(win)])
for nm,a,b in zip(('fwd','aft','top','win'),np.r_[0,n[:-1]],n): print(nm,'rms pt %.2f max %.2f  (m %.3f)'%(np.sqrt((R[a:b]**2).mean()),R[a:b].max(),np.sqrt((R[a:b]**2).mean())/p[0]))
np.save('porte_p.npy',p)
