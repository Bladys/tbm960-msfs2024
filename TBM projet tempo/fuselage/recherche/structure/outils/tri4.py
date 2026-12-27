import sys; sys.path.insert(0,sys.argv[1])
exec(open(sys.argv[1]+"/tri2.py").read().split("paires=[")[0])
from camera import H
xa=np.array([3.0,5.9,6.6,7.15,8.05,9.0,9.82,10.3]); fa=np.array([.96,.96,.93,.90,.763,.55,.36,.25])
def Y(z,x): return H(z)*np.interp(x,xa,fa)/.96
c=charge2("980g.pkl")
def peau(p,x0=5.,z0=.9): return least_squares(lambda q:c.proj((q[0],Y(q[1],q[0]),q[1]))-np.array(p,float),[x0,z0]).x
print("== peau gauche (N980DH)")
for n,p in (("poignee pilote AV-bas",(4054,1787)),("poignee pilote AV-haut",(4055,1780.5)),("poignee pilote AR-haut",(4076,1774.5)),("poignee pilote AR-bas",(4074,1781)),("etiquette AV-bas",(4202,1719)),("etiquette AV-haut",(4203,1710.5)),("etiquette AR-haut",(4219,1706)),("etiquette AR-bas",(4217,1714)),
 ("vitre lat haut AR",(4094,1686)),("vitre lat haut AV",(4085,1685)),("vitre lat bas AR",(4090,1738)),("vitre lat pointe AV",(4026.5,1772.5)),("joint AV bas (pointe V)",(3990,1790.5)),("joint AV mi",(3953,1757)),("trait toit AR cadre",(4051,1667)),
 ("repere h1 bas",(4127,1727)),("repere h2 bas",(4186,1712.5)),("repere hp bas",(4255,1690.5))):
    q=peau(p); print(f"   {n:28s} bras {q[0]:.3f} Z {q[1]:.3f}")
print("== triangulation avec la vue droite 980_3")
P=[("PB vitre coin int. bas",(2515,1069.7),(3885,1701)),("PB vitre coin int. haut",(2327,944),(3971,1630)),("PB vitre coin ext. haut",(2189.4,1027.3),(4046,1676)),("PB vitre coin ext. bas",(2298.5,1163.6),(3998.5,1760)),
("vitre lat. haut AR",(2075.8,1033.3),(4093,1685)),("vitre lat. haut AV",(2157.6,1037.9),(4085,1684.5)),("vitre lat. bas AR",(2069.7,1151.5),(4091,1738)),("vitre lat. pointe bas AV",(2242.4,1212.1),(4026.5,1772.5)),("joint AV pointe V",(2330,1210),(3990,1790.5))]
def tri(pd,pg,x0=(4,.4,1.2)):
    r=least_squares(lambda q:np.concatenate([A.proj((q[0],-q[1],q[2]))-np.array(pd,float),(c.proj((q[0],q[1],q[2]))-np.array(pg,float))*2.]),x0); return r.x,np.abs(r.fun).max()
for n,a,b in P:
    q,e=tri(a,b); print(f"   {n:28s} bras {q[0]:.3f} y {q[1]:.3f} Z {q[2]:.3f}  ecart {e:.1f}")
r=least_squares(lambda q:np.concatenate([A.proj(q)-np.array((2527.3,1106.7)),(c.proj(q)-np.array((3831.5,1697.5)))*2.]),(3.4,-.2,1.1)); print("   RAM AIR droite bras %.3f y %.3f Z %.3f"%tuple(r.x),"ecart",round(np.abs(r.fun).max(),1))
