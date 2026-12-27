# pose du rail interne officiel dans la section d aile (NACA 430xx, modele de l agent des cotes, lecture seule) : inconnues inclinaison, echelle, bras de C, hauteur de C
import sys, warnings, io, contextlib; warnings.filterwarnings("ignore"); sys.path.insert(0,'volets_doc'); sys.path.insert(0,"H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/cotes")
import numpy as np
from scipy.optimize import least_squares
import aile_off as A
with contextlib.redirect_stdout(io.StringIO()):
    from ell import G, pts
    from rectif import plan
# contour fin du nez : groupe qui passe pres de (221.8,-12.9) u et (94.5,-61.4) u
best=[]
for k,g in enumerate(G):
    P=[plan(pts(it,12)) for it in g['items'] if pts(it) is not None]
    if not P: continue
    P=np.vstack(P); d=[np.hypot(*(P-np.array(q)).T).min() for q in ((221.8,-12.9),(94.5,-61.4),(157,-24))]
    if max(d)<2.5: best.append((k,[round(float(x),2) for x in d],len(P)))
print('groupes du contour de nez :',best)
k=best[0][0] if best else None
nez=np.vstack([plan(pts(it,12)) for it in G[k]['items'] if pts(it) is not None]) if k is not None else None
if nez is not None: print('contour',np.round(nez[::max(1,len(nez)//16)],1).tolist())
np.save('volets_doc/nez.npy',nez)
y=.835; (au,zu),(al,zl)=A.section(y); o=np.argsort(au); fu=lambda a:np.interp(a,au[o],zu[o]); o2=np.argsort(al); fl=lambda a:np.interp(a,al[o2],zl[o2])
print('section y %.3f : BA %.3f BF %.3f ; intrados a 5.56 %.3f, 5.71 %.3f ; extrados 5.40 %.3f 5.80 %.3f 5.90 %.3f'%(y,A.LE(y),A.TE(y),fl(5.56),fl(5.71),fu(5.40),fu(5.80),fu(5.90)))
Cu=np.array([189.8,-256.2])
def pose(P,phi,u,ac,zc):
    t=np.radians(phi); q=(np.atleast_2d(P)-Cu)*u/1000; return np.c_[ac+q[:,0]*np.cos(t)+q[:,1]*np.sin(t), zc-q[:,0]*np.sin(t)+q[:,1]*np.cos(t)]
pied=np.array([99.0,-73.3]); lug=np.array([0,0.]); lug2=np.array([17.1,-77.8]); haut=np.array([[-8,9.7],[60,0.2],[209,-20.7]])
nz=nez[nez[:,0]>200] if nez is not None else np.array([[221.8,-12.9],[260.9,-16.8]])
def res(v,det=False,lib=0):
    phi,u,ac,zc=v; f=pose(pied,phi,u,ac,zc)[0]; n=pose(nz,phi,u,ac,zc); l=pose(lug,phi,u,ac,zc)[0]
    r=dict(pied=(f[1]-fl(f[0]))/.006, echelle=(u-1.99)/.05, bras=(ac-5.718)/.015, oreille=(l[0]-5.403)/.02)
    s=(np.polyfit(n[:,0],n[:,1],1)[0]-np.polyfit(n[:,0],fu(n[:,0]),1)[0])/.04
    lev=5.80; e=n[:,1]-fu(n[:,0]); m=n[:,0]>lev; r['nez_haut']=(e.mean()+.004)/.008; r['nez_pente']=s
    if lib: r.pop('oreille'); r.pop('bras')
    return r if det else np.array(list(r.values()))
for lib in (0,1):
    for x0 in ([8.5,2.0,5.71,.6],[0,2.0,5.75,.6]):
        s=least_squares(res,x0,kwargs=dict(lib=lib)); phi,u_,ac,zc=s.x; 
        try: sd=np.sqrt(np.diag(np.linalg.inv(s.jac.T@s.jac)))
        except Exception: sd=np.zeros(4)
        f=pose(pied,*s.x)[0]; l=pose(np.array([lug,lug2]),*s.x)
        print('libre' if lib else 'cale','phi %.1f+-%.1f  u %.3f+-%.3f  bras C %.3f+-%.3f  z C %.3f+-%.3f'%tuple(np.c_[s.x,sd].ravel()),'cout %.2f'%s.cost,'| C sous intrados au droit de C %.3f'%(fl(ac)-zc),' R %.0f mm'%(219*u_),' oreilles bras %.3f %.3f'%(l[0,0],l[1,0]),'z',np.round(l[:,1],3),'extrados la %.3f'%fu(l[0,0]),' pied %.3f'%f[0],{k:round(float(q),2) for k,q in res(s.x,True,lib).items()})
