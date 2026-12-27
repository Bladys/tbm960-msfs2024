# C-GOWX p.11, camera ajustee sur le pneu et sur la geometrie de jambe mesuree sur D-FBNV (TBM 940) et photo Daher b
# repere fut : hb = hauteur au dessus du bas du fut ; h = hb + H0 ; H0 inconnu (enfoncement)
import numpy as np, sys
sys.path.insert(0,'H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/train_jambe/outils')
import camera_gowx as cg
from scipy.optimize import least_squares
np.set_printoptions(suppress=True,precision=2,linewidth=190)
bas=np.array([(711,407),(707,420),(702,435),(700,447),(701,458)],float)
boss=np.array([829.,341.]); brasC=np.array([(890,352),(960,288),(1030,224),(1100,160)],float)
tige=np.array([(620,409.5),(650,417.5),(690,428)],float)
def cercle(h,R): 
    t=np.linspace(-np.pi/2,np.pi/2,61); return np.c_[R*np.cos(t),R*np.sin(t),np.full(61,h)]
def pj(P,v): return cg.pj(np.atleast_2d(np.array(P,float)),v[:3],v[3:6],v[6]*1000)
def res(v,W=(1,1,1,1,1,1)):
    q,O,f,H0=v[:3],v[3:6],v[6]*1000,v[7]; xb,db=v[8],v[9]   # xb : x lateral du bossage avant ; db : correction a du bras
    po=[p for p in cg.silh(q,O,f) if len(p)>3]
    if not po: return np.full(60,99.)
    e=np.min([cg.dist(cg.obs,p) for p in po],axis=0)*cg.w*.6
    l=pj([[0,0,8.],[0,0,40.]],v); dd=l[1]-l[0]; n=np.array([-dd[1],dd[0]])/np.linalg.norm(dd); e2=(tige-l[0])@n*.4
    e3=(pj([xb,6.2-2*xb,H0+3.7],v)[0]-boss)*.35
    L=pj([[.85,2.85+db,H0+4.34],[.85,13.07+db,H0+10.5]],v); dd=L[1]-L[0]; n=np.array([-dd[1],dd[0]])/np.linalg.norm(dd); e4=(brasC-L[0])@n*.6
    e5=cg.dist(bas,pj(cercle(H0,2.2),v))*.5
    e6=(pj([1.9,-3.5,H0+8.55],v)[0]-np.array([878,582]))*.2
    return np.r_[e,e2,e3,e4,e5,e6,xb/.5,db/.3,(pj([5.,0,0],v)[0]-np.array([286,315]))*.15]
if __name__=='__main__':
    sols=[]
    for f0 in (.85,1.0,1.2,1.5,2.0):
        for k in range(8):
            rng=np.random.default_rng(k); zz=17.7*f0*1000/365; q0=np.array([rng.uniform(-.3,.3),rng.uniform(-.8,.8),rng.uniform(-.1,.1)]); O0=np.array([(355-cg.CX)/f0/1000*zz,(340-cg.CY)/f0/1000*zz,zz])
            try: s=least_squares(res,np.r_[q0,O0,f0,17.5,0,0],loss='soft_l1',x_scale=np.r_[.1,.1,.1,2,2,4,.1,.5,.3,.3],max_nfev=400,bounds=([-3,-3,-3,-60,-60,15,.5,14,-2,-2],[3,3,3,60,60,300,4,21.5,2,2]))
            except Exception as e: continue
            sols.append((s.cost,tuple(np.round(s.x,4))))
    sols=sorted(set(sols))[:6]
    for c,x in sols:
        v=np.array(x); r=res(v); print('cout %.2f f %.0f H0 %.2f xb %.2f db %.2f'%(c,v[6]*1000,v[7],v[8],v[9]),'pneu',np.round(np.sqrt((r[:25]**2).mean()/.36),2),'tige',r[25:28]/.4,'boss',r[28:30]/.35,'bras',r[30:34]/.6,'bas',r[34:39]/.5,'bossage verin',r[39:41]/.2,'axe',r[-2:]/.15)
    v=np.array(sols[0][1]); np.save('H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/train_jambe/outils/cam_gowx3.npy',v)
    def pt(uv,x):
        q,O,f=v[:3],v[3:6],v[6]*1000; B=cg.base(q); r=np.array([(uv[0]-cg.CX)/f,(uv[1]-cg.CY)/f,1.]); t,a,h=np.linalg.solve(np.c_[r,-B[:,1],-B[:,2]],O+x*B[:,0]); return a,h-v[7]
    P=[('pivot avant (bout de broche)',(1210,108),(0,1,2,3)),('pivot avant (tete, milieu)',(1212,148),(0,1,2,3)),('pivot arriere (bout)',(1042,608),(-1,0,1)),('pivot arriere (racine)',(1050,575),(-1,0,1)),('bossage verin bout',(878,582),(1,2,3)),
       ('sommet fut (face haute, avant)',(1183,468),(0,1,2)),('sommet fut (face haute, arriere)',(1190,522),(0,1,2)),('fenetre coin bas',(921,410),(.66,)),('fenetre coin haut',(1078,253),(.66,)),('fenetre coin arriere',(1010,456),(.66,)),('valve haute',(1160,462),(.5,)),('plaque id centre',(1108,212),(.7,)),('ligne de marche du fut',(812,455),(2.,)),('encoche 2e bras/fut, fond',(1125,484),(.7,)),('2e bras bord av bas',(1080,430),(.7,)),('2e bras bord arr',(1118,360),(.7,)),('compas sommet ext',(692,284),(1.3,)),('charniere haute bout ext',(757,375),(2.6,)),('valve basse',(550,478),(-1,0.))]
    print('coordonnees : a (po) et hauteur au dessus du bas du fut (po)')
    for n,uv,xs in P: print('  %-34s'%n,' | '.join('x%4.1f a%6.2f hb%6.2f'%((x,)+tuple(pt(uv,x))) for x in xs))
