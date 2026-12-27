import sys; sys.path.insert(0,"H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/cotes")
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    from jgvolet import *
rng=np.random.default_rng(3)
T=dict(ext=(5.05,dict(fixe=((2100,1303),(2693.6,2008.1)),FB=((2103.5,1303.3),(2721.9,2020.6)),RB=((2227.1,1306.5),(2788.4,2068.4)),RT=((2249,1272),(2812.5,2053.5)))),
       mil=(2.84,dict(fixe=((1985.5,1349.5),(2502.6,2090.5)),FB=((1989.7,1349.9),(2537.2,2104)),RB=((2110.7,1350),(2615,2159.6)),RT=((2129.5,1315.8),(2643,2142)))),
       int=(.82,dict(fixe=((1918,1380),None),FB=((1921.5,1380.1),(2374,2180.6)),RB=((2027.9,1380),(2455.2,2237.9)))))
def pivot(R0,R1,d): c,s=np.cos(d),np.sin(d); R=np.array([[c,-s],[s,c]]); return np.linalg.solve(np.eye(2)-R,R1.mean(0)-R@R0.mean(0))
def un(k,bruit=0.,imp=None,dint=(.022,.012)):
    Y,Q=T[k]; b=lambda uv:np.array(uv,float)+rng.normal(0,bruit,2) if bruit else np.array(uv,float)
    F0=hf(b(Q['fixe'][0]),Y); dec=(jg(b(Q['fixe'][1]),Y)-F0) if Q['fixe'][1] else np.array(dint)+(rng.normal(0,.012,2) if bruit else 0)
    n=[m for m in Q if m!='fixe']; R0=np.array([hf(b(Q[m][0]),Y) for m in n]); R1=np.array([jg(b(Q[m][1]),Y) for m in n])-dec
    d,p,e=cal(R0,R1); 
    if imp is not None: p=pivot(R0,R1,-np.radians(imp))
    return np.degrees(d),p-F0,F0,dec
for k in T:
    for imp in (None,34.):
        d,p,F0,dec=un(k,0,imp); S=np.array([np.r_[un(k,1.3,imp)[0],un(k,1.3,imp)[1]] for _ in range(300)])
        print('%s %-10s angle %.1f+-%.1f ; axe par rapport au coin bas arriere du carenage fixe : %+.3f+-%.3f m (arriere +), %+.3f+-%.3f m ; coin fixe bras %.3f z %.3f ; deplacement aile en vol %s'%(k,'libre' if imp is None else '34 impose',d,S[:,0].std(),p[0],S[:,1].std(),p[1],S[:,2].std(),*F0,np.round(dec,3)))
