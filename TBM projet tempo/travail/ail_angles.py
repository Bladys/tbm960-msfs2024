# angles d'aileron et d'aerofrein sur la vue arriere BL7C0508 (TBM 930 N2PD) avec la camera deja resolue
import numpy as np
p=np.load(r"C:\Users\Rays\AppData\Local\Temp\claude\s\422729026642\scratchpad\fuselage\recherche\empennage\v\cam_bl.npy")
W,H=3840,2560
def rot(a):
    yaw,pit,rol=a
    f=np.array([-np.cos(pit)*np.cos(yaw),np.cos(pit)*np.sin(yaw),np.sin(pit)])
    r=np.cross(f,[0,0,1.0]); r/=np.linalg.norm(r); u=np.cross(r,f); c,s=np.cos(rol),np.sin(rol)
    return np.array([c*r+s*u,-s*r+c*u,f])
R=rot(p[3:6]); C=p[:3]; F=p[6]
def ray(uv):
    u,v=uv[0]*2/3,uv[1]*2/3
    return np.array([(u-W/2)/F,-(v-H/2)/F,1.0])@R
def at(uv,axis,val):
    d=ray(uv); t=(val-C[axis])/d[axis]; return C+t*d
def proj(X):
    d=(np.atleast_2d(X)-C)@R.T
    return np.c_[W/2+F*d[:,0]/d[:,2],H/2-F*d[:,1]/d[:,2]]*1.5
def arm(a): return (43.25-a)*0.0254
if __name__=="__main__":
    print("camera",C,np.degrees(p[3:6]),"f",F*1.5)
    # points fixes : raccord du saumon, bout de volet
    fix={"G saumon BF":((505.5,1995.5),-6.084),"G volet BF":((958.5,2043.0),-5.08),
         "D saumon BF":((5426,1902.0),6.084),"D volet BF":((5078,1958.5),5.08)}
    for k,(uv,y) in fix.items():
        q=at(uv,1,y); print(f"{k:14s} sur Y={y:6.3f} : bras {q[0]:.3f} m  Z {q[2]:.3f}   (plan : {arm(-178.4) if abs(y)>6 else arm(-182.0):.3f})")
    mob={"G aileron ext":((513,1969),-6.07),"G aileron int":((962,2008),-5.10),
         "D aileron ext":((5407.5,1938.5),6.07),"D aileron int":((5081.5,1993.5),5.10)}
    for k,(uv,y) in mob.items():
        q=at(uv,1,y); print(f"{k:14s} sur Y={y:6.3f} : bras {q[0]:.3f} m  Z {q[2]:.3f}")
