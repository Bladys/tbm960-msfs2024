# Axe de pivotement, verin et trajectoire du train principal gauche : ajustement commun de mes mesures
# repere jambe, pouces : x exterieur depuis le plan de roue, a avant depuis l'axe de roue, h haut depuis l'axe de roue, amortisseur DETENDU
import numpy as np
from scipy.optimize import least_squares
np.set_printoptions(suppress=True,precision=2,linewidth=170)
AF,AR=16.9,-4.6     # stations des rotules (longeron avant 25 %, longeron arriere)
def R(u,t):
    u=u/np.linalg.norm(u); K=np.array([[0,-u[2],u[1]],[u[2],0,-u[0]],[-u[1],u[0],0]]); return np.eye(3)+np.sin(t)*K+(1-np.cos(t))*K@K
def geo(v):
    f=np.array([v[0],AF,v[1]]); r=np.array([v[2],AR,v[3]]); return f,r,v[4],np.array(v[5:8]),np.array(v[8:11])
def bouge(v,P,frac=1.):
    f,r,th,_,_=geo(v); return (np.atleast_2d(np.array(P,float))-r)@R(f-r,-th*frac).T+r
def res(v,avec=(1,1)):
    f,r,th,b,e=geo(v); w=bouge(v,[0,0,0])[0]; b2=bouge(v,b)[0]; Le=np.linalg.norm(b-e); Lr=np.linalg.norm(b2-e)
    n0=np.array([1.,0,0]); n1=(bouge(v,[1,0,0])-bouge(v,[0,0,0]))[0]   # normale de roue ; angle dans le plan transversal
    sw=np.degrees(np.arctan2(-n1[2],n1[0]))
    q=[(w[0]+35.36)/.6,(w[1]-4.85)/.5,(w[2]-33.1)/.6,(sw-85.9)/1.5]
    q+=[(b[0]-2.0)/.4,(b[1]+3.8)/.4,(b[2]-28.8)/.3,(e[0]+25.45)/1.,(e[1]+3.75)/.3,(e[2]-31.0)/1.]
    q+=[(Lr-19.9)/.8,(Le/Lr-1.42)/.05*avec[0]]
    q+=[(f[2]-37.1)/1.3*avec[1],(r[2]-35.6)/1.3*avec[1],(f[0]-1.15)/1.2,(f[2]-34.2)/1.2]
    return np.array(q)
def run(**k):
    best=None
    for th in (80,86,92):
        s=least_squares(res,[1.,36,-1,36,np.radians(th),2,-3.8,28.8,-25.4,-3.75,31.],kwargs=k)
        if best is None or s.cost<best.cost: best=s
    return best
if __name__=='__main__':
    for nom,k in (('tout',{}),('sans rapport de longueur',dict(avec=(0,1))),('sans C-GOWX',dict(avec=(1,0)))):
        s=run(**k); v=s.x; cov=np.linalg.pinv(s.jac.T@s.jac); sd=np.sqrt(np.diag(cov)); f,r,th,b,e=geo(v)
        w=bouge(v,[0,0,0])[0]; b2=bouge(v,b)[0]; Le=np.linalg.norm(b-e); Lr=np.linalg.norm(b2-e); u=(f-r)/np.linalg.norm(f-r)
        rr=np.linalg.norm(np.cross(-r,u))
        print('==',nom,'chi2 %.1f / %d obs'%(2*s.cost,len(s.fun)))
        print('  rotule avant x %.2f+-%.2f h %.2f+-%.2f | rotule arriere x %.2f+-%.2f h %.2f+-%.2f | axe a la station roue x %.2f h %.2f'%(f[0],sd[0],f[2],sd[1],r[0],sd[2],r[2],sd[3],*(r+(f-r)*(-AR/(AF-AR)))[[0,2]]))
        print('  basculement %.1f+-%.1f deg ; rayon axe->roue %.2f ; roue relevee'%(np.degrees(th),np.degrees(sd[4]),rr),w)
        print('  oeil de tige bas',b,'haut',b2,'; oeil arriere',e)
        print('  verin sorti %.2f rentre %.2f course %.2f (%.0f mm) rapport %.3f'%(Le,Lr,Le-Lr,(Le-Lr)*25.4,Le/Lr))
        print('  residus',np.round(s.fun,1))
        if nom=='tout': np.save('H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/train_jambe/outils/cinematique.npy',v); V=v
    print('trajectoire (repere projet : x gauche+, a, y ; sol -54 en charge statique, y calcule depuis la hauteur au sol de la jambe detendue)')
    y0=-54+7.5-5.05   # axe de roue detendu, fut en place : axe statique -46.5, detente 5.05 po
    f,r,th,b,e=geo(V)
    pr=lambda P:(76.26+P[0],-161.08+P[1],y0+P[2])
    for n,P in (('rotule avant',f),('rotule arriere',r),('oeil arriere du verin',e)): print('  %-24s x %.1f a %.1f y %.1f'%(n,*pr(P)))
    for q in (0,.1,.2,.3,.4,.5,.6,.7,.8,.9,1):
        w=bouge(V,[0,0,0],q)[0]; b2=bouge(V,b,q)[0]; L=np.linalg.norm(b2-e); 
        print('  basc. %4.1f deg  roue x %.1f a %.1f y %.1f | oeil tige x %.1f a %.1f y %.1f | verin %.2f | rentree %.2f po | angle verin %.1f deg'%(np.degrees(th)*q,*pr(w),*pr(b2),L,np.linalg.norm(b-e)-L,np.degrees(np.arctan2(b2[2]-e[2],b2[0]-e[0]))))
