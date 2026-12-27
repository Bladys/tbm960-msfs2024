# releve sous-pixel des bords concentriques : pour chaque angle, transitions le long du rayon, autour d'une courbe attendue donnee par des points (angle, rayon)
from polaire2 import *
from scipy.ndimage import gaussian_filter1d
from scipy.optimize import least_squares
UC,VC,R0,PPR=.02,.13,1.75,1100
S=TR+"/travail/phare/ref/"; P=np.load(S+"pol2.npy"); GR=P.mean(2); NA=P.shape[0]; AD=np.arange(NA)*360/NA
def suit(points, mode, larg=.03, sig=2.5, sauf=()):
    """points : [(angle, rayon attendu)] ; mode '+' clair vers l'exterieur, '-' sombre vers l'exterieur, 's' ligne sombre, 'c' ligne claire. Rend (angles, rayons)."""
    a=np.array([p[0] for p in points]+[points[0][0]+360.]); r=np.array([p[1] for p in points]+[points[0][1]]); ra=np.interp((AD-a[0])%360+a[0],a,r); o=1 if mode in "+-" else 2; F=gaussian_filter1d(GR,sig,axis=1,order=o)*dict([("+",1),("-",-1),("s",1),("c",-1)])[mode]; A,Rr,G=[],[],[]
    for i in range(NA):
        if any(s0<=AD[i]<=s1 for s0,s1 in sauf): continue
        c=(ra[i]-R0)*PPR; j0,j1=int(max(2,c-larg*PPR)),int(min(GR.shape[1]-3,c+larg*PPR)); g=F[i,j0:j1]
        if len(g)<5: continue
        k=int(g.argmax())
        if g[k]<=0 or k in (0,len(g)-1): continue
        q=.5*(g[k-1]-g[k+1])/(g[k-1]-2*g[k]+g[k+1]+1e-12); A.append(AD[i]); Rr.append(R0+(j0+k+q+.5)/PPR); G.append(g[k])
    return np.array(A),np.array(Rr),np.array(G)
def vers_uv(a,r): a=np.radians(a); return np.stack([UC+r*np.cos(a),VC+r*np.sin(a)],1)
def cercle3d(a,r,g=None,nom="",z=0.0,tilt=None,p0=None):
    q=px(de_glace(vers_uv(a,r))); o,d=rayon(q); ow=(o-O)@np.stack([XL,YL,ZL],1); dw=d@np.stack([XL,YL,ZL],1)
    def res(p):
        cu,cv,R_=p[:3]; ta,tb=p[3:5] if tilt is None else tilt; n=np.array([-ta,-tb,1.0]); n/=np.linalg.norm(n); c=np.array([cu,cv,z]); s=((c-ow)@n)/(dw@n); Q=ow+dw*s[:,None]-c; return np.linalg.norm(Q,axis=1)-R_
    x0=[UC,VC,np.median(r)]+([0,0] if tilt is None else []); s=least_squares(res,x0 if p0 is None else p0,loss="soft_l1",f_scale=.006); e=res(s.x)
    print("%-30s cu %+.3f cv %+.3f R %.3f"%(nom,*s.x[:3]),"" if tilt is not None else "lacet a=%+.3f (%.1f deg) b=%+.3f (%.1f deg)"%(s.x[3],math.degrees(math.atan(s.x[3])),s.x[4],math.degrees(math.atan(s.x[4]))),"  ecart median %.4f in, p90 %.4f, n=%d"%(np.median(np.abs(e)),np.percentile(np.abs(e),90),len(e))); return s.x,e
if __name__=="__main__":
    IB=[(0,2.212),(30,2.222),(60,2.225),(90,2.212),(120,2.204),(150,2.21),(165,2.235),(180,2.282),(200,2.335),(215,2.372),(225,2.375),(240,2.342),(255,2.33),(285,2.285),(300,2.235),(315,2.205),(330,2.203)]
    a,r,g=suit(IB,"+",.025,3,sauf=((258,276),)); np.savez(S+"b_int_blanc.npz",a=a,r=r,g=g); cercle3d(a,r,nom="bord int. blanc du collier")
    IG=[(20,1.912),(40,1.94),(60,1.952),(80,1.942),(100,1.925),(120,1.913),(140,1.922),(160,1.94),(175,1.965),(240,2.05),(255,2.03),(270,2.00),(285,1.97),(300,1.935),(320,1.928),(340,1.93),(350,1.925)]
    a,r,g=suit(IG,"s",.02,3,sauf=((178,236),)); np.savez(S+"b_glace.npz",a=a,r=r,g=g); cercle3d(a,r,nom="ligne sombre bord de glace")
