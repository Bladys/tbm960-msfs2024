# C-GOWX p.11 : camera ajustee sur pneu + axe tige + points de la jambe mesures sur la photo Daher b (meme jambe renforcee)
import numpy as np, sys
sys.path.insert(0,'H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/train_jambe/outils')
import camera_gowx as cg, mesure_b as mb
from scipy.optimize import least_squares
np.set_printoptions(suppress=True,precision=2,linewidth=190)
bas=np.array([(711,407),(707,420),(702,435),(700,447),(701,458)],float)       # bord bas du fut, cote exterieur
boss=np.array([829.,341.]); brasC=np.array([(890,352),(960,288),(1030,224),(1100,160)],float)
def ref(fb):
    c=mb.cam(fb); g=lambda uv,x: mb.pt(c,uv,x=x)
    return dict(boss=g((927,310),0.),b1=g((940,238),.85),b2=g((1050,113),.85),hb=g((856.6,384.5),0.)[2],hc=g((856.6,465.5),0.)[2])
def cercle(h,R): 
    t=np.linspace(-np.pi/2,np.pi/2,61); return np.c_[R*np.cos(t),R*np.sin(t),np.full(61,h)]   # demi exterieur
def res(v,r,full=False):
    q,O,f,d=v[:3],v[3:6],v[6]*1000,v[7]
    po=[p for p in cg.silh(q,O,f) if len(p)>3]
    if not po: return np.full(60,99.)
    e=np.min([cg.dist(cg.obs,p) for p in po],axis=0)*cg.w*.6
    l=cg.ligne(q,O,f); dd=l[1]-l[0]; n=np.array([-dd[1],dd[0]])/np.linalg.norm(dd); e2=(cg.tige-l[0])@n*.7
    U=np.array([0,0,d]); pB=cg.pj((r['boss']+U)[None],q,O,f)[0]; e3=(pB-boss)*.5
    L=cg.pj(np.array([r['b1']+U,r['b2']+U]),q,O,f); dd=L[1]-L[0]; n=np.array([-dd[1],dd[0]])/np.linalg.norm(dd); e4=(brasC-L[0])@n*.7
    cb=cg.pj(cercle(r['hb']+d,2.2),q,O,f); e5=cg.dist(bas,cb)*.5
    return np.r_[e,e2,e3,e4,e5]
def solve(fb):
    r=ref(fb); best=None
    for f0 in (.9,1.1,1.4,1.9):
        for k in range(8):
            rng=np.random.default_rng(k); zz=17.7*f0*1000/365; q0=np.array([rng.uniform(-.3,.3),rng.uniform(-.8,.8),rng.uniform(-.1,.1)]); O0=np.array([(355-cg.CX)/f0/1000*zz,(340-cg.CY)/f0/1000*zz,zz])
            try: s=least_squares(res,np.r_[q0,O0,f0,1.2],args=(r,),loss='soft_l1',x_scale=np.r_[.1,.1,.1,2,2,4,.1,.5],max_nfev=300,bounds=([-3,-3,-3,-60,-60,15,.5,-2],[3,3,3,60,60,300,4,6]))
            except Exception as e: continue
            if best is None or s.cost<best.cost: best=s
    return r,best
if __name__=='__main__':
    for fb in (2300,3500,5000,8000):
        r,b=solve(fb); v=b.x; e=res(v,r); B=cg.base(v[:3]); O=v[3:6]
        print('f_b',fb,'cout %.2f'%b.cost,'f_C %.0f'%(v[6]*1000),'delta %.2f'%v[7],'O',O,'pneu rms %.2f'%np.sqrt((e[:25]**2).mean()/.36),'tige',e[25:27]/.7,'boss',e[27:29]/.5,'bras',e[29:33]/.7,'bas',e[33:]/.5,'obliq',round(np.degrees(np.arccos(-B[:,0]@O/np.linalg.norm(O))),1))
        np.save('H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/train_jambe/outils/cam_gowx2_%d.npy'%fb,v)
