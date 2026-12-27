import warnings, sys
warnings.filterwarnings("ignore")
sys.path.insert(0,'volets_doc')
from ell import G, pts
from rectif import plan
import numpy as np
from scipy.optimize import least_squares
def poly(k,i0,i1):
    out=[]
    for it in G[k]['items'][i0:i1]:
        q=plan(pts(it,2)); out+= [q[0],q[-1]]
    a=[]; 
    for v in out:
        if not a or np.hypot(*(v-a[-1]))>.05: a.append(v)
    return np.array(a)
def circ(P):
    A=np.c_[2*P,np.ones(len(P))]; b=(P**2).sum(1); s=np.linalg.lstsq(A,b,rcond=None)[0]
    r=np.sqrt(s[2]+s[0]**2+s[1]**2); f=least_squares(lambda v:np.hypot(P[:,0]-v[0],P[:,1]-v[1])-v[2],[s[0],s[1],r])
    return f.x, np.abs(f.fun).max()
np.set_printoptions(precision=1,suppress=True)
low=poly(223,2,10); up=poly(223,10,19); top=poly(223,19,28)
print('low',low); print('up',up); print('top',top)
topf=poly(224,0,12); lowt=poly(224,12,22); inner=poly(225,0,6)
front=poly(247,len(G[247]['items'])-7,len(G[247]['items'])-2)
print('front',front)
for n,P in [('bord bas fente',low),('bord haut fente',up),('dos ferrure',top),('dos filet fin',topf),('bas fin',lowt),('fenetre',inner),('avant haut fin',front),('haut+avant',np.vstack([up,front]))]:
    c,e=circ(P); print(n,'centre %.1f %.1f R %.1f'%tuple(c),'ecart max %.2f'%e)
# common centre for low & up
def f(v): return np.r_[np.hypot(low[:,0]-v[0],low[:,1]-v[1])-v[2],np.hypot(up[:,0]-v[0],up[:,1]-v[1])-v[3]]
s=least_squares(f,[190,-250,215,225]); print('centre commun',s.x,'ecart max %.2f'%np.abs(s.fun).max(),'largeur',s.x[3]-s.x[2])
def f2(v): return np.r_[np.hypot(low[:,0]-v[0],low[:,1]-v[1])-v[2],np.hypot(up[:,0]-v[0],up[:,1]-v[1])-v[3],np.hypot(front[:,0]-v[0],front[:,1]-v[1])-v[4]]
s=least_squares(f2,[190,-250,215,225,225]); print('centre commun 3',s.x,'ecart max %.2f'%np.abs(s.fun).max())
