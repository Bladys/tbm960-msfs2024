import warnings, sys
warnings.filterwarnings("ignore")
sys.path.insert(0,'volets_doc')
from ell import G, pts
from rectif import plan, Ji, X
from arcfit import circ
import numpy as np
from scipy.optimize import least_squares
def lines(k,sel):
    a=[]
    for i in sel:
        q=plan(pts(G[k]['items'][i],2))
        for v in (q[0],q[-1]):
            if not any(np.hypot(*(v-w))<.05 for w in a): a.append(v)
    return np.array(a)
def idx(k,x0,x1,y0,y1):
    r=[]
    for i,it in enumerate(G[k]['items']):
        q=plan(pts(it,2)); 
        if it[0]=='l' and all(x0<=v[0]<=x1 and y0<=v[1]<=y1 for v in q): r.append(i)
    return r
s=Ji@X
print('decalage du plan par unite de profondeur',s)
it223=G[223]['items']
for i,it in enumerate(it223): 
    pass
low=lines(223,range(2,10)); up=lines(223,range(10,20)); back=lines(223,range(20,30))
print('back',back)
lown=lines(224,range(12,22)); front=lines(247,[i for i in range(len(G[247]['items'])) if G[247]['items'][i][0]=='l'][-7:-2])
print('front',front)
backthin=lines(224,range(0,12))
def f(v):
    cx,cy,Rl,Ru,d=v
    r=[np.hypot(lown[:,0]-cx,lown[:,1]-cy)-Rl, np.hypot(up[:,0]-cx,up[:,1]-cy)-Ru,
       np.hypot(low[:,0]-cx+d*s[0],low[:,1]-cy+d*s[1])-Rl, np.hypot(front[:,0]-cx,front[:,1]-cy)-Ru]
    return np.concatenate(r)
o=least_squares(f,[190,-255,215,226,6.])
print('centre face proche %.2f %.2f  Rbas %.2f Rhaut %.2f prof %.2f'%tuple(o.x),'ecart max %.2f rms %.2f'%(np.abs(o.fun).max(),np.sqrt((o.fun**2).mean())))
J=np.linalg.inv(o.jac.T@o.jac); print('sigma',np.sqrt(np.diag(J)*(o.fun**2).sum()/(len(o.fun)-5)))
c,e=circ(back); print('dos',c,e); c,e=circ(backthin); print('dos fin',c,e)
# caps
def curvepts(k,sel,n=12): return np.vstack([plan(pts(G[k]['items'][i],n)) for i in sel])
cs=[i for i,it in enumerate(G[225]['items']) if it[0]=='c']; c,e=circ(curvepts(225,cs)); print('bout de fente (loin)',c,e)
for k in (222,227,218,219,212):
    cs=[i for i,it in enumerate(G[k]['items']) if it[0]=='c']
    if cs:
        c,e=circ(curvepts(k,cs)); print('courbe',k,'centre %.1f %.1f R %.1f'%tuple(c),e)
