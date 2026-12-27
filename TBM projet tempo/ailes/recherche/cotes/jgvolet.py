import sys; sys.path.insert(0,"H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/cotes")
import numpy as np, aile_off as A
from jgcam import *
x=np.load(OUT+'jg_cam.npy')
def plan(q):   # H (x,y,a) -> bras m, z m (repere plan)
    b=(47.80-q[2])/39.8203
    for _ in range(4): z=(q[1]+.9306*b+58.68)/39.8203; b=(47.80-.9306*z-q[2])/39.8203
    return np.array([b,z])
def hf(uv,Y): return plan(C.sur_x([uv],Y/.0254)[0])
def jg(uv,Y): return plan(surx(x,uv,Y/.0254))
# repere local de l'aile a l'envergure Y : origine quart de corde theorique, axes corde (vers l'arriere) et normale
def cal(R0,R1):   # rotation + pivot optimaux : R1 = P + Rot(d)(R0-P)
    a=R0-R0.mean(0); b=R1-R1.mean(0); d=np.arctan2((a[:,0]*b[:,1]-a[:,1]*b[:,0]).sum(),(a*b).sum()); R=np.array([[np.cos(d),-np.sin(d)],[np.sin(d),np.cos(d)]]); t=R1.mean(0)-R@R0.mean(0); return d,np.linalg.solve(np.eye(2)-R,t),np.abs((R0@R.T+t)-R1).max()
if __name__=='__main__':
    print('controle : nacelle radar et winglet, F-HAHF / N755JG')
    for n,a,b,Y in (('radar nez',(1411,1240),(2217.8,1979),4.55),('radar bas joint',(1607,1318),(2350,2024),4.55),('radar haut joint',(1613,1181),(2352,1932),4.55),('winglet BA haut',(2336.5,918),(2885,1764),6.405),('winglet BF haut',(2456.5,928),(2952.5,1767),6.40)): print('  %-18s'%n,np.round(hf(a,Y),3),np.round(jg(b,Y),3),'diff',np.round(jg(b,Y)-hf(a,Y),3))
    T=dict(ext=(5.05,dict(fixe=((2100,1303),(2693.6,2008.1)),FB=((2103.5,1303.3),(2721.9,2020.6)),RB=((2227.1,1306.5),(2788.4,2068.4)),RT=((2249,1272),(2812.5,2053.5)))),
           mil=(2.84,dict(fixe=((1985.5,1349.5),(2502.6,2090.5)),FB=((1989.7,1349.9),(2537.2,2104)),RB=((2110.7,1350),(2615,2159.6)),RT=((2129.5,1315.8),(2643,2142)))),
           int=(.82,dict(fixe=((1918,1380),(2367.5,2179)),FB=((1921.5,1380.1),(2374,2180.6)),RB=((2027.9,1380),(2455.2,2237.9)))))
    for k,(Y,Q) in T.items():
        for dy in (-.05,0,.05):
            y=Y+dy; F0,F1=hf(Q['fixe'][0],y),jg(Q['fixe'][1],y); n=[m for m in Q if m!='fixe']; R0=np.array([hf(Q[m][0],y) for m in n]); R1=np.array([jg(Q[m][1],y) for m in n])
            for nom,dec in (('brut',np.zeros(2)),('recale sur partie fixe',F1-F0)):
                d,p,e=cal(R0,R1-dec); c=float(A.c(Y)); 
                if dy==0: print('%-4s %-24s |y| %.2f angle %.1f deg  pivot bras %.3f z %.3f (%.3fc) erreur max %.4f m ; fixe avant/apres'%(k,nom,y,np.degrees(d),*p,(p[0]-A.LE(Y))/c,e),np.round(F0,3),np.round(F1,3))
                elif nom!='brut': print('      y%+.2f : angle %.1f pivot %.3f %.3f'%(dy,np.degrees(d),*p))
            if dy==0: print('       points rentres',np.round(R0,3).tolist(),' sortis',np.round(R1,3).tolist())
