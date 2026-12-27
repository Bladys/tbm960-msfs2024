"""camera of the AOPA photo 260115_TBM980DAHER-3 (4000x2250) ; frame: arm m (aft of datum), Y right +, z above ground plane ; wing = official planform (aile_off.py of the 'cotes' folder, read only)"""
import sys; sys.dont_write_bytecode=True
C="H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/cotes/"; sys.path.insert(0,C)
import numpy as np, aile_off as A
from scipy.optimize import least_squares
W,H=4000,2250
Q={'spinner':((.575,0,1.499),(.02,.01,.015),(3404.6,1332.9),1.5),
 'R1':((5.155,.625,2.116),(.012,.015,.015),(1970.2,1083.7),1.5),'R2':((5.768,.625,2.116),(.012,.015,.015),(1823.9,1075.7),1.5),
 'R3':((6.380,.625,2.116),(.012,.015,.015),(1684.8,1065.2),1.5),'R4':((6.963,.625,2.116),(.012,.015,.015),(1552.2,1051.1),2.),
 'rudTE':((11.157,0,4.352),(.012,.015,.012),(666.0,265.0),1.5),'finLE':((10.30,0,4.28),(.15,.02,.15),(822.4,275.),2.),
 'stabD':((10.115,2.46,2.49),(.025,.025,.025),(386,1087),2.),'stabG':((10.115,-2.46,2.49),(.025,.025,.025),(1581,604),2.)}
K=list(Q); PR=np.array([Q[k][0] for k in K]); SG=np.array([Q[k][1] for k in K]); UV=np.array([Q[k][2] for k in K],float); PS=np.array([Q[k][3] for k in K])
def rot(a):
    yaw,pit,rol=a; f=np.array([np.cos(pit)*np.cos(yaw),np.cos(pit)*np.sin(yaw),np.sin(pit)]); r=np.cross(f,[0,0,1.]); r/=np.linalg.norm(r); u=np.cross(r,f); c,s=np.cos(rol),np.sin(rol); return np.array([c*r+s*u,-s*r+c*u,f])
def proj(p,X):
    d=(np.atleast_2d(X)-p[:3])@rot(p[3:6]).T; F=np.exp(p[6]); return np.c_[W/2+p[7]+F*d[:,0]/d[:,2],H/2+p[8]-F*d[:,1]/d[:,2]]
CAL=2.0
YT=np.linspace(.3,6.08,40); FT=np.linspace(0,1,101); TT=[]
for _y in YT:
    (au,zu),(al,zl)=A.section(_y,6.5,CAL,0.,n=161); TT.append(np.interp(A.LE(_y)+FT*A.c(_y),au,zu))
TT=np.array(TT)
def surf(arm,y,z0,fl):
    y=np.clip(np.asarray(y,float),.3,6.08); f=np.clip((np.asarray(arm)-A.LE(y))/A.c(y),0,1); i=(y-.3)/(6.08-.3)*39; j=f*100; i0=np.minimum(i.astype(int),38) if i.ndim else min(int(i),38); j0=np.minimum(j.astype(int),99) if j.ndim else min(int(j),99); a=i-i0; b=j-j0
    return z0+(1-a)*((1-b)*TT[i0,j0]+b*TT[i0,j0+1])+a*((1-b)*TT[i0+1,j0]+b*TT[i0+1,j0+1])+fl*(y/6.0805)**2
# pixel lines on the wing
LIN={'D_BOOT':('BOOT',1,[(2176,1430),(2073,1465),(1907,1519.4),(1618,1613.6),(1581.6,1626.4),(1334,1707),(1161,1764),(1003.6,1813.4),(853,1862.4),(671,1920.6)]),
     'G_BOOT':('BOOT',-1,[(2806.9,1070),(2980,951.5),(3180,814.5),(3234.3,778.4),(3295.9,736.4),(3367.3,685),(3440,635.5),(3547.9,560),(3588,532.1)]),
     'G_TE':('TE',-1,[(2780,916),(2860,865.9),(2892.8,847.8),(2934.1,821),(3065.2,740),(3120,703.4),(3186,664.1)])}
