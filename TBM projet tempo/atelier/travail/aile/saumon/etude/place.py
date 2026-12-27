import sys; exec(open(sys.argv[2]+"/cam.py",encoding="utf-8").read())
J=json.load(open(sys.argv[2]+"/n2pd.json")); c=np.array(J["c"]); W=J["W"]; P=np.array(J["P"]); N=np.array(J["N"]); C=c[3:6]
def prof(X):
    uvp=S.plat(X); Y=S.PEAU.point(uvp); n=S.PEAU.normale(uvp); return ((np.asarray(X,float)-Y)*n).sum(1)      # <0 : sous la peau
def Rphare(l,s,r=0):
    n=np.array([-math.sin(l)*math.cos(s),math.sin(s),math.cos(l)*math.cos(s)]); x=np.cross([0,1,0],n); x/=np.linalg.norm(x); y=np.cross(n,x); return np.stack([x*math.cos(r)+y*math.sin(r),-x*math.sin(r)+y*math.cos(r),n],1)
L,H,D=137*MM/2,82.5*MM/2,55.6*MM; coinsP=np.array([(sx*L,sy*H,z) for sx in (-1,1) for sy in (-1,1) for z in (0,-D)]+[(0,sy*H,z) for sy in (-1,1) for z in (0,-D)])
for lac in (4,5.5,7.5):
    R=Rphare(math.radians(lac),math.radians(-2.5)); 
    for t in (-1,-.5,0,.5,1,1.5):
        o=P[:3]+t*(C-P[:3])/np.linalg.norm(C-P[:3]); best=None
        for dy in np.arange(-.6,.61,.1):
            d=prof(coinsP@R.T+o+[0,dy,0]); m=d.max(); 
            if best is None or m<best[0]: best=(m,dy)
        print("phare lacet %.1f t %.1f centre"%(lac,t),o,"marge %.2f a dy %.2f"%best)
Bn=np.stack([[0,0,-1.0],[0,1.0,0],[1.0,0,0]],1)
an=np.linspace(-90,90,9); pts=[(.885-.885*math.cos(math.radians(a)),.885*math.sin(math.radians(a)),h) for a in an for h in (0,.43)]+[inc(s,z) for s,z in ((.05,.82),(.05,-.82),(1.0,.82),(1.0,-.82),(1.69,.5),(1.69,-.5))]+[(3.63,z,1.9) for z in (.54,-.54)]+[(1.45,z,1.9) for z in (.54,-.54)]+[(x,z,2.33) for x in (3.82,3.97) for z in (.5,-.5)]+[(3.26,z,.38) for z in (.88,-.88)]
pts=np.array(pts)
for yaw in (0,-5,-10):
    R=Ro.from_euler("y",yaw,degrees=True).as_matrix()@Bn
    for t in (0,-1,-1.5,-2,-2.5,-3):
        o=N[:3]+t*(C-N[:3])/np.linalg.norm(C-N[:3]); best=None
        for dy in np.arange(-.8,.81,.1):
            d=prof(pts@R.T+o+[0,dy,0]); m=d.max()
            if best is None or m<best[0]: best=(m,dy,int(d.argmax()))
        print("nav yaw %d t %.1f base avant"%(yaw,t),o,"marge %.2f dy %.2f point %d"%best, pts[best[2]])
