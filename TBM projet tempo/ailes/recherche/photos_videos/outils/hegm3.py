"""third solve: adds a free incidence offset tau (deg, nose up +, about the LE) and thickness factor k of the outer wing section ; F kept near the EXIF focal length"""
import sys; sys.dont_write_bytecode=True; sys.path.insert(0,'H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/photos_videos/outils')
import hegm as G, hegm2 as G2
from hegm import *
TS0,TI0=TS.copy(),TI.copy(); DJ=AR[None,:]; ZC=(TS0+TI0)/2
def regle(tau,k):
    G.TS[:]=ZC+k*(TS0-ZC)-np.radians(tau)*DJ; G.TI[:]=ZC+k*(TI0-ZC)-np.radians(tau)*DJ
def surfaces(tau,k): 
    regle(tau,k); return z_sur(G.TS,G2.GD.ravel(),G2.GY.ravel()).reshape(G2.GY.shape),z_sur(G.TI,G2.GD.ravel(),G2.GY.ravel()).reshape(G2.GY.shape)
SF=float(sys.argv[1]) if len(sys.argv)>1 and __name__=='__main__' else .01
def res3(x):
    y=x[:-2]; ZU,ZL=surfaces(x[-2],x[-1]); r=G.res(y); return np.concatenate([r,[y[6]/SF,x[-2]/1.5,(x[-1]-1)/.04],(G2.outline(y,ZU,G2.SU[:,0],-1)-G2.SU[:,1])/4.,(G2.outline(y,ZL,G2.SL[:,0],1)-G2.SL[:,1])/5.])
if __name__=='__main__':
    x0=np.load('H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/photos_videos/outils/hegm_cam2.npy'); best=None
    for df,t in ((0,0),(-.1,1),(-.1,-1)):
        x=np.r_[x0,t,1.]; x[6]+=df; q=least_squares(res3,x,x_scale=np.r_[1,1,1,.1,.1,.1,.02,40,40,.02,.01,1,np.full(len(I),.1),1,.05],loss='soft_l1',f_scale=2.,max_nfev=200); print('start',df,t,'cost %.2f F %.3f tau %.2f k %.3f'%(q.cost,np.exp(q.x[6]),*q.x[-2:]))
        if best is None or q.cost<best.cost: best=q
    X=best.x; x=X[:-2]; ZU,ZL=surfaces(*X[-2:]); np.save('H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/photos_videos/outils/hegm_cam3.npy',X); Xs,Xi=pts(x)
    print('cost %.2f'%best.cost,'cam arm/Y/z',np.round(x[:3],3),'yaw pit rol',np.round(np.degrees(x[3:6]),2),'F %.0f (%.3f)'%(F0*np.exp(x[6]),np.exp(x[6])),'pp',np.round(x[7:9],1),'A0 %.4f dl %.4f  tau %.2f k %.3f'%(x[9],x[10],*X[-2:]))
    print('upper res',np.round(proj(x,Xs)-UVS,1).tolist()); print('lower res',np.round(proj(x,Xi)-UVI,1).tolist()); print('lower screws Y',np.round(x[12:],3))
    print('outline up',np.round(G2.outline(x,ZU,G2.SU[:,0],-1)-G2.SU[:,1],1)); print('outline low',np.round(G2.outline(x,ZL,G2.SL[:,0],1)-G2.SL[:,1],1))
    C=np.linalg.pinv(best.jac.T@best.jac); s=np.sqrt(np.diag(C)); print('sd cam',np.round(s[:3],3),'deg',np.round(np.degrees(s[3:6]),2),'tau',round(s[-2],2),'k',round(s[-1],3))
    t=np.linspace(0,2*np.pi,73); y=4.825+.0965*np.cos(t); a=4.640+.0965*np.sin(t); q=proj(x,np.c_[a,y,z_sur(G.TI,a-A.LE(y),y)]); print('panel ring: left end',q[q[:,0].argmin()].round(0),'(seen 4205,1924)  crest',q[q[:,1].argmin()].round(0),'(seen ~4829,1863)')
    print('fence foot',proj(x,[[4.66,3.635,float(z_sur(G.TS,4.66-A.LE(3.635),3.635))]]).round(0),'(seen 765,1562)')
