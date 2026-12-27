from h55 import *
FEN={("p2",1):(.3,2.5),("bl",1):(-.6,.9),("ri",1):(.5,2.4),("ri",-1):(.5,2.6)}
def bord(k,s,x,signe=1,fen=None,sig=2.0):
    d0,d1=fen or FEN[k,s]; d,v=profil(k,x,s,d0-.6,d1+.6,241,1.0,11); g=np.gradient(gaussian_filter(v,sig),d)*signe; m=(d>=d0)&(d<=d1); i=np.argmax(np.where(m,g,-1e9)); return d[i],g[i]
def sens(k,s,x,d):
    """d' apparent quand la levre monte de dy : derivee d(d')/d(dy)"""
    f=lambda dd,dy: C[k](P(np.array([x]),E.levre_bas(np.array([x]))+dd,dy,s))[0]; u0=f(d,0); du=(f(d+.05,0)-u0)/.05; dx=(C[k](P(np.array([x+.05]),E.levre_bas(np.array([x+.05]))+d,0,s))[0]-u0)/.05; dy_=(f(d,.05)-u0)/.05; return np.linalg.solve(np.stack([du,dx],1),dy_)[0]
if __name__=="__main__":
    print("  x |  p2     bl     ri+    ri-  | sensibilites             | d vrai  dy   restes")
    R=[]
    for x in np.arange(6,90,4.0):
        L=[];
        for (k,s) in FEN:
            if k=="bl" and 38<x<47: L.append((np.nan,0)); continue
            if (k,s)==("ri",-1) and x<13: L.append((np.nan,0)); continue
            dd,g=bord(k,s,x); L.append((dd,sens(k,s,x,dd)))
        D=np.array(L); ok=~np.isnan(D[:,0]); w=np.array([1,1,.6,.6])[ok]; A=np.stack([np.ones(ok.sum()),D[ok,1]],1); sol,*_=np.linalg.lstsq(A*w[:,None],D[ok,0]*w,rcond=None); r=A@sol-D[ok,0]; R.append((x,*sol)); print("%3d | "%x+" ".join("%6.2f"%v for v in D[:,0])+" | "+" ".join("%6.2f"%v for v in D[:,1])+" | %6.2f %6.2f "%tuple(sol),r.round(2))
    R=np.array(R); c=np.polyfit(R[:,0],R[:,1],1); q=np.polyfit(R[:,0],R[:,2],1); print("d(x) = %.3f + %.4f x ; dy(x) = %.3f + %.4f x"%(c[1],c[0],q[1],q[0])); print("a levre = %.2f + %.4f x"%(-382.6+c[1],.0326+c[0]))
