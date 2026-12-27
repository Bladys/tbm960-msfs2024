"""last solve: + visible foot line of the fence (plane Y=3.635) as a constraint on the incidence of the section ; then outline of the fence and checks"""
import sys; sys.dont_write_bytecode=True; sys.path.insert(0,'H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/photos_videos/outils')
import hegm as G, hegm2 as G2, hegm3 as G3, hegm4 as G4
from hegm import *
YF=3.635; BU=np.array([(900,1547.5),(1000,1537.5),(1250,1521.5),(1400,1504.5),(1500,1494.5),(1600,1483.5),(1750,1465.5)])
ag=np.linspace(4.50,5.12,63); yg=np.linspace(YF,4.7,45); AA,YY=np.meshgrid(ag,yg,indexing='ij')
def pied(y):
    q=proj(y,np.c_[AA.ravel(),YY.ravel(),z_sur(G.TS,(AA-A.LE(YY)).ravel(),YY.ravel())]).reshape(AA.shape+(2,)); r=np.full((len(ag),len(BU)),1e4)
    for i in range(len(ag)):
        u,v=q[i,:,0],q[i,:,1]
        if (np.diff(u)>0).all(): r[i]=np.interp(BU[:,0],u,v,left=1e4,right=1e4)
    return r.min(0)
def res5(x):
    r=G4.res4(x); return np.concatenate([r,(pied(x[:-8])-BU[:,1])/4.])
def rapport(X):
    y,tk,r=G4.split(X); ZU,ZL=G3.surfaces(*tk); Xs,Xi=pts(y)
    print('cam arm/Y/z',np.round(y[:3],3),'yaw pit rol',np.round(np.degrees(y[3:6]),2),'F %.0f (%.3f)'%(F0*np.exp(y[6]),np.exp(y[6])),'pp',np.round(y[7:9],1),'A0 %.4f dl %.4f  tau %.2f k %.3f'%(y[9],y[10],*tk))
    print('ring arm %.3f Y %.3f z %.3f R %.4f phase %.2f pitch %.2f'%(*r[:4],*np.degrees(r[4:])),' LE there arm %.3f z_LE %.3f'%(A.LE(4.52),float(z_sur(G.TS,0.,4.52)))); print('ring res',np.round(proj(y,G4.ring(r,G4.PH))-G4.RO,1).tolist())
    print('upper res',np.round(proj(y,Xs)-UVS,1).tolist()); print('lower res',np.round(proj(y,Xi)-UVI,1).tolist()); print('lower screws Y',np.round(y[12:],3)); print('fence foot line',np.round(pied(y)-BU[:,1],1))
    print('outline up',np.round(G2.outline(y,ZU,G2.SU[:,0],-1)-G2.SU[:,1],1)); print('outline low',np.round(G2.outline(y,ZL,G2.SL[:,0],1)-G2.SL[:,1],1))
if __name__=='__main__':
    X0=np.load('H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/photos_videos/outils/hegm_cam4.npy'); best=None
    for t,dz in ((-1.4,0),(0,.05),(1,.15)):
        x=X0.copy(); x[-8]=t; x[2]+=dz; x[4]-=dz/4; q=least_squares(res5,x,x_scale=np.r_[1,1,1,.1,.1,.1,.02,40,40,.02,.01,1,np.full(len(I),.1),1,.05,.1,.05,.1,.01,.05,.05],loss='soft_l1',f_scale=2.,max_nfev=300); print('start tau',t,'cost %.2f tau %.2f'%(q.cost,q.x[-8]))
        if best is None or q.cost<best.cost: best=q
    X=best.x; np.save('H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/photos_videos/outils/hegm_cam5.npy',X); rapport(X)
    C=np.linalg.pinv(best.jac.T@best.jac); s=np.sqrt(np.abs(np.diag(C))); print('sd cam',np.round(s[:3],3),'deg',np.round(np.degrees(s[3:6]),2),'tau',round(s[-8],2),'k',round(s[-7],3),'ring',np.round(s[-6:],4))
