"""N755JG (TBM 900, 1er mars 2017, volets atterrissage) : camera resolue sur le fuselage, points 3D pris sur F-HAHF (camera connue) ; puis axe de rotation des volets"""
import sys; sys.path.insert(0,"H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/cotes"); sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/src")
import numpy as np
from scipy.optimize import least_squares
from camera import Cam
C=Cam('fhahf554'); OUT="H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/cotes/"; W,H=4565,3043
try:
    import surface_fuselage as S
    def xp(y,a): return float(np.atleast_2d(S.flanc(np.atleast_1d(float(y)),np.atleast_1d(float(a)),1))[0,0])
    xp(9.,-170.)
except Exception as e: print('surface indisponible',repr(e)[:200]); xp=lambda y,a:25.
P=[('w1L',(1705.8,973),(2135.5,1780),'f'),('w1R',(1794.2,977),(2216.3,1783),'f'),('w1T',(1750,923.5),(2173,1733),'f'),('w1B',(1750,1024.5),(2178,1828.5),'f'),
('w2L',(1900,984),(2307.8,1791),'f'),('w2R',(1986.5,988),(2388.6,1796),'f'),('w2T',(1940,933),(2345,1743.5),'f'),('w2B',(1946,1034),(2350,1838.5),'f'),
('w3L',(2143.9,994),(2528.9,1803),'f'),('w3R',(2228.4,992),(2608.4,1806),'f'),('w3T',(2182,944.5),(2565,1756),'f'),('w3B',(2185,1045),(2570,1852.5),'f'),
('pilG',(1404.8,1032.4),(1874.8,1832.4),'f'),('pilB',(1422.4,1052.4),(1890.9,1851.5),'f'),('pilK',(1543.6,927),(1990.9,1734.8),'f'),('pilD',(1615.8,980.9),(2057.6,1790),'f'),
('der1',(3491.5,403.5),(3831.6,1214.1),0.),('der2',(3319.2,395.8),(3655.1,1206.3),1.),('der3',(3281.9,456.2),(3613.9,1269.4),2.),('der4',(3389.6,466.9),(3726.9,1280.4),1.5),
('stab1',(3539.1,910),(3776.5,1753.9),97.),('stab2',(3571.4,920),(3805.3,1766.1),97.),('stab3',(3570,900),(3805.3,1745.1),97.)]
def pt3(uv,x):
    if x=='f':
        X=25.
        for _ in range(12): q=C.sur_x([uv],X)[0]; X=xp(q[1],q[2])
        return C.sur_x([uv],X)[0]
    return C.sur_x([uv],x)[0]
X3=np.array([pt3(a,x) for n,a,b,x in P]); UV=np.array([b for n,a,b,x in P],float)
def rot(q):
    from numpy import cos,sin
    a,b,c=q; Rz=np.array([[cos(a),0,sin(a)],[0,1,0],[-sin(a),0,cos(a)]]); Rx=np.array([[1,0,0],[0,cos(b),-sin(b)],[0,sin(b),cos(b)]]); Rr=np.array([[cos(c),-sin(c),0],[sin(c),cos(c),0],[0,0,1]]); B=np.array([[0,0,-1.],[0,-1,0],[-1,0,0]]); return Rr@Rx@Rz@B   # base : camera a gauche (x+) regardant -x, nez (a+) a gauche image
def proj(p,X): d=(np.atleast_2d(X)-p[:3])@rot(p[3:6]).T; F=np.exp(p[6]); return np.c_[W/2+F*d[:,0]/d[:,2],H/2+F*d[:,1]/d[:,2]]
def rayon(p,uv): F=np.exp(p[6]); return p[:3],np.array([(uv[0]-W/2)/F,(uv[1]-H/2)/F,1.])@rot(p[3:6])
def surx(p,uv,X): C0,d=rayon(p,uv); return C0+d*(X-C0[0])/d[0]
def resoudre(sel=None):
    s_=np.ones(len(P),bool) if sel is None else sel; best=None
    for D in (1200,2500,5000):
        for az in (-.2,0,.2):
            for el in (-.1,0,.1):
                x0=np.r_[D*np.cos(az),D*np.sin(el),-190+D*np.sin(az),0,0,0,np.log(7.3*D)]; r0=lambda q:(proj(np.r_[x0[:3],q,x0[6]],X3[s_])-UV[s_]).ravel(); q=least_squares(r0,[az,el,0],loss='soft_l1',f_scale=50).x; x0[3:6]=q
                s=least_squares(lambda x:np.r_[((proj(x,X3[s_])-UV[s_])/1.0).ravel(),(x[6]-np.log(7.3*max(x[0],100)))/1.5],x0,x_scale=[100,50,100,.02,.02,.02,.05],loss='soft_l1',f_scale=2.,max_nfev=800)
                if best is None or s.cost<best.cost: best=s
    return best
if __name__=='__main__':
    print('x des hublots',np.round(X3[[0,3,8,12,14],0],2)); s=resoudre(); x=s.x; np.save(OUT+'jg_cam.npy',x); e=proj(x,X3)-UV
    print('cout %.2f'%s.cost,'cam',np.round(x[:3],1),'angles',np.round(np.degrees(x[3:6]),2),'f %.0f'%np.exp(x[6]))
    for (n,*_),q in zip(P,e): print('  %-6s %6.2f %6.2f'%(n,*q),end=''); 
    print()
