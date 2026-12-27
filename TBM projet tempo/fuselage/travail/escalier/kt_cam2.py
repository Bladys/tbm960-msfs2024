import sys; sys.path.insert(0,".")
from kt_cam import *
def fit(sauf,f0,sf,vp=True,vw=40.):
    def r_(q):
        a=res(q,f0,sf,sauf); R=Rm(q[3:6]); d=R@np.array([0,0,1.]); v=np.array([q[7]+q[6]*d[0]/d[2],q[8]+q[6]*d[1]/d[2]]); return np.r_[a,(v-(24,375))/(vw,vw/2)] if vp else a
    best=None
    for cx,ca,cy in itertools.product((30,40,55),(-235,-250,-270),(12,18)):
        q0=np.r_[cx,cy,ca,np.radians(60),-.12,0,f0,950,622]
        try: r=least_squares(r_,q0,loss="soft_l1",max_nfev=600,x_scale=np.r_[10,10,10,.1,.1,.1,300,30,30])
        except Exception as x: continue
        if best is None or r.cost<best.cost: best=r
    q=best.x; print("cout %.2f"%best.cost,"camera",np.round(q[:3],1),"az %.1f el %.1f roulis %.1f f %.0f centre %.0f %.0f"%(*np.degrees(q[3:6]),*q[6:])); print("   bord",np.round(bordres(q),1).tolist(),"tube bas",np.round(tubebas(q),1).tolist()); print("   ",{n:np.round(proj(q,X)[0]-u,1).tolist() for n,(X,u,w) in PT.items()}); return q
if __name__=="__main__":
    for sauf in ((),("R1","R2"),("S","racine")):
        for f0,sf in ((1600,150),(1300,100)): print("sans",sauf,f0); q=fit(sauf,f0,sf)
