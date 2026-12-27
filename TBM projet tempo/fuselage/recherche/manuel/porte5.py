import numpy as np
from scipy.optimize import least_squares
src=open('porte.py').read(); a=src.index('# --- fuselage section'); b=src.index('win=None'); exec(src[a:b])
src3=open('porte3.py').read(); a=src3.index('win=np.array'); b=src3.index('def fit('); exec(src3[a:b])
# perspective version: k = 1/D
def P3(p,P):
    S,a,e,r,u0,v0,k=p[:7]; X,Y,Z=(P-np.array([6.5,.55,.3])).T
    x=np.cos(a)*X+np.sin(a)*Y; y=-np.sin(a)*np.sin(e)*X+np.cos(a)*np.sin(e)*Y-np.cos(e)*Z
    w=-np.sin(a)*np.cos(e)*X+np.cos(a)*np.cos(e)*Y+np.sin(e)*Z   # towards the viewer
    f=S/(1-k*w); x,y=x*f,y*f
    return np.c_[u0+x*np.cos(r)-y*np.sin(r), v0+x*np.sin(r)+y*np.cos(r)]
sill=np.array([(78.6,244.8)])
def model(p,free=False): 
    Xf,zt=p[7],p[8]; W,H=1.08,1.19
    return [P3(p,g) for g in geom(Xf,zt,W,H)]
def R_(p,persp):
    q=p.copy()
    if not persp: q[6]=0
    c=model(q); s=P3(q,np.array([[q[7]+.07,Yc(q[8]-1.19,q[7]),q[8]-1.19]]))
    return np.r_[dist(fwd,c[0]),dist(aft[:8],c[1]),dist(top,c[2]),dist(win,c[3]),2*(sill-s).ravel()]
out={}
for persp in (False,True):
    best=None
    for S0,a0,e0 in ((69,48,33),(66,52,30),(72,44,36)):
        p0=np.array([S0,np.radians(a0),np.radians(e0),0.0,97,200,0.02 if persp else 0.0,6.055,.90])
        s=least_squares(R_,p0,args=(persp,),bounds=([50,.5,.25,-.12,40,150,-.001,5.9,.8],[95,1.15,.85,.12,160,260,.25,6.2,.985]),x_scale=[10,.2,.2,.05,10,10,.05,.1,.1],max_nfev=300)
        if best is None or s.cost<best.cost: best=s
    p=best.x; out[persp]=p; R=R_(p,persp)
    print('persp' if persp else 'ortho','S %.2f a %.1f e %.1f roll %.2f 1/D %.4f Xf %.3f zt %.3f zs %.3f'%(p[0],*np.degrees(p[1:4]),p[6],p[7],p[8],p[8]-1.19),
      'rms fwd %.2f aft %.2f top %.2f win %.2f sill %s'%tuple([np.sqrt((R[i:j]**2).mean()) for i,j in ((0,14),(14,22),(22,29),(29,35))]+[(R[35:]/2).round(2)]))
np.save('p_ortho.npy',out[False]); np.save('p_persp.npy',out[True])
