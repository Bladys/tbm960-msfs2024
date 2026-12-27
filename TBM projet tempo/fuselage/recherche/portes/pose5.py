"""F-HAHF (TBM 960 s/n 1409, EBACE 2023, EB237651, 3840 x 2560) alone: camera + both door angles."""
import numpy as np, sys
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Rot
sys.path.insert(0,'.')
import pose4 as q, pose_portes as pp
k=1/3.84
def L(x1,y1,x2,y2,s): return ('l',x1*k,y1*k,x2*k,y2*k,s*k)
def Pt(x,y,s): return ('p',x*k,y*k,s*k)
A=dict(W1_f=L(1809,980,1812.5,1043,1.5),W1_a=L(1891.3,984,1895.8,1046.7,1.5),W1_t=L(1826,965.4,1876,966.7,1.5),W1_b=L(1835,1065.8,1880,1067,1.5),
 W2_f=L(1992.1,992.5,1996.3,1050.8,1.5),W2_a=L(2071.7,992.5,2076.3,1055,1.5),W2_t=L(2007.1,974.2,2055,976.3,1.5),W2_b=L(2013.3,1072.9,2063.3,1074.6,1.5),
 CF1=L(2126.5,1005,2129,1042,2),CF2=L(2129,1085,2127,1122,2),CA1=L(2426,1013,2431,1055,2),CA2=L(2432.1,1090,2431.5,1130,2),HM=L(2129,935.9,2391,952.1,3),
 PT=L(1650.8,953.3,1713.3,954.6,2),PA=L(1748.2,1000,1749.2,1063,2),PA2=L(1747.5,984,1749,1040,2),FIN=Pt(3342,495.4,3),SP=Pt(321,1178,6),CR=L(1755,897.1,2067.5,912.9,3),NW=Pt(912,1610,8))
DD=dict(DF=Pt(2241,725.4,4),DA=L(2301.4,738.3,2508.3,783.1,2),K1=('x',2334*k,None,4*k),K2=('x',2437.6*k,None,4*k),K3=('x',2522.8*k,None,4*k))
PP=dict(QA=L(1420,1005,1411,1040,3),QA2=L(1406,1075,1405,1100,3))
q.SETS=(('fhahf',A,DD,PP),)
KEYS=q.KEYS
def f(v): 
    o=dict(zip(KEYS,v[9:])); c=v[:9]; return np.array(q.eva(0,c,o,'ADP')+[(o['zn']+2.30)/.08,(o['zl']+2.30)/.05,(o['zr']+2.30)/.05,o['dyb']/.02,(o['kY']-1)/.03,(o['dx']-.03)/.03,(o['dy']-.03)/.03,c[7]/4,(c[8]-13.8)/4])
sc=np.r_[[.01,.01,.01,.3,.3,.3,.05,2,4],[.03,.03,.03,.05,.01,.05,.01,.01,.01]]
if __name__=='__main__':
    best=None
    for d in (10,15):
        for az in (30,45,60):
            pos=[5.2-d*np.cos(np.radians(az)),-d*np.sin(np.radians(az)),-.5]
            c0=np.r_[Rot.from_matrix(pp.look(np.array(pos),(5.2,0,-.9))).as_rotvec(),pos,np.log(d*.1),0,13.8]
            r0=least_squares(lambda c:np.array(q.eva(0,c,q.O0,'A')+[c[7]/4,(c[8]-13.8)/4]),c0,x_scale=sc[:9],loss='soft_l1',f_scale=4,max_nfev=300)
            for psi in (1.7,2.2):
                r=least_squares(f,np.r_[r0.x,-2.3,-2.3,-2.3,1.87,0,psi,1,.03,.03],x_scale=sc,loss='soft_l1',f_scale=3,max_nfev=400)
                if best is None or r.cost<best.cost: best=r
    r=best; o=dict(zip(KEYS,r.x[9:])); c=r.x[:9]; C=np.linalg.pinv(r.jac.T@r.jac); s2=max(1,2*r.cost/max(1,len(r.fun)-len(r.x))); sd=np.sqrt(np.diag(C)*s2)
    print('cost %.1f n %d par %d'%(r.cost,len(r.fun),len(r.x)),'cam',c[3:6].round(2),'f %.0f px (3840 wide)'%(np.exp(c[6])*3840),'dc',c[7:].round(1))
    for i,n in enumerate(KEYS): g=57.2958 if n in('phi','psi') else 1; print('%-4s %8.3f +- %.3f'%(n,o[n]*g,sd[9+i]*g))
    log=[]; q.eva(0,c,o,'ADP',log); print('residuals (px of the 1000 wide image):',' '.join(log))
    for a in (5.9,6.986): print('free corner',a,q.cabin(a,q.ZL,o).round(3))
    for n in ('QA','QA2'): print('pilot door aft edge',q.pilot(*q.Q0[n],o).round(3))
    np.save('pose5.npy',r.x)
