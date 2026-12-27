from faisceau_v import *
v=np.load("faisceau_v.npy"); P,i=unpack(v); CM={}
for n in NOMS: CM[n]=cam(v[i:i+7],PH[n]["c"]); i+=9
for n in NOMS:
    c=CM[n]; print(n,np.round(c.O,1),round(c.f),"ailes gauche/droite"); 
    for x,a,d in ((-12.2,-49,0),(-12.2,-49,1.2),(-10.5,-49.9,0),(-10.5,-49.9,1.2),(-9.2,-44.4,0),(-11,-44.4,0),(-9.2,-48.6,0),(-9.2,-48.6,1.2),(-7.7,-52.3,.7),(-12,-52.5,.5)): print("  x %.1f a %.1f d %.1f"%(x,a,d),np.round(c.p((x,float(yv(x,a))-d,a))[0],1))
