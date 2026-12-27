from ang import *
from scipy.optimize import least_squares
f874=zz(230,0,9.5); f906=zz(340,0,1900/180); f934=zz(120,40,7.6)
Lm=float(PC.abscisse(33.0,y=PC.yd(33.0)+PC.JEU)); C=np.array([PC.pt(float(PC.sl(Lm,1))+PC.JEU,Lm,1,0.0)])
obs={'874':f874((80,950))[0],'906':f906((70,990))[0],'934':f934((80,1330))[0]}
kin={'906':20/90,'874':1,'876':1,'873':1,'854':1}
def tir(P,p):
    """p = (dx, dy, deg) : l'axe est deplace de (dx, dy) par rapport a (3.365 ; .06), la porte fermee reste en place"""
    x0,dy,deg=p; a=np.array([x0,15.163+dy-.0767*17.4,A_S-32.6]); b=np.array([x0,15.163+dy+.0767*19.0,A_S-69.0]); u=(b-a)/np.linalg.norm(b-a); t=math.radians(-deg); Q=np.atleast_2d(P)-a
    return Q*math.cos(t)+np.cross(u,Q)*math.sin(t)+np.outer(Q@u,u)*(1-math.cos(t))+a
def mes2(im,p,E,port=36):
    q=proj(im,tir(E,p))[:,:2]; T=np.gradient(q,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]; N=np.stack([-T[:,1],T[:,0]],1); r=np.arange(-port,port+.5,.5); H,Wd=G[im].shape; out=np.full(len(q),np.nan)
    for i in range(len(q)):
        P=q[i]+N[i]*r[:,None]; ok=(P[:,0]>3)&(P[:,0]<min(Wd,1140)-3)&(P[:,1]>3)&(P[:,1]<H-3)
        if ok.sum()<len(r)*.95: continue
        v=map_coordinates(G[im],[P[:,1],P[:,0]],order=1); g=np.gradient(v,.5); j=int(np.argmax(np.abs(g))); out[i]=r[j] if abs(g[j])>9 else np.nan
    return out
# points mesures une fois pour toutes, au voisinage de 86-87.5 : position absolue du bord de la photo
OBS={}
for im in ims:
    p0=(3.365,0.0,86.5); q=proj(im,tir(E0,p0))[:,:2]; T=np.gradient(q,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]; N=np.stack([-T[:,1],T[:,0]],1); e=mes2(im,p0,E0); OBS[im]=(q+N*np.nan_to_num(e)[:,None],np.isfinite(e))
def res(p,detail=False):
    R=[]; D={}
    for im in ims:
        A=proj(im,tir(E0,p))[:,:2]; B=proj(im,tir(E1,p))[:,:2]; P,ok=OBS[im]; r=[]
        for i in np.where(ok)[0]:
            if im=='876' and Lb[i]<7.5: continue
            ds=[]
            for Q in (A,B):
                j=np.clip(np.arange(i-6,i+7),0,len(Q)-2); a=Q[j]; d=Q[j+1]-a; t=np.clip(((P[i]-a)*d).sum(1)/np.maximum((d*d).sum(1),1e-9),0,1); v=P[i]-(a+t[:,None]*d); k=int(np.argmin((v*v).sum(1))); s=np.sign(d[k,0]*v[k,1]-d[k,1]*v[k,0]); ds.append(s*np.linalg.norm(v[k]))
            r.append(min(ds,key=abs) if ds[0]*ds[1]>0 else 0.0)
        D[im]=np.round(r[::4],1).tolist(); R+=[x/ math.sqrt(len(r))*3 for x in r]
    for im,o in obs.items():
        e=(proj(im,tir(C,p))[0,:2]-np.array(o)); D['coin '+im]=np.round(e,1).tolist(); R+=list(e*1.0)
    return D if detail else np.array(R)
for lib in (False,True):
    f=(lambda v: res((v[0],v[1],v[2]*10))) if lib else (lambda v: res((3.365,0.0,v[0]*10)))
    s=least_squares(f,[3.365,0.0,8.6] if lib else [8.6],loss='soft_l1',f_scale=4,diff_step=1e-3); p=(s.x[0],s.x[1],s.x[2]*10) if lib else (3.365,0.0,s.x[0]*10); print('libre' if lib else 'angle seul',np.round(p,3),'cout',round(s.cost,1))
    for k,v in res(p,True).items(): print('   ',k,v)
