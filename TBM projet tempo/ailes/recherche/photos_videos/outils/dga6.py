"""fence with its solved feet : height of the top edge, dots, and sun direction (is the bright spot in the shadow the light passing through the dot ?)"""
from dga3 import *
from dga5 import Q,h
import io,contextlib
res={}
for s,sg in (('G',-1),('D',1)):
    A0,B0=X['fenAv'+s],X['fenAr'+s]; u=(B0-A0); u[2]=0; u/=np.linalg.norm(u)
    for nm,pent in (('vertical',0.),('square to skin',6.5)):
        w=np.array([0,-sg*np.sin(np.radians(pent)),np.cos(np.radians(pent))]); n=np.cross(u,w); G=plan(A0,n); out={}
        for t in ('nez','top','arr_bas','points'): out[t]=[G(5,uv) for uv in Q[s][t]]
        k=1/np.cos(np.radians(pent+0)); print('fence',s,nm); [print('   %-8s'%t,' '.join('(%.3f h%+.3f)'%(p[0],h(p)*(1 if pent==0 else np.cos(np.radians(6.5)))) for p in v)) for t,v in out.items()]
        res[s,nm]=out
S={'G':[skin(5,(983.6,1319)),skin(6,(996.5,307.6))],'D':[skin(5,(2202.5,720)),skin(6,(1562.6,632.6))]}
for nm in ('vertical','square to skin'):
    for s in 'GD':
        d=res[s,nm]['points'][0]
        for t in S[s]: v=t-d; print(nm,s,'dot -> spot per metre of drop : aft %+.2f  right %+.2f   (drop %.3f m)'%(v[0]/-v[2],v[1]/-v[2],-v[2]))
# sun direction from top edge -> shadow edge, both wings together : unknown (sa, sy), top height taken from the vertical plane
from scipy.optimize import least_squares
def ombre(P,sa,sy,s):
    lo,hi=0,.4
    f=lambda t:(P[2]-t)-float(surf(P[0]+t*sa,abs(P[1]+t*sy),z0,fg if s=='G' else fd))
    for _ in range(40):
        m=(lo+hi)/2; lo,hi=(m,hi) if f(m)>0 else (lo,m)
    return P+np.array([lo*sa,lo*sy,-lo])
Os={'G':[skin(5,uv) for uv in Q['G']['ombre'][2:]]+[skin(6,uv) for uv in ((1000,295.5),(990,311),(982,322),(968.5,340.5))],'D':[skin(5,uv) for uv in Q['D']['ombre'][2:]]+[skin(6,uv) for uv in ((1569,611),(1558,625),(1545,642),(1530,662))]}
def cout(p,det=False):
    sa,sy,H=p; r=[]
    for s in 'GD':
        A0,B0=X['fenAv'+s],X['fenAr'+s]; T=[A0+(B0-A0)*t for t in np.linspace(.1,1,10)]; T=[np.array([a[0],a[1],float(surf(a[0],abs(a[1]),z0,fg if s=='G' else fd))+H]) for a in T]; L=np.array([ombre(t,sa,sy,s) for t in T])
        for o in Os[s]: r.append(np.interp(o[0],L[:,0],L[:,1])-o[1])
    return np.array(r)
q=least_squares(cout,[.5,-1.5,.045]); print('sun: per metre of drop aft %.2f, right %.2f ; fence height %.3f ; rms %.1f mm'%(*q.x,1000*np.sqrt(np.mean(q.fun**2))),np.round(1000*q.fun))
for H in (.035,.04,.045,.05,.055,.06):
    q2=least_squares(lambda p:cout([p[0],p[1],H]),[.5,-1.5]); print('  height imposed %.3f : aft %.2f right %.2f rms %.1f mm'%(H,*q2.x,1000*np.sqrt(np.mean(q2.fun**2))))
