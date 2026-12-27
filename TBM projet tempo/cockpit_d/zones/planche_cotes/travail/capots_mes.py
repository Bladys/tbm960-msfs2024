# capots_mes.py : vraies tailles des capots MICRO (E) et DUMP (D), et du bouton DISPLAY BACKUP (E)
import sys; sys.path.insert(0,".")
import ortho as O, numpy as np
from scipy.optimize import least_squares
def px(k,plan,u,v,n):
    u,v,n=np.broadcast_arrays(np.atleast_1d(np.array(u,float)),np.atleast_1d(np.array(v,float)),np.array(n,float)); N=O.repere(plan)[3]
    return O.proj(O.C[k],O.Pinv(O.H_de(plan,u,v,0.0)+np.outer(n,N)/25.4))
def rect(k,plan,P,n,noms):
    P=np.array(P,float); s0=np.array([-1,1,1,-1.])/2; t0=np.array([1,1,-1,-1.])/2
    f=lambda w:(px(k,plan,w[0]+s0*w[2],w[1]+t0*w[3],n)-P).ravel()
    return f
def sol(k,plan,P,n,x0):
    f=rect(k,plan,P,n,0); s=least_squares(f,x0); return s.x,np.sqrt((s.fun**2).mean())
oE=lambda X,Y:(1551+X*1.0124/4.71,1980+Y*1.0124/4.71); oD=lambda X,Y:(2076+X*1.1677/8.17,2067+Y*1.1677/8.17)
mc=[oE(*p) for p in ((490,270),(985,322),(1105,918),(590,882))]; mw=[oE(*p) for p in ((555,338),(970,380),(1050,825),(620,795))]
dc=[oD(*p) for p in ((195,285),(530,290),(515,645),(175,640))]; dw=[oD(*p) for p in ((235,335),(478,340),(470,590),(222,585))]
for n in (8,9,10,11,12):
    a,e=sol("E","bas",mc,n,[-405,35,20,22]); b,g=sol("E","bas",mw,n,[-405,35,16,16]); print("MICRO E n %4.1f : cadre u %.1f v %.1f l %.1f h %.1f (%.1f px) | fenetre u %.1f v %.1f %.1f x %.1f (%.1f px)"%(n,*a,e,*b,g))
for n in (8,9,10,11,12):
    a,e=sol("D","bas",dc,n,[-169,28,20,22]); b,g=sol("D","bas",dw,n,[-169,28,16,16]); print("DUMP  D n %4.1f : cadre u %.1f v %.1f l %.1f h %.1f (%.1f px) | fenetre u %.1f v %.1f %.1f x %.1f (%.1f px)"%(n,*a,e,*b,g))
# reperes : vis de la platine de l'horametre sur E et vis de la platine PRESS sur D
print("vis E", px("E","bas",[-382.2,-382.2],[54.1,27],[1.8,1.8]).round(1).tolist(), "lu", [np.round(oE(*p),1).tolist() for p in ((1140,287),(1240,1013))])
# DISPLAY BACKUP sur E : bord rouge (4 points extremes), pastille centrale, collerette
oS=lambda X,Y:(750+X*1.0833/3.41,477+Y*1.0833/3.41)
import places
