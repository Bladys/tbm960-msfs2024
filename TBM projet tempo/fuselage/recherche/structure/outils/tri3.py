import sys; sys.path.insert(0,sys.argv[1])
src=open(sys.argv[1]+"/tri2.py").read().split("paires=[")[0]; exec(src)
from camera import H
xa=np.array([3.0,5.9,6.6,7.15,8.05,9.0,9.82,10.3]); fa=np.array([.96,.96,.93,.90,.763,.55,.36,.25])
def Y(z,x): return H(z)*np.interp(x,xa,fa)/.96
print("== largeur du montant central (980)")
for n,pd,pg in (("bas",(2516.7,1069.7),(2522.7,1047.9)),("haut",(2327,944),(2348.5,934.8))):
    r=least_squares(lambda q:np.concatenate([A.proj((q[0],-q[2],q[1]))-np.array(pd),A.proj((q[0],q[2],q[1]))-np.array(pg)]),(3.8,1.3,.03)); print(n,"bras",round(r.x[0],3),"Z",round(r.x[1],3),"demi-largeur",round(r.x[2],3),"ecart",round(np.abs(r.fun).max(),2))
for nom in ("960b.pkl","960c.pkl"):
    c=charge2(nom); print("=====",nom)
    g=lambda q:np.concatenate([A.proj(q)-np.array((2527.3,1106.7)),(c.proj(q)-np.array((2083.9,1789.3)))*.45]); r=least_squares(g,(3.4,-.2,1.1)); print("RAM AIR (meme point) bras %.3f y %.3f Z %.3f"%tuple(r.x),"ecart",round(np.abs(r.fun).max(),1))
    def peau(p,x0=5.5,z0=.9):
        r=least_squares(lambda q:c.proj((q[0],Y(q[1],q[0]),q[1]))-np.array(p,float),[x0,z0]); return r.x
    for n,p in (("poignee pilote AV-bas",(2580,2044)),("poignee pilote AV-haut",(2586,2021)),("poignee pilote AR-haut",(2618,2019)),("poignee pilote AR-bas",(2610,2038)),("poignee cabine AV-bas",(2836,1994)),("poignee cabine AV-haut",(2846,1971)),("poignee cabine AR-haut",(2878,1962)),("poignee cabine AR-bas",(2869,1979)),("etiquette AV-bas",(2811,1892)),("etiquette AV-haut",(2817,1873)),("etiquette AR-haut",(2837,1870)),("etiquette AR-bas",(2833,1890)),("repere h1 bas",(2708.8,1916.2)),("repere h2 bas",(2789.7,1904.4)),("repere hublot porte bas",(2879.4,1887))):
        q=peau(p); print(f"   {n:28s} bras {q[0]:.3f} Z {q[1]:.3f}")
    # courbes : joint cadre de pare-brise / auvent et bord bas du verre
    def courbe(cd,cg,titre,x0,z0):
        cd,cg=np.array(cd,float),np.array(cg,float)
        ys=np.linspace(0,.62,63)
        def dist(poly,pts):
            out=[]
            for o in pts:
                a,b=poly[:-1],poly[1:]; ab=b-a; t=np.clip(((o-a)*ab).sum(1)/np.maximum((ab**2).sum(1),1e-9),0,1); out.append(np.min(np.hypot(*(a+ab*t[:,None]-o).T)))
            return np.array(out)
        def f(q):
            X=q[0]+q[1]*ys**2+q[2]*ys**4; Zz=q[3]+q[4]*ys**2+q[5]*ys**4
            pd=np.array([A.proj((X[i],-ys[i],Zz[i])) for i in range(len(ys))]); pd=np.vstack([np.array([A.proj((X[i],ys[i],Zz[i])) for i in range(20,0,-1)]),pd])
            pg=np.array([c.proj((X[i],ys[i],Zz[i])) for i in range(len(ys))]); pg=np.vstack([np.array([c.proj((X[i],-ys[i],Zz[i])) for i in range(62,0,-1)]),pg])
            return np.concatenate([dist(pd,cd),dist(pg,cg)*.45,[.02*q[2],.02*q[5]]])
        r=least_squares(f,(x0,1.,0,z0,-.3,0),loss="soft_l1",f_scale=2.); q=r.x
        print("  ",titre,"cout",round(r.cost,1)); print("     ",[(round(y,2),round(q[0]+q[1]*y**2+q[2]*y**4,3),round(q[3]+q[4]*y**2+q[5]*y**4,3)) for y in (0,.1,.2,.3,.4,.5,.55,.6)])
    courbe([(2560,1065),(2521,1084.8),(2484.8,1103),(2424,1142.4),(2363.6,1181.8),(2330,1210)],[(1960,1747),(2000,1752),(2050,1765),(2100,1778),(2150,1797),(2200,1820),(2241,1836),(2350,1893),(2400,1926),(2450,1962),(2466,1977)],"joint cadre/auvent",3.5,1.1)
    courbe([(2515,1069.7),(2439.4,1112),(2378.8,1148.5),(2327.3,1166.7)],[(2008,1729),(2055,1741),(2100,1757),(2150,1777),(2211,1799),(2250,1819),(2300,1847),(2350,1874),(2400,1902),(2450,1928),(2480,1941)],"bord bas du verre",3.6,1.15)
