import sys; sys.path.insert(0,"H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/cotes")
import g06cam as G
from g06cam import *
# bouts de winglet : envergure officielle ; hauteur du sommet au-dessus du quart de corde a 6.08 m : 0.526 m (photo de face)
BT=[((5.549,1),(1213.8,324.3)),((5.790,1),(1218.6,340.8)),((5.790,-1),(355.4,668.0))]
def res2(x,tout=False):
    r=res(x,tout)
    if tout: return r
    cam=x[:9]; v=x[9:12]; e=[]
    for (a,sg),uv in BT:
        z=v[0]+6.0805*np.tan(np.radians(6.5))+(v[1] if sg<0 else v[2])+.526-(.016 if a>5.7 else 0); q=proj(cam,[[a,sg*6.405,z]])[0]; e+=list((q-uv)/1.5)
    return np.r_[r,e]
if __name__=='__main__':
    x0=np.load(G.__file__.replace('g06cam.py','g06_cam.npy'))
    q=least_squares(res2,x0,x_scale=np.maximum(np.abs(x0),.05),loss='soft_l1',f_scale=2.,max_nfev=800); x=q.x; np.save(G.__file__.replace('g06cam.py','g06_cam2.npy'),x)
    v=x[9:9+3+2*len(MOB)]; print('cout',q.cost,'f',np.exp(x[6]),'z0 %.3f fleches %.3f %.3f'%tuple(v[:3]))
    for i,n in enumerate(MOB):
        a,bb=v[3+2*i:5+2*i]; y=np.array([c for k,(m,_,*c) in COR.items() if m==n]).mean(0); f=[(a+bb*t-A.LE(t))/A.c(t) for t in y]; print('%-5s %.4f %+.4f fractions %s'%(n,a,bb,np.round(f,3)))
    e=res(x,True); print({k:(round(float(e[k].mean()),2),round(float(e[k].std()),2)) for k in e})
    X=x[9+3+2*len(MOB):].reshape(-1,3); print('fus px :',np.round(proj(x[:9],X)-U,1).tolist()); print('dep mm',np.round(1000*(X-P)).astype(int).tolist())
    for (a,sg),uv in BT:
        z=v[0]+6.0805*np.tan(np.radians(6.5))+(v[1] if sg<0 else v[2])+.526-(.016 if a>5.7 else 0); print('bout',a,sg,np.round(proj(x[:9],[[a,sg*6.405,z]])[0]-uv,1))
