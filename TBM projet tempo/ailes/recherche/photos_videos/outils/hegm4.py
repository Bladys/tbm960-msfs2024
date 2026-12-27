"""joint solve: boot screws + outline + ring of 8 radome screws (45 deg pitch, plane normal to the aircraft axis) ; free: tau, k, ring (arm, Y, z, R, phase, pitch angle of the pod axis)"""
import sys; sys.dont_write_bytecode=True; sys.path.insert(0,'H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/photos_videos/outils')
import hegm as G, hegm2 as G2, hegm3 as G3
from hegm import *
RO=np.array([(2674,1291),(3073,1424),(3290,1876),(3184,2377),(2830,2608)],float); PH=np.radians([0,45,90,135,180])
def ring(r,ph):  # r = arm,Y,z,R,phase,pitch(nose down +)
    a=ph+r[4]; y=r[3]*np.sin(a); z=r[3]*np.cos(a); return np.c_[r[0]-z*np.tan(r[5]),r[1]+y,r[2]+z]
WR=float(sys.argv[1]) if len(sys.argv)>1 and __name__=='__main__' else 3.
def split(x): return x[:-8],x[-8:-6],x[-6:]
def res4(x):
    y,tk,r=split(x); ZU,ZL=G3.surfaces(*tk)
    return np.concatenate([G.res(y),[y[6]/.01,tk[0]/1.5,(tk[1]-1)/.04],(G2.outline(y,ZU,G2.SU[:,0],-1)-G2.SU[:,1])/4.,(G2.outline(y,ZL,G2.SL[:,0],1)-G2.SL[:,1])/5.,((proj(y,ring(r,PH))-RO)/WR).ravel(),[(r[1]-4.52)/.015,(r[3]-.149)/.004,r[4]/np.radians(2),r[5]/np.radians(1.5)]])
if __name__=='__main__':
    X0=np.load('H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/photos_videos/outils/hegm_cam3.npy'); best=None
    for a in (4.2,4.3):
        for dp in (-.05,.05):
            x=np.r_[X0,a,4.52,.42,.149,0,0]; x[4]+=dp; x[2]-=4*dp; q=least_squares(res4,x,x_scale=np.r_[1,1,1,.1,.1,.1,.02,40,40,.02,.01,1,np.full(len(I),.1),1,.05,.1,.05,.1,.01,.05,.05],loss='soft_l1',f_scale=2.,max_nfev=300); print('start',a,dp,'cost %.2f'%q.cost)
            if best is None or q.cost<best.cost: best=q
    X=best.x; y,tk,r=split(X); ZU,ZL=G3.surfaces(*tk); np.save('H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/photos_videos/outils/hegm_cam4.npy',X); Xs,Xi=pts(y)
    print('cost %.2f'%best.cost,'cam arm/Y/z',np.round(y[:3],3),'yaw pit rol',np.round(np.degrees(y[3:6]),2),'F %.0f (%.3f)'%(F0*np.exp(y[6]),np.exp(y[6])),'pp',np.round(y[7:9],1),'A0 %.4f dl %.4f  tau %.2f k %.3f'%(y[9],y[10],*tk))
    print('ring arm %.3f Y %.3f z %.3f R %.4f phase %.2f pitch %.2f'%(*r[:4],*np.degrees(r[4:])),' LE there arm %.3f'%A.LE(4.52)); print('ring res',np.round(proj(y,ring(r,PH))-RO,1).tolist())
    print('upper res',np.round(proj(y,Xs)-UVS,1).tolist()); print('lower res',np.round(proj(y,Xi)-UVI,1).tolist()); print('lower screws Y',np.round(y[12:],3))
    print('outline up',np.round(G2.outline(y,ZU,G2.SU[:,0],-1)-G2.SU[:,1],1)); print('outline low',np.round(G2.outline(y,ZL,G2.SL[:,0],1)-G2.SL[:,1],1))
    C=np.linalg.pinv(best.jac.T@best.jac); s=np.sqrt(np.abs(np.diag(C))); print('sd cam',np.round(s[:3],3),'deg',np.round(np.degrees(s[3:6]),2),'tau',round(s[-8],2),'k',round(s[-7],3),'ring',np.round(s[-6:],4))
    t=np.linspace(0,2*np.pi,73); yy=4.825+.0965*np.cos(t); a=4.640+.0965*np.sin(t); q=proj(y,np.c_[a,yy,z_sur(G.TI,a-A.LE(yy),yy)]); print('panel ring: left end',q[q[:,0].argmin()].round(0),'(seen 4205,1924)  crest',q[q[:,1].argmin()].round(0),'(seen ~4829,1863)')
    print('fence foot',proj(y,[[4.66,3.635,float(z_sur(G.TS,4.66-A.LE(3.635),3.635))]]).round(0),'(seen 765,1562)')
    zp=float(z_sur(G.TS,4.845-A.LE(5.04),5.04)); print('small plate front foot/top',proj(y,[[4.845,5.04,zp],[4.86,5.04,zp+.037],[4.95,5.04,zp+.03]]).round(0).tolist(),'(seen ~5585,1050 / 5590,1010 / 5710,1030)')
