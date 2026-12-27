import io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    from ramair import *
K=lambda v: O.H_de("bas",np.array([0.]),np.array([v]),0.)[0]
def resf(y,f): return res(np.r_[y[:6],f,y[6:]])
for f in (900,1200,1600,2200,3200):
    best=None
    for ex in (-10,-5,0,6):
        for h in (15,25,40):
            d=f*29.4/93/25.4; el=np.radians(h); az=np.radians(18); e=B(340,-57)+d*np.array([np.sin(az)*np.cos(el)*np.sign(1),np.sin(el),-np.cos(el)*np.cos(az)]); e[0]=B(340,-57)[0]+d*np.sin(az)*np.cos(el)*(1 if ex>-8 else 2)
            z_=B(330,-60)-e; z_/=np.linalg.norm(z_); x_=np.cross(z_,[0,1,0]); x_/=np.linalg.norm(x_); x_=x_ if x_[0]<0 else -x_; y_=np.cross(z_,x_); y_=y_ if y_[1]<0 else -y_; R0=np.stack([x_,y_,z_])
            if np.linalg.det(R0)<0: R0[2]*=1
            if np.linalg.det(R0)<0: continue
            y0=np.r_[e,Ro.from_matrix(R0).as_rotvec(),324,-282,10,8,24,11,0,0,0,0]
            s=least_squares(lambda y:resf(y,f),y0,x_scale=np.r_[5,5,5,.2,.2,.2,5,5,5,10,2,5,1,1,1,1],max_nfev=300)
            if best is None or s.cost<best.cost: best=s
    z=best.x; print("f",f,"cout %.1f"%best.cost,"camera",z[:3].round(1),"boite u v n",z[6:9].round(1),"incl %.1f cote %.1f prof %.1f"%tuple(z[9:12]),"decal A",z[12:14].round(1),"D",z[14:16].round(1))
