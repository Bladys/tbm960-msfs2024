"""sensitivity of the fence, plate and radar pod sizes to the unknown incidence tau of the section : camera solved again for each fixed tau"""
import sys; sys.dont_write_bytecode=True; sys.path.insert(0,'H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/photos_videos/outils')
import hegm as G, hegm2 as G2, hegm3 as G3, hegm4 as G4, hegm5 as G5
from hegm import *
E=np.array([[764.2,1554.0],[784.6,1511.8],[820.4,1460.3],[871.2,1412.6],[930.4,1376.9],[999.9,1359.5],[1100.1,1359.5],[1300.1,1369.5],[1500.1,1389.5],[1700.1,1418.5],[1800.3,1434.5]])
def haut(y,uv,Y0):
    c,d=ray(y,uv); o=[]
    for q in d:
        t=(Y0-c[1])/q[1]; p=c+t*q; o.append((p[0],p[2]-float(z_sur(G.TS,p[0]-A.LE(Y0),Y0))))
    return np.array(o)
X0=np.load('H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/photos_videos/outils/hegm_cam5.npy')
for tau in (-1.2,0.,1.,2.):
    x=X0.copy(); x[-8]=tau; q=least_squares(lambda v:np.r_[G5.res5(v),(v[-8]-tau)/.01],x,x_scale=np.r_[1,1,1,.1,.1,.1,.02,40,40,.02,.01,1,np.full(len(I),.1),1,.05,.1,.05,.1,.01,.05,.05],loss='soft_l1',f_scale=2.,max_nfev=300); y,tk,r=G4.split(q.x); G3.regle(*tk)
    print('tau %.1f cost %.2f z %.3f pit %.2f k %.3f A0 %.4f dl %.4f F %.3f | radome ring arm %.3f z %.3f R %.4f roll %.1f pitch %.1f'%(tau,q.cost,y[2],np.degrees(y[4]),tk[1],y[9],y[10],np.exp(y[6]),r[0],r[2],r[3],*np.degrees(r[4:]))); print('   fence foot line px',np.round(G5.pied(y)-G5.BU[:,1],1))
    h=haut(y,E,3.635); print('   fence arm',np.round(h[:,0],3).tolist()); print('   h mm    ',np.round(1000*h[:,1],1).tolist())
    for Y0 in (5.01,5.03): h=haut(y,np.array([[5583,1049],[5594,1009],[5650,1019],[5705,1033]]),Y0); print('   plate at Y %.2f : arm'%Y0,np.round(h[:,0],3).tolist(),'mm above skin',np.round(1000*h[:,1],1).tolist())
    zle=float(np.interp(0,AR,(G.TS[20]+G.TI[20])/2)) if False else y[2]*0+4.52*np.tan(np.radians(6.5)); print('   ring centre z minus quarter-chord line z at 4.52: %.3f'%(r[2]-zle))
