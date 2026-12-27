import numpy as np
from lm import least_squares
H=np.array([-.430,2.323]); P0=np.array([-.233,1.940]); v0=P0-H
def pin(sw): t=np.radians(np.asarray(sw,float)); c,s=np.cos(t),np.sin(t); return np.stack([H[0]+c*v0[0]+s*v0[1],H[1]-s*v0[0]+c*v0[1]],-1)
def L(sw,E): return np.linalg.norm(pin(sw)-np.asarray(E),axis=-1)
down=-12.1   # leg angle reading when down and locked (video: -11.5/-12.7)
ret=np.array([[22.6,.1],[23.0,12.],[23.4,22.8],[23.8,33.8],[24.2,44.4],[24.6,55.1],[25.0,66.6],[25.3,74.8]]); ext=np.array([[58.8,66.8],[59.2,60.8],[59.4,57.3],[59.8,49.2],[60.0,45.3],[60.4,38.8],[60.6,34.],[61.2,26.4],[61.8,16.9],[62.4,7.7],[63.0,-3.2],[63.25,-7.2],[63.4,-9.4]])
sw=np.linspace(0,125,2501)
def model(t,E,L0,v): 
    l=L(sw,E); i=np.argmin(l); s=sw[:i+1]; l=l[:i+1]; return np.interp(-(L0-v*(t-t.mean())),-l,s)
for nm,d in(('retraction',ret),('extension',ext)):
    t=d[:,0]; s=d[:,1]-down
    for E in((-2.53,2.42),(-2.41,2.43),(-2.65,2.40),(-2.0,2.4),(-3.2,2.4),(-2.53,2.7),(-2.53,2.1),(-1.2,2.9)):
        f=lambda p:(model(t,E,p[0],p[1])-s)/.8
        best=min((least_squares(f,[L(s.mean(),E),v],x_scale=[.05,.05]) for v in((.2,) if nm=='retraction' else (-.12,))),key=lambda q:q.cost); r=f(best.x)*.8
        print(nm,'eye',E,'rms %.2f deg'%np.sqrt(np.mean(r**2)),'speed %.3f D/s'%best.x[1],'resid',r.round(1).tolist())
E=(-2.53,2.42)
for e in(E,(-2.41,2.43),(-2.65,2.40)):
    l=L(sw,e); i=np.argmin(l); print('eye',e,'down L %.3f'%l[0],'min L %.3f at %.0f deg (dead centre)'%(l[i],sw[i]),'L(92)=%.3f L(105)=%.3f L(110)=%.3f'%tuple(L(np.array([92,105,110]),e)),'stroke to 110 = %.3f'%(l[0]-L(110,e)))
