import numpy as np, sys
def basis(yaw,pit,rol):
    r=np.array([1,0,0.]);u=np.array([0,0,1.]);w=np.array([0,-1,0.])
    c,s=np.cos(yaw),np.sin(yaw); r1=c*r-s*w; w1=c*w+s*r
    c,s=np.cos(pit),np.sin(pit); w2=c*w1+s*u; u2=c*u-s*w1
    c,s=np.cos(rol),np.sin(rol); return c*r1+s*u2, c*u2-s*r1, w2
class Cam:
    def __init__(s,p,cx,cy): s.C=p[:3]; s.r,s.u,s.w=basis(*p[3:6]); s.f=p[6]; s.cx=cx; s.cy=cy
    def ray(s,x,y): d=s.w+((x-s.cx)/s.f)*s.r+((s.cy-y)/s.f)*s.u; return d/np.linalg.norm(d)
    def planeX(s,x,y,X): d=s.ray(x,y); t=(X-s.C[0])/d[0]; return s.C+t*d
    def planeY(s,x,y,Y): d=s.ray(x,y); t=(Y-s.C[1])/d[1]; return s.C+t*d
    def planeZ(s,x,y,Z): d=s.ray(x,y); t=(Z-s.C[2])/d[2]; return s.C+t*d
    def cyl_vert(s,x,y,hx,hy,W):   # points of the ray at horizontal distance W from the vertical axis (hx,hy)
        d=s.ray(x,y); a=d[0]**2+d[1]**2; b=2*(d[0]*(s.C[0]-hx)+d[1]*(s.C[1]-hy)); c=(s.C[0]-hx)**2+(s.C[1]-hy)**2-W*W; D=b*b-4*a*c
        return [] if D<0 else [s.C+t*d for t in ((-b-np.sqrt(D))/(2*a),(-b+np.sqrt(D))/(2*a))]
if __name__=="__main__":
    cam=Cam(np.load(__file__.replace("angles.py","cam_hahf.npy")),1920,1280)
    print("CABIN DOOR")
    for X in (5.47,5.52):
        h=cam.planeX(2112,935,X); e=cam.planeX(2292.8,663,X-0.02); sl=cam.planeX(2243,729,X); print(" X=%.2f hinge front (Y %.3f Z %.3f)  outer lip corner (Y %.3f Z %.3f)  seal corner (Y %.3f Z %.3f)"%(X,*h[1:],*e[1:],*sl[1:]))
        for nm,q,zc,yc in (("outer lip",e,-0.42,0.56),("seal edge",sl,-0.40,0.56)):
            v=q[1:]-h[1:]; c=np.array([yc,zc])-h[1:]; ang=np.degrees(np.arctan2(v[0],-v[1])-np.arctan2(c[0],-c[1])); print("    %s chord %.3f (closed chord %.3f)  opening angle %.1f deg ; edge height above hinge %.3f, outboard of hinge %.3f"%(nm,np.hypot(*v),np.hypot(*c),ang,v[1],v[0]))
    for X in (6.50,6.56,6.60):
        h=cam.planeX(2410,955,X); e=cam.planeX(2575,794,X); print(" X=%.2f hinge aft (Y %.3f Z %.3f)  aft lip corner (Y %.3f Z %.3f)"%(X,*h[1:],*e[1:]))
    print("PILOT DOOR")
    for hx,hy,W in ((3.41,0.67,0.78),(3.41,0.67,0.80),(3.43,0.67,0.76),(3.38,0.67,0.82)):
        for (x,y) in ((1402.4,1080),(1407.9,1020)):
            for q in cam.cyl_vert(x,y,hx,hy,W):
                a=np.degrees(np.arctan2(q[1]-hy,q[0]-hx)); print("  hinge (%.2f,%.2f) W %.2f px (%.0f,%.0f): free edge X %.3f Y %.3f Z %.3f -> angle from closed %.1f deg"%(hx,hy,W,x,y,*q,a))
