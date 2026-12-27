from faisceau_b import *
v=np.load("faisceau_b.npy"); P,i=unpack(v); ca=cam(v[i:i+7],CA); cf=cam(v[i+7:i+14],CF+v[i+14:i+16])
i12=lambda q:((q[0]-400.45)/1.0259,(q[1]-61.45)/1.0259)
for x in (12.8,13.4,14.0):
    for a in (-58,-60,-62,-64,-66,-68):
        y=float(yv(x,a)); t=[ca.p((x,y-d,a))[0] for d in (0,1.5,2.56)]; f=[cf.p((x,y-d,a))[0] for d in (0,2.56)]; print(x,a,"image12",[tuple(round(float(k)) for k in i12(q)) for q in t]," vol",[tuple(round(float(k),1) for k in q) for q in f])
x,a,rx,ra=P["trou"]; print("trou",x,a,"image12",[round(float(k)) for k in i12(ca.p((x,float(yv(x,a)),a))[0])],"vol",np.round(cf.p((x,float(yv(x,a)),a))[0],1))
