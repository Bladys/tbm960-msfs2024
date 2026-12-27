import numpy as np, sys
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Rot
def run(L,near,far,right,base,apexY,corners,v0,label,variants):
    near,far,right,base=[np.array(a,float) for a in (near,far,right,base)]
    n=len(near)
    def cam(p): return p[0],p[1],p[2],Rot.from_rotvec(p[3:6]).as_matrix(),p[6:9]
    def proj(P,p):
        f,cx,cy,R,t=cam(p); q=(R@P.T).T+t
        return np.c_[cx+f*q[:,0]/q[:,2], cy+f*q[:,1]/q[:,2]]
    def onY(u,p,y0):
        f,cx,cy,R,t=cam(p); C=-R.T@t; u=np.atleast_2d(np.array(u,float)); d=(R.T@np.c_[(u[:,0]-cx)/f,(u[:,1]-cy)/f,np.ones(len(u))].T).T
        s=(y0-C[1])/d[:,1]; P=C+s[:,None]*d; return P[:,[0,2]]
    out={}
    for name,kw in variants.items():
        def res(v):
            p=v[:9].copy()
            if 'fixpp' in kw: p[1:3]=kw['fixpp']
            if 'f' in kw: p[0]=kw['f']
            x,z,bx=v[9:9+n],v[9+n:9+2*n],v[9+2*n:9+2*n+len(base)]
            N=np.c_[-x,np.zeros(n),z]; F=np.c_[-x,np.full(n,L),z]; Rg=np.c_[x,np.zeros(n),z]
            r=[(proj(N,p)-near).ravel(),(proj(F,p)-far).ravel(),(proj(Rg,p)-right).ravel(),(proj(np.c_[bx,0*bx,0*bx],p)-base).ravel()]
            h=v[-1]; r.append((proj(np.array([[0,0,h]]),p)-np.array([apexY])).ravel()*[0.1,1])
            if 'H' in kw: r.append([(h-kw['H'])*5])
            if 'f' in kw: r.append([(v[0]-kw['f'])/100.])
            if 'fixpp' in kw: r.append((v[1:3]-np.array(kw['fixpp']))/100.)
            return np.concatenate(r)
        s=least_squares(res,v0,max_nfev=3000,x_scale='jac'); v=s.x; p=v[:9].copy()
        if 'fixpp' in kw: p[1:3]=kw['fixpp']
        if 'f' in kw: p[0]=kw['f']
        x,z=v[9:9+n],v[9+n:9+2*n]; ex=onY(corners,p,0); r=s.fun[:6*n]
        print(f"{label} {name:20s} rms {np.sqrt(np.mean(r**2)):.2f}px f {p[0]:.0f} pp {p[1]:.0f},{p[2]:.0f} W {ex[1,0]-ex[0,0]:.1f} (l {ex[0,0]:.1f} r {ex[1,0]:.1f}) H {v[-1]:.1f} W/H {(ex[1,0]-ex[0,0])/v[-1]:.3f} slope {np.degrees(np.arctan2(z[0]-z[-1],x[-1]-x[0])):.1f} recess {np.hypot(x[7]-x[6],z[7]-z[6]):.1f}")
        out[name]=(p,x,z,v)
    return out,onY
if __name__=='__main__':
    near=[(1747.5,751),(1737,778),(1726,815),(1714,843),(1705,876),(1695,905),(1684,943),(1639,1081),(1625,1123),(1614,1151),(1602.5,1187),(1592,1211),(1583,1250),(1573,1270)]
    far=[(414,478),(407,492),(407,511),(399,531),(397.5,549),(390.5,568),(392.5,591),(375,671),(369,695),(358,715),(361.5,729),(356,749),(353,771),(349,784)]
    right=[(1792.5,725),(1799,731),(1800,757),(1806,771),(1805,801),(1811,810),(1810,842),(1819,905),(1824,934),(1831,942),(1829,967),(1835,975),(1833,1000),(1836,1007)]
    base=[(1600,1300),(1650,1249),(1700,1196),(1750,1143),(1779,1112)]
    v30=np.load(sys.argv[1]); n=14
    # initial guess
    import itertools
    best=None
    p=v30[:9].copy()
    v0=np.concatenate([p,v30[9:9+2*n],np.linspace(-55,55,len(base)),[125.]])
    # refine the pose first with fixed section
    def cam(p): return p[0],p[1],p[2],Rot.from_rotvec(p[3:6]).as_matrix(),p[6:9]
    def proj(P,p):
        f,cx,cy,R,t=cam(p); q=(R@P.T).T+t
        return np.c_[cx+f*q[:,0]/q[:,2], cy+f*q[:,1]/q[:,2]]
    x,z=v30[9:9+n],v30[9+n:9+2*n]
    nn,ff,rr=[np.array(a,float) for a in (near,far,right)]
    def rp(q):
        pp=np.concatenate([[q[0],1000,1000],q[1:]])
        return np.concatenate([(proj(np.c_[-x,0*x,z],pp)-nn).ravel(),(proj(np.c_[-x,0*x+450,z],pp)-ff).ravel(),(proj(np.c_[x,0*x,z],pp)-rr).ravel()])
    s=least_squares(rp,np.concatenate([[2000],p[3:9]]),x_scale='jac',max_nfev=3000); print('pose init cost',s.cost,s.x[0])
    v0[:9]=np.concatenate([[s.x[0],1000,1000],s.x[1:]])
    out,onY=run(450.,near,far,right,base,(1784,696.),[(1564.5,1300),(1829,1045)],v0,'45cm',{'all free':{},'pp centre':dict(fixpp=(1000,1000)),'f2000 pp free':dict(f=2000),'f2100 pp centre':dict(f=2100,fixpp=(1000,1000)),'H130':dict(H=130),'pp centre H130':dict(fixpp=(1000,1000),H=130)})
    np.save(sys.argv[2],np.concatenate(out['pp centre'][:3]))
    for i,nm in enumerate("ABCDEFGHIJKLMN"): print(nm,[ (round(out[k][1][i],1),round(out[k][2][i],1)) for k in ('all free','pp centre','H130')])
