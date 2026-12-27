import sys; sys.path.insert(0,sys.argv[1])
exec(open(sys.argv[1]+"/tri2.py").read().split("paires=[")[0])
from camera import H
xa=np.array([3.0,5.9,6.6,7.15,8.05,9.0,9.82,10.3]); fa=np.array([.96,.96,.93,.90,.763,.55,.36,.25])
def Y(z,x): return H(z)*np.interp(x,xa,fa)/.96
c1=charge2("960b.pkl"); c3=charge2("960c.pkl"); c2=charge2("980g.pkl")
def peau(c,p,x0=3.6,z0=.6): return least_squares(lambda q:c.proj((q[0],Y(q[1],q[0]),q[1]))-np.array(p,float),[x0,z0]).x
print("N980DH, flanc gauche")
for n,p in (("fente sombre AV",(3861.5,1880.5)),("fente sombre AR",(3874,1877.5)),("marque 2",(3885,1891)),("marque 3 AV",(3911,1885)),("marque 3 AR",(3919,1881.5)),("fente oblique bas",(4027,1836)),("fente oblique haut",(4030,1830)),("point clair",(3896,1841)),("marque AV",(3823,1889)),("carenage point AV",(3978,1888)),("joint haut carenage a",(4000,1872)),("joint haut carenage b",(4050,1836)),("vis car 1",(4013,1867)),("vis car 2",(4034.5,1853)),("vis car 3",(4053,1847)),("vis car 4",(4070,1840.5)),("vis car 5",(4087,1835))):
    q=peau(c2,p); print(f"   {n:26s} bras {q[0]:.3f} Z {q[1]:.3f}")
