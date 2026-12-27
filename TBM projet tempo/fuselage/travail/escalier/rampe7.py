# main courante : mecanisme dans le plan lace ; sortie = photos (N2PD, F-HAHF, N960DH), rangee = place laissee par la porte ; genou un peu passe sous l'alignement une fois sorti
import numpy as np
from scipy.optimize import least_squares
A0=np.array([25.65,8.75]); PENTE=34.1; T=np.array([np.cos(np.radians(PENTE)),-np.sin(np.radians(PENTE))]); LB=19.75       # racine visible, direction, longueur jusqu'au centre de la boule
rot=lambda p,c,deg:np.asarray(c)+np.array([[np.cos(np.radians(deg)),-np.sin(np.radians(deg))],[np.sin(np.radians(deg)),np.cos(np.radians(deg))]])@(np.asarray(p)-np.asarray(c))
def inter(A,ra,B,rb):
    d=B-A; D=np.hypot(*d); x=(ra*ra+D*D-rb*rb)/(2*D); h2=ra*ra-x*x; u=d/D; h=np.sqrt(max(h2,0)); n=np.array([-u[1],u[0]]); return A+u*x+n*h,A+u*x-n*h,h2
def lire(q): P,s,K,I,b=q[:2],q[2],q[3:5],q[5:7],q[7]; return P,A0+s*T,K,I,b
ang=lambda a,b:np.degrees(np.arctan2(*(b-a)[::-1]))
def range_(P,S,K,I,b):
    S2=rot(S,P,-b); L1,L2=np.hypot(*(K-S)),np.hypot(*(I-K)); a,c,h2=inter(S2,L1,I,L2); k=a if a[0]<c[0] else c; return S2,k,h2,L1,L2
def res(q,det=False):
    P,S,K,I,b=lire(q); S2,k,h2,L1,L2=range_(P,S,K,I,b); u=rot(T+P,P,-b)-P; A2,B2=rot(A0,P,-b),rot(A0+LB*T,P,-b); n=np.array([-u[1],u[0]])      # n : vers le dehors
    d=lambda X:(X-A2)@n; dI,dK=-d(I),-d(k); arc=max((rot(X,P,-b))[0] for X in np.array([(24.1,9.92),(24.6,9.80),(25.2,9.62),(26.0,9.25)]))
    xt=[A2[0]+(y-A2[1])*u[0]/u[1]+.492/abs(u[1]) for y in (6.5,0,-10,-12)]; lim=[24.05,24.05,24.0,23.62]
    r={"P":(P-(22.60,9.09))/.12,"s":[(q[2]-6.42)/.2],"K":(K-(27.33,2.33))/.25,"I":(I-(22.37,-1.0))/.25,"SK":[(ang(S,K)+180-37.3)/1.5],"KI":[(ang(K,I)+180-33.8)/1.0],"casse":[((ang(S,K)-ang(K,I))-3.4)/.8],"arc":[max(arc-24.05,0)/.05],"tube x":[max(x-m,0)/.04 for x,m in zip(xt,lim)],"I/tube":[max(.95-dI,0)/.03],"K/tube":[max(.96-dK,0)/.03],"pli":[min(h2-.6,0)/.2],"b":[(b-62)/6.]}
    if det: return r,dict(P=P,S=S,K=K,I=I,b=b,S2=S2,K2=k,h2=h2,L1=L1,L2=L2,dI=dI,dK=dK,arc=arc,xt=np.array(xt),incl=np.degrees(np.arctan2(-u[0],-u[1])))
    return np.concatenate([np.atleast_1d(np.asarray(v,float)).ravel() for v in r.values()])
if __name__=="__main__":
    best=None
    for b in (54,58,62,66,70):
        for dk in (0,-.4):
            for iy in (-1.0,-1.4):
                r=least_squares(res,[22.6,9.09,6.4,27.3+dk,2.3,22.3,iy,b],x_scale=[.1,.1,.2,.2,.2,.2,.2,3],max_nfev=4000)
                if best is None or r.cost<best.cost: best=r; print("cout %.2f depart b %d"%(r.cost,b))
    r,m=res(best.x,True); np.save("rampe7.npy",best.x)
    for n,v in m.items(): print("  %-5s"%n,np.round(v,3))
    for n,v in r.items(): print("     ecart/sigma %-7s"%n,np.round(np.atleast_1d(v),2))
    print("angles S-K %.1f  K-I %.1f"%(ang(m["S"],m["K"])+180,ang(m["K"],m["I"])+180))
