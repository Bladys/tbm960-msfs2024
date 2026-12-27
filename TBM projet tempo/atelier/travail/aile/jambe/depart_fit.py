# axe du flexible entre le collier et l'anneau, releve sur la photo b, contre la courbe du modele
import sys, numpy as np
sys.argv=['x']; R='C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/'
sys.path[:0]=[R+'travail/aile/jambe',R+'aile',R+'commun']
from PIL import Image
import redresse as rd
from anneau_fit import proj
import mouv_aile_jambe as MV
np.set_printoptions(precision=2,suppress=True)
im=np.asarray(Image.open(rd.D+'photos/daher_trappe_basse_b.jpg').convert('L'),float)
L=[]
for y in range(334,374):
    r=im[y]; c0=933+ (y-333)*.62 if not L else L[-1][1]+.6
    x=np.arange(int(c0)-16,int(c0)+17); k=x[(r[x]<85)]
    if len(k)<4: continue
    # plus long segment sombre
    s=np.split(k,np.nonzero(np.diff(k)>1)[0]+1); s=max(s,key=len); a,b=s[0],s[-1]
    # bords a mi-niveau
    def bord(i,d):
        v=[r[i+d*j] for j in range(-2,5)]; m=(min(v)+max(v))/2
        for j in range(len(v)-1):
            if (v[j]-m)*(v[j+1]-m)<=0 and v[j]!=v[j+1]: return i+d*(j-2+(m-v[j])/(v[j+1]-v[j]))
        return i
    xa,xb=bord(a,-1),bord(b,1); L.append((y,(xa+xb)/2,xb-xa))
L=np.array(L); print(L[::3])
D=np.array([1.50,2.46,3.95])
def test(T,D=D,v=.64):
    A,ta=MV.anneau(v); d=np.linalg.norm(A-D); P=MV._hermite(D,MV._u(T)*d,A,ta*d,60); q=np.array([np.asarray(proj(p),float).ravel() for p in P]); x=np.interp(L[:,0],q[:,1],q[:,0]); e=x-L[:,1]
    A0,t0=MV.anneau(0); d0=np.linalg.norm(A0-D); P0=MV._hermite(D,MV._u(T)*d0,A0,t0*d0,80); H=P0-np.array([0,MV.H0[1],MV.H0[2]]); r=np.hypot(H[:,1],H[:,2]); i=r.argmin(); return e,P0[i],r[i],MV._lg(P)
from scipy.optimize import minimize
print('actuel',[ (np.abs(e).mean(),e[::6],p,r) for e,p,r,l in [test(MV.T_DEPART)]])
for T in ((.0,-.8,.6),(-.045,-.68,.73),(.05,-.8,.6),(-.05,-.8,.6),(-.1,-.75,.65)): e,p,r,l=test(T); print(T,'ecart moyen %.2f'%np.abs(e).mean(),e[::6],'au plus pres de l axe du pied',p,'%.2f'%r)
f=lambda q: (test((q[0],-q[1],np.sqrt(max(1e-6,1-q[0]**2-q[1]**2))),np.array([1.50,2.46,3.95])+np.array([q[2],0,-1.73*q[2]*0+q[3]])))
def cout(q):
    if q[0]**2+q[1]**2>.98: return 99
    e,p,r,l=f(q); return (e**2).mean()+60*max(.95-r,0)**2*10+.3*(q[2]**2+q[3]**2)*20
r=minimize(cout,[0,.8,0,0],method='Nelder-Mead',options=dict(maxiter=600)); e,p,rr,l=f(r.x); print('optimum',r.x,'T',(r.x[0],-r.x[1],np.sqrt(1-r.x[0]**2-r.x[1]**2)),'ecart moyen %.2f max %.2f px'%(np.abs(e).mean(),np.abs(e).max()),'pied',p,'%.2f'%rr)
