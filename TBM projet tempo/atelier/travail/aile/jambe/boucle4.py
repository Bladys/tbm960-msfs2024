# boucle du flexible : anneau cale (anneau_fit.py), passage colle a la paroi exterieure de l'anneau, releve de la photo b
import sys, numpy as np
sys.path[:0]=['C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile']
import cotes_aile as G, inv
from scipy.optimize import minimize
from math import comb
np.set_printoptions(suppress=True,precision=3,linewidth=190)
BASE=np.array([G.X_JAMBE,G.Y_BAS_FUT,G.A_JAMBE]); H0=G.COMPAS_H0-BASE; B0=G.COMPAS_B0-BASE; _u=lambda v:np.asarray(v,float)/np.linalg.norm(v)
ob=lambda p,u: inv.pu('b',p,u)[[0,2,1]]
def base(v):
    S=G._coude(H0,B0+np.array([0,6.5*v,0]),G.L_COMPAS,(0,0,1)); s=_u(S-H0); w=np.cross([1.0,0,0],s); return s,(w if (w[2]>0 or w[1]>0) else -w)
V0=.64; s,w=base(V0); X=np.array([1.0,0,0]); enc=lambda P,o=H0: np.array([(P-o)@X,(P-o)@s,(P-o)@w])
CA,XA=np.array([2.10,2.995,.872]),_u([.172,.983,-.062])                      # centre et axe de l'anneau, repere du compas
AH=ob((975,379.5),2.17); th=_u([.24,-.53,.82]); AN,TAN=enc(AH),enc(th,0*H0); e=AN-CA; print('passage',AH,'compas',AN,'tangente',TAN,'le long %.2f ecart %.3f'%(e@XA,np.linalg.norm(e-(e@XA)*XA)),'angle avec l axe %.1f'%np.degrees(np.arccos(TAN@XA)))
e=e-(e@XA)*XA; AN=CA+e*min(1,.375/np.linalg.norm(e)); print('passage retenu',AN)
DEP,TDEP=np.array([1.50,2.46,3.95]),_u([.12,-.85,.42]); PI,TPI=np.array([3.45,B0[1]+.42,3.66]),_u([.06,-.97,-.22])
REL=np.array([ob(p,u) for p,u in (((985,386.5),2.30),((990,391),2.34),((1000,402),2.44),((1010,416),2.57),((1015,430),2.70),((1016,445),2.83),((1010,457),2.95),((999,466),3.07),((985,472),3.20),((975,481),3.32),((971,491),3.42))])
def anneau(v): s,w=base(v); return H0+AN[0]*X+AN[1]*s+AN[2]*w,_u(TAN[0]*X+TAN[1]*s+TAN[2]*w)
def herm(P,Tp,Q,Tq,n): t=np.linspace(0,1,n)[:,None]; return (2*t**3-3*t**2+1)*P+(t**3-2*t**2+t)*Tp+(-2*t**3+3*t**2)*Q+(t**3-t**2)*Tq
lg=lambda P: np.linalg.norm(np.diff(P,axis=0),axis=1).sum()
A,ta=anneau(V0); C=PI+np.array([0,6.5*V0,0]); L1=lg(herm(DEP,TDEP*np.linalg.norm(A-DEP),A,ta*np.linalg.norm(A-DEP),60)); L2=lg(np.vstack([A,REL,C])); print('longueurs mesurees %.2f %.2f total %.2f'%(L1,L2,L1+L2)); LT=float(sys.argv[1]) if len(sys.argv)>1 else round(L1+L2,2)
t=np.linspace(0,1,81)[:,None]; Bz=np.hstack([comb(5,k)*t**k*(1-t)**(5-k) for k in range(6)])
def courbe(q,A,ta,C,tc): return Bz@np.array([A,A+ta*q[0],q[2:5],q[5:8],C-tc*q[1],C])
def energie(P): d=np.diff(P,axis=0); l=np.linalg.norm(d,axis=1); u=d/l[:,None]; k=np.linalg.norm(np.diff(u,axis=0),axis=1)/(.5*(l[1:]+l[:-1])); return (k**2*.5*(l[1:]+l[:-1])).sum(),k.max()
def ecart(P): return np.linalg.norm(REL[:,None]-P[None],axis=2).min(1)
q=np.array([1.8,2.6,2.4,.3,10.4,3.2,-5.8,10.0]); sol={}; ordre=[.6,.7,.5,.4,.3,.2,.1,0,.8,.9,1.0]
for v in ordre:
    A,ta=anneau(v); C=PI+np.array([0,6.5*v,0]); d0=np.linalg.norm(A-DEP); L1=lg(herm(DEP,TDEP*d0,A,ta*d0,60)); L2=LT-L1; q=sol.get(round(v-.1,1) if v>.6 else round(v+.1,1),q).copy(); pv=.6 if v in (.6,.7) else 0
    dz=np.array([0,6.5*(v-V0),0])
    def f(x,q0=q.copy()): P=courbe(x,A,ta,C,TPI); e=energie(P); return e[0]+.02*np.exp(3*(e[1]-.85))+.006*((x-q0)**2).sum()+.05*np.maximum(x[[2,5]]-3.6,0).sum()+pv*(ecart(P-dz*np.linspace(0,1,81)[:,None])**2).sum()
    r=minimize(f,q,constraints=[dict(type='eq',fun=lambda x:lg(courbe(x,A,ta,C,TPI))-L2)],bounds=[(.6,9),(.6,9)]+[(2.0,4.0),(-13,6),(-3,15)]*2,method='SLSQP',options=dict(maxiter=500)); sol[v]=r.x; P=courbe(r.x,A,ta,C,TPI); e=energie(P)
    print(v,r.success,'L1 %.2f L2 %.2f'%(L1,L2),'E %.2f rayon mini %.2f'%(e[0],1/e[1]),'avant',P[P[:,2].argmax()],'u %.2f %.2f'%(P[:,0].min(),P[:,0].max()),'h',P[:,1].min().round(2),P[:,1].max().round(2))
np.save('boucle4.npy',np.array([[v,*sol[v]] for v in sorted(sol)])); print(repr(np.array([sol[v] for v in sorted(sol)]).round(3)))
print('AN',AN.round(3).tolist(),'TAN',TAN.round(3).tolist(),'TPI',TPI.round(3).tolist(),'LT %.2f'%LT); print('REL',REL.round(2).tolist())
q=(sol[.6]*.6+sol[.7]*.4); A,ta=anneau(V0); C=PI+np.array([0,6.5*V0,0]); print('ecarts a .64 (interpole)',ecart(courbe(q,A,ta,C,TPI)).round(2))
