"""N700EL (TBM 700, right side, flaps at TAKE-OFF) : camera from windows, wheels ; then side profile of the three split fairings in aircraft axes, turned back to UP and on to LANDING with the known axis
 frame : arm (m), Y right +, z above the ground plane of the wing model (fuselage level)"""
import sys; sys.dont_write_bytecode=True
C="H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/cotes/"; sys.path.insert(0,C)
import numpy as np, aile_off as A
from scipy.optimize import least_squares
W,H=4288,3216; F0=41.95*695.
WIN=[(5.155,(2429.3,1802.)),(5.7675,(2190.5,1811.5)),(6.376,(1951.5,1818.5)),(6.985,(1714.5,1825.))]
def rot(q):
    yaw,pit,rol=q; f=np.array([-np.sin(yaw)*np.cos(pit),-np.cos(yaw)*np.cos(pit),-np.sin(pit)]); r=np.cross(f,[0,0,1.]); r/=np.linalg.norm(r); u=np.cross(r,f); c,s=np.cos(rol),np.sin(rol); return np.array([c*r+s*u,-s*r+c*u,f])
def proj(p,X): d=(np.atleast_2d(X)-p[:3])@rot(p[3:6]).T; F=F0*np.exp(p[6]); return np.c_[W/2+F*d[:,0]/d[:,2],H/2-F*d[:,1]/d[:,2]]
def res(x):
    p=x[:7]; zw,za=x[7:9]; r=[]
    for a,uv in WIN: r+=list((proj(p,[[a,.625,2.116]])[0]-uv)/np.array([2.,1.5]))
    n=proj(p,[[2.275,.06,x[9]]])[0]-(3557,2441.); r+=[n[0]/5.,n[1]/4.]
    g=proj(p,[[2.275+2.914,-1.87,zw]])[0]-(2377,2412.); d=proj(p,[[2.275+2.914,1.937,zw]])[0]-(2470,2472.); r+=[g[0]/6.,g[1]/2.,d[0]/6.,d[1]/3.]
    r+=[(zw-.23)/.06,(x[9]-.19)/.06,x[6]/.02]; return np.array(r,float)
def plan(p,uv,Y):
    F=F0*np.exp(p[6]); d=np.array([(uv[0]-W/2)/F,-(uv[1]-H/2)/F,1.])@rot(p[3:6]); t=(Y-p[1])/d[1]; q=p[:3]+t*d; return np.array([q[0],q[2]])
def axe(y,z0): zt=z0+y*np.tan(np.radians(6.5))-np.sin(np.radians(2))*.75*A.c(y); return np.array([5.7339-.0630*y,zt-.217*A.c(y)]),zt
def tourne(P,O,d): a=np.radians(d); v=np.atleast_2d(P)-O; return np.c_[v[:,0]*np.cos(a)+v[:,1]*np.sin(a),-v[:,0]*np.sin(a)+v[:,1]*np.cos(a)]+O
if __name__=='__main__':
    best=None
    for yw in (-.1,0,.1):
        for pt in (0,.05,.1):
            f=np.array([-np.sin(yw)*np.cos(pt),-np.cos(yw)*np.cos(pt),-np.sin(pt)]); c=np.array([5.5,0,1.5])-75*f; q=least_squares(res,np.r_[c,yw,pt,0,0,.23,0,.19],x_scale=[1,5,1,.02,.02,.02,.01,.05,1,.05],max_nfev=300)
            if best is None or q.cost<best.cost: best=q
    x=best.x; p=x[:7]; print('cost %.2f'%best.cost,'camera arm %.2f Y %.1f z %.2f'%tuple(p[:3]),'yaw pitch roll deg',np.round(np.degrees(p[3:6]),2),'F ratio %.3f'%np.exp(p[6]),'wheel z %.3f %.3f'%(x[7],x[9])); print('residuals',np.round(res(x),1).tolist())
    np.save('H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/photos_videos/outils/n700el_cam.npy',x)
    T={'OUTER':(5.05,dict(fwd=[('nose',(2557,2107)),('joint at the gap',(2437,2105)),('rear edge low',(2438,2136)),('low edge mid',(2500,2128))],aft=[('front edge top',(2413,2107)),('front edge low',(2421,2141)),('rear low corner',(2310,2160)),('rear tip',(2288,2134)),('strip screw',(2336,2111))])),
       'MIDDLE':(2.85,dict(fwd=[('nose',(2463,2187)),('screw 1',(2421,2187)),('screw 2',(2378,2187)),('joint at the gap',(2335.5,2186)),('rear edge low',(2332,2221)),('low edge mid',(2380,2214))],aft=[('front edge top',(2309.5,2186.5)),('front edge low',(2315,2225)),('screw 1',(2298,2190)),('screw 2',(2259,2196)),('screw 3',(2190,2208)),('rear low corner',(2186,2245)),('rear tip',(2162,2215)),('joint at the tail = flap TE',(2174,2206))])),
       'ROOT':(.81,dict(fwd=[('screw 1',(2337,2257)),('screw 2',(2299,2257)),('joint at the gap',(2239,2257)),('rear edge low',(2238,2292)),('low edge mid',(2300,2286))],aft=[('front edge top',(2210.5,2262)),('front edge low',(2218,2295)),('rear low corner',(2084,2317)),('rear tip',(2059,2289)),('joint at the tail',(2075,2281))]))}
    for k,(y,d) in T.items():
        # height reference : joint line of the forward half on the lower skin just ahead of the gap = wing model lower skin
        O0,zt0=axe(y,0.); s=A.section(y,6.5,2.0,0.)[1]; o=np.argsort(s[0]); aj=plan(p,d['fwd'][[n for n,_ in d['fwd']].index('joint at the gap')][1],y+.05); zs=np.interp(aj[0],s[0][o],s[1][o]); dz=aj[1]-zs; O=np.array([O0[0],O0[1]+dz]); zt=zt0+dz; te=A.TE(y)
        print('%s |Y| %.2f  height offset of the wing on this picture %.3f  axis arm %.3f, %.3f m below TE level ; stowed TE arm %.3f'%(k,y,dz,O[0],zt-O[1],te))
        for n,uv in d['fwd']: q=plan(p,uv,y+.05); print('   FIXED  %-26s arm %.3f (a %.1f)  height above axis %.3f  z-zTE %.3f'%(n,q[0],43.25-q[0]/.0254,q[1]-O[1],q[1]-zt))
        for n,uv in d['aft']:
            q=plan(p,uv,y+.05); u=tourne(q,O,-10.)[0]; l=tourne(q,O,24.)[0]; print('   MOVING %-26s TO arm %.3f h %.3f | UP arm %.3f (a %.1f) h %.3f z-zTE %.3f | LDG arm %.3f h %.3f'%(n,q[0],q[1]-O[1],u[0],43.25-u[0]/.0254,u[1]-O[1],u[1]-zt,l[0],l[1]-O[1]))
        fe=[plan(p,uv,y+.05) for n,uv in d['aft'] if n.startswith('front edge')]; re=[plan(p,uv,y+.05) for n,uv in d['fwd'] if n in('joint at the gap','rear edge low')]; u=[tourne(q,O,-10.)[0] for q in fe]
        print('   gap TO top %.0f mm low %.0f mm ; turned back 10 deg : top %.0f mm low %.0f mm'%(1000*(fe[0][0]-re[0][0]),1000*(fe[1][0]-re[1][0]),1000*(u[0][0]-re[0][0]),1000*(u[1][0]-re[1][0])))