BT={'wG_TE':((5.790,-1),(3359.0,327.1)),'wG_LE':((5.549,-1),(3421.9,323.3)),'wD_TE':((5.790,1),(148.3,1762.5)),'wD_LE':((5.549,1),(200.,1771.3))}
LIP=(5.86736418,-0.06927412)   # official 900 drawing: aft edge of the upper skin (flap shroud lip)
def ligne(n,Y,b):  return LIP[0]+LIP[1]*Y if n=='TE' else b[0]+b[1]*Y
def res(x,tout=False):
    cam=x[:9]; z0,fg,fd=x[9:12]; b=x[12:14]; X=x[15:].reshape(-1,3); r=[((X-PR)/SG).ravel(),((proj(cam,X)-UV)/PS[:,None]).ravel(),x[7:9]/np.array([40.,120.]),[(z0-.98)/.06,(fg-.08)/.1,(fd-.08)/.1,(b[0]-4.441)/.03,(b[1]-.0201)/.01,x[14]/.03]]; e={}
    for k,(n,sg,P) in LIN.items():
        P=np.array(P,float); Y=np.linspace(.6 if n=='BOOT' else .8,6.0 if n=='BOOT' else 5.15,14); ar=ligne(n,Y,b); q=proj(cam,np.c_[ar,sg*Y,surf(ar,Y,z0,fg if sg<0 else fd)])
        o=np.argsort(q[:,0]); q=q[o]; m=np.interp(P[:,0],q[:,0],q[:,1]); s=np.gradient(q[:,1],q[:,0]).mean(); d=(P[:,1]-m)/np.hypot(1,s); e[k]=d; r.append(d/1.0)
    for k,((a,sg),uv) in BT.items():
        z=z0+6.0805*np.tan(np.radians(6.5))+(fg if sg<0 else fd)*1.11+.526+x[14]-(.016 if a>5.7 else 0); d=proj(cam,[[a,sg*6.405,z]])[0]-np.array(uv); e[k]=d; r.append(d/3.)
    return e if tout else np.concatenate([np.ravel(q) for q in r])
def rf(c): return np.r_[((proj(c,PR)-UV)/2.).ravel(),c[7:9]/np.array([40.,120.])]
def resoudre():
    best=None
    for dist in (15,30):
        for yaw in np.radians((-20,-40,-60)):
            for pit in np.radians((-10,-25)):
                f=np.array([np.cos(pit)*np.cos(yaw),np.cos(pit)*np.sin(yaw),np.sin(pit)]); c0=np.array([4.5,0,1.7])-dist*f
                q=least_squares(rf,np.r_[c0,yaw,pit,0,np.log(dist*230.),0,0],x_scale=[1,1,1,.1,.1,.1,.1,50,50],loss='soft_l1',f_scale=3.,max_nfev=150)
                if best is None or q.cost<best.cost: best=q
    print('fuselage only: cost %.1f'%best.cost,'cam',np.round(best.x[:3],2),np.round(np.degrees(best.x[3:6]),1),'F %.0f'%np.exp(best.x[6]),'pp',np.round(best.x[7:9]))
    x0=np.r_[best.x,.98,.08,.08,4.441,.0201,0.,PR.ravel()]
    return least_squares(res,x0,x_scale=np.maximum(np.abs(x0),.05),loss='soft_l1',f_scale=3.,max_nfev=80)
def ray(cam,uv):
    F=np.exp(cam[6]); d=np.array([(uv[0]-W/2-cam[7])/F,-(uv[1]-H/2-cam[8])/F,1.0]); return cam[:3],d@rot(cam[3:6])
def surface(x,uv,dz=0):
    cam=x[:9]; z0,fg,fd=x[9:12]; z=1.4; c,d=ray(cam,uv)
    for _ in range(200):
        q=c+(z-c[2])/d[2]*d; y=abs(q[1]); z=.7*z+.3*(surf(q[0],y,z0,fg if q[1]<0 else fd)+dz)
    return q
if __name__=='__main__':
    q=resoudre(); x=q.x; np.save('H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/photos_videos/outils/cam980.npy',x); sd=np.sqrt(np.diag(np.linalg.pinv(q.jac.T@q.jac)))
    print('cost %.1f'%q.cost,'cam',np.round(x[:3],2),'yaw pit rol',np.round(np.degrees(x[3:6]),2),'F %.0f'%np.exp(x[6]),'pp',np.round(x[7:9]),'dist %.1f'%np.linalg.norm(x[:3]-[4.8,0,1.2]))
    print('z0 %.3f(%.3f) flex L %.3f(%.3f) R %.3f(%.3f) boot %.3f %.4f'%(x[9],sd[9],x[10],sd[10],x[11],sd[11],*x[12:14]))
    X=x[15:].reshape(-1,3); print('winglet height corr %.3f'%x[14])
    for k,a,b,s,p in zip(K,proj(x[:9],X),UV,X,PR): print('  %-8s px %5.1f %5.1f  shift mm %s'%(k,*(a-b),np.round(1000*(s-p)).astype(int)))
    for k,v in res(x,True).items(): print('  ',k,np.round(v,1))
