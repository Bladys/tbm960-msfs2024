"""second solve of the F-HEGM camera: boot screws + outline of the skin above and below (free: incidence offset of the wing section around the LE, thickness factor)"""
import sys; sys.dont_write_bytecode=True; sys.path.insert(0,'H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/photos_videos/outils')
from hegm import *
SU=np.array([(50,1637.9),(250,1616.),(450,1594.7),(650,1573.8),(3700,1248.2),(4600,1151.8),(5150,1094.1),(5350,1074.5),(5550,1051.9),(5700,1037.)])
SL=np.array([(4500,1976.7),(4750,1950),(5000,1923),(5250,1895.7),(5500,1873.8),(5750,1851)])
YG=np.linspace(2.6,5.98,60); DG=np.r_[np.linspace(.02,.2,10),np.linspace(.24,1.0,24)]
GY,GD=np.meshgrid(YG,DG,indexing='ij'); ZU=z_sur(TS,GD.ravel(),GY.ravel()).reshape(GY.shape); ZL=z_sur(TI,GD.ravel(),GY.ravel()).reshape(GY.shape); LEG=A.LE(YG)[:,None]; OK=GD<=A.c(YG)[:,None]*.98
def outline(x,Z,U,sg):
    q=proj(x,np.c_[(LEG+GD).ravel(),GY.ravel(),Z.ravel()]).reshape(GY.shape+(2,)); r=[]
    for j in range(len(DG)):
        if not OK[:,j].all(): continue
        u,v=q[:,j,0],q[:,j,1]
        if (np.diff(u)>0).all(): r.append(np.interp(U,u,v,left=np.nan,right=np.nan))
    if not r: return np.full(len(U),1e4)
    r=np.array(r); r=np.where(np.isnan(r),1e4 if sg<0 else -1e4,r); return r.min(0) if sg<0 else r.max(0)
def res2(x):
    return np.concatenate([res(x),(outline(x,ZU,SU[:,0],-1)-SU[:,1])/4.,(outline(x,ZL,SL[:,0],1)-SL[:,1])/5.])
def solve2():
    x0=np.load('H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/photos_videos/outils/hegm_cam.npy'); best=None
    for dz in (-.6,-.2,.2,.6,1.0):
        x=x0.copy(); x[2]+=dz; D=4.; x[4]-=dz/D
        q=least_squares(res2,x,x_scale=np.r_[1,1,1,.1,.1,.1,.02,40,40,.02,.01,1,np.full(len(I),.1)],loss='soft_l1',f_scale=2.,max_nfev=200)
        print('start dz %.1f cost %.2f z %.3f A0 %.4f dl %.4f'%(dz,q.cost,q.x[2],q.x[9],q.x[10]))
        if best is None or q.cost<best.cost: best=q
    return best
if __name__=='__main__':
    b=solve2(); x=b.x; np.save('H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/photos_videos/outils/hegm_cam2.npy',x); Xs,Xi=pts(x)
    print('cost %.2f'%b.cost,'cam arm/Y/z',np.round(x[:3],3),'yaw pit rol',np.round(np.degrees(x[3:6]),2),'F %.0f (%.3f)'%(F0*np.exp(x[6]),np.exp(x[6])),'pp',np.round(x[7:9],1),'A0 %.4f dl %.4f'%(x[9],x[10]))
    print('upper res',np.round(proj(x,Xs)-UVS,1).tolist()); print('lower res',np.round(proj(x,Xi)-UVI,1).tolist()); print('lower screws Y',np.round(x[12:],3))
    print('outline up',np.round(outline(x,ZU,SU[:,0],-1)-SU[:,1],1)); print('outline low',np.round(outline(x,ZL,SL[:,0],1)-SL[:,1],1))
    C=np.linalg.pinv(b.jac.T@b.jac); print('sd cam',np.round(np.sqrt(np.diag(C))[:3],3),'deg',np.round(np.degrees(np.sqrt(np.diag(C))[3:6]),2))
    # checks : big round access panel (4.825, 4.640, r .0965) and fence foot (4.66, 3.635)
    t=np.linspace(0,2*np.pi,73); y=4.825+.0965*np.cos(t); a=4.640+.0965*np.sin(t); q=proj(x,np.c_[a,y,z_sur(TI,a-A.LE(y),y)]); print('panel ring: left end',q[q[:,0].argmin()].round(0),'(seen 4205,1924)  crest',q[q[:,1].argmin()].round(0),'(seen ~4829,1863)')
    print('fence foot',proj(x,[[4.66,3.635,float(z_sur(TS,4.66-A.LE(3.635),3.635))]]).round(0),'(seen 765,1562)')
