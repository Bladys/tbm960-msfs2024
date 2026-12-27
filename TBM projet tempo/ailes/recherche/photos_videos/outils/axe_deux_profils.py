"""Rotation centre of the flap fairings from two side views : N700EL (take-off, 10 deg) and N883CA (landing, 34 deg). Everything is taken relative to the rear edge of the FIXED fairing half,
 so that the camera offsets cancel. Unknown at each station : centre (arm , depth under the stowed trailing edge). Monte Carlo on the readings."""
import sys; sys.dont_write_bytecode=True
O_='H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/photos_videos/outils/'; sys.path.insert(0,O_)
import numpy as np, n700el as N, n883ca as L
from scipy.optimize import least_squares
A=N.A; pT=np.load(O_+'n700el_cam.npy')[:7]
proj,res,planL=L.mk(40680.)
best=None
for yw in (np.pi-.15,np.pi):
    f=np.array([-np.sin(yw),-np.cos(yw),0]); c=np.array([5.5,0,1.5])-40680/255*f; q=least_squares(res,np.r_[c,yw,.01,0,0,.23,.19,0],x_scale=[1,5,1,.02,.02,.02,.01,.05,.05,.01],max_nfev=400)
    if best is None or q.cost<best.cost: best=q
pL=best.x[:7]
# readings (px) : fixed rear edge (top, low) ; moving : front low, rear low, rear tip (+ screw 3 for the middle one)
RT={'OUTER':(5.05,[(2437,2105),(2438,2136)],[(2421,2141),(2310,2160),(2288,2134)]),'MIDDLE':(2.85,[(2335.5,2186),(2332,2221)],[(2315,2225),(2186,2245),(2162,2215),(2190,2208)]),'ROOT':(.81,[(2239,2257),(2238,2292)],[(2218,2295),(2084,2317),(2059,2289)])}
RL={'OUTER':([(1278.6,1342.2),(1278.3,1364.1)],[(1302.9,1371.7),(1362.3,1413.6),(1385.5,1402.5)]),'MIDDLE':([(1403.4,1411.2),(1403.8,1434.)],[(1436.5,1443.5),(1509.5,1491.6),(1532.7,1480.8),(1514.9,1468.9)]),'ROOT':(None,[(1558.3,1509.5),(1636.7,1560.6),(1659.4,1542.3)])}
rng=np.random.default_rng(3); al=np.radians(24.); R=np.array([[np.cos(al),np.sin(al)],[-np.sin(al),np.cos(al)]])
def rel(pt,pl,sT,sL,ang=None):
    out={}; dz={}
    off=[]
    for k,(y,fT,mT) in RT.items():
        J=lambda p: np.array(p)+rng.normal(0,sT,2); K=lambda p: np.array(p)+rng.normal(0,sL,2)
        s=A.section(y,6.5,2.0,0.)[1]; o=np.argsort(s[0]); O0,zt0=N.axe(y,0.)
        fT_=[N.plan(pt,J(u),y+.05) for u in fT]; aT=np.mean([q[0] for q in fT_]); zT=fT_[0][1]-np.interp(fT_[0][0],s[0][o],s[1][o])
        fL,mL=RL[k]
        if fL is not None:
            fL_=[planL(pl,K(u),-y) for u in fL]; aL=np.mean([q[0] for q in fL_]); zL=fL_[0][1]-np.interp(fL_[0][0],s[0][o],s[1][o]); off.append((aT-aL,zL))
        else: aL=aT-np.mean([q[0] for q in off]); zL=np.mean([q[1] for q in off])
        PT=np.array([N.plan(pt,J(u),y+.05)-[aT,zt0+zT] for u in mT]); PL=np.array([planL(pl,K(u),-y)-[aL,zt0+zL] for u in mL])
        a=al
        if ang: # best angle from the point pairs
            v=PT-PT.mean(0); w=PL-PL.mean(0); a=np.arctan2(-(v[:,0]*w[:,1]-v[:,1]*w[:,0]).sum(),(v*w).sum())
        Ra=np.array([[np.cos(a),np.sin(a)],[-np.sin(a),np.cos(a)]]); d=(PL-PT@Ra.T).mean(0); C=np.linalg.solve(np.eye(2)-Ra,d); r=PL-(C+(PT-C)@Ra.T)
        out[k]=(C[0],-C[1],np.degrees(a),np.sqrt((r**2).sum(1).mean()),aT,aL)
    return out
for ang in (None,1):
    o=rel(pT,pL,0,0,ang); M={k:[] for k in o}
    for i in range(400):
        for k,v in rel(pT,pL,1.2,.8,ang).items(): M[k].append(v)
    print('angle', 'free' if ang else 'fixed 24 deg between the two pictures')
    for k,v in o.items():
        m=np.array(M[k]); y=RT[k][0]; com=(5.7339-.0630*y,.217*A.c(y)+0.); ref={'OUTER':5.421,'MIDDLE':5.548,'ROOT':5.690}[k]
        print('  %-7s |Y| %.2f centre : %.3f m aft of the fixed rear edge (+-%.3f) , %.3f m below the stowed TE level (+-%.3f) , angle %.1f (+-%.1f) , rms %.1f mm , fixed rear edge arm %.3f / %.3f -> centre arm %.3f (a %.1f) ; common axis arm %.3f depth %.3f'%(k,y,v[0],m[:,0].std(),v[1],m[:,1].std(),v[2],m[:,2].std(),1000*v[3],v[4],v[5],ref+v[0],43.25-(ref+v[0])/.0254,com[0],com[1]))
