from faisceau_b import *
import faisceau_v as V
v=np.load("faisceau_b.npy"); P,i=unpack(v); ca=cam(v[i:i+7],CA); cf=cam(v[i+7:i+14],CF+v[i+14:i+16])
i12=lambda q:np.array(((q[0]-400.45)/1.0259,(q[1]-61.45)/1.0259))
def res(p,b,t): x,a,d=p; y=float(yv(x,a)); return np.r_[i12(ca.p((x,y,a))[0])-b,i12(ca.p((x,y-d,a))[0])-t]
for n,b,t in (("noir",(817,445),(829,539)),("blanc",(840,456),(848,531)),("buse",(783,522),(788,574)),("buse+tige",(783,522),(789,620))):
    s=least_squares(res,(13.8,-62,2.0),args=(np.array(b),np.array(t))); x,a,d=s.x; y=float(yv(x,a)); print(n,np.round(s.x,2),"reste",np.round(s.fun,1)," vol",np.round(cf.p((x,y,a))[0],1),np.round(cf.p((x,y-d,a))[0],1))
w=np.load("faisceau_v.npy"); Q,j=V.unpack(w)
for n in V.NOMS:
    c=V.cam(w[j:j+7],V.PH[n]["c"]); j+=9
    if n=="GU":
        for x,a,d in ((13.9,-62.3,0),(13.9,-62.3,2.),(14.3,-68.3,0),(14.3,-68.3,2.4),(12.3,-57,.5),(12.4,-61.7,.5)): print(n,x,a,d,np.round(c.p((x,float(yv(x,a))-d,a))[0],1))
