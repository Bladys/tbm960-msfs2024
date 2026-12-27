import sys; exec(open(sys.argv[2]+"/cam.py",encoding="utf-8").read())
W=(1920,1280)
boud=np.array([(300,626.7),(257,681),(229.5,745.7),(235.7,772),(252,798),(276,819.5),(314,836)])
coinh=(412,539.5); 
# vis : image, (x,a,face) a priori
vis=[((323,622),(230.9,-134.2,"h")),((466.7,522),(230.9,-136.7,"h")),((335.7,835),(230.9,-134.2,"b")),((525,572.4),(234.5,-134.8,"h")),((537,836.7),(234.5,-134.8,"b")),((989,447.5),(239.4,-138.3,"h")),((1030,844),(239.4,-139.5,"b"))]
joint_i=np.array([(533,553),(466.7,598),(409.5,667),(394,738.6),(402,772),(433,805),(485.7,831)])      # joint interieur de la glace, q ~ 233.6
ph=np.array([(739,572.9),(827.6,561.4),(920,548),(759.5,786),(844.8,783.8),(937,775.7)])
nav=dict(vh=(1164.8,604),vb=(1167,683),onglet=(1436.5,639.6),t1h=(1337,609),t4h=(1393,611),t1=(1338.7,637),t4=(1393,637.8),t1b=(1338.7,662),t4b=(1393,663.5),p1h=(1197,589.6),p1b=(1200.9,695.7),s1h=(1236.5,587),s1b=(1240.9,694.8),s3h=(1296,609),s3b=(1298.7,664))
nb,nv,nj=len(boud),len(vis),len(joint_i); uv0=np.array([G.uv(x,a,f)[0] for _,(x,a,f) in vis])
def depaq(p):
    c=p[:7]; vb=p[7:7+nb]; k=7+nb; sv=p[k:k+2*nv].reshape(-1,2); k+=2*nv; vj=p[k:k+nj]; k+=nj; qj=p[k]; k+=1; P=p[k:k+6]; N=p[k+6:k+12]; return c,vb,sv,vj,qj,P,N
def poseP(P): 
    # face du phare : position centre, lacet (vers le fuselage), site, roulis
    l,s,r=P[3:]; n=np.array([-math.sin(l)*math.cos(s),math.sin(s),math.cos(l)*math.cos(s)]); x=np.cross([0,1,0],n); x/=np.linalg.norm(x); y=np.cross(n,x); R=np.stack([x*math.cos(r)+y*math.sin(r),-x*math.sin(r)+y*math.cos(r),n],1); return R,P[:3]
def poseN(P):
    # bloc nav : X local vers l'arriere, Z local = largeur vers le haut, hauteur vers l'exterieur ; rotations petites
    B=np.stack([[0,0,-1.0],[0,1.0,0],[1.0,0,0]],1); return Ro.from_rotvec(P[3:]).as_matrix()@B,P[:3]
Lp=phare_loc(VISP); cles=list(NAVP); Ln=np.array([NAVP[k] for k in cles]); In=np.array([nav[k] for k in cles])
def res(p,detail=False):
    c,vb,sv,vj,qj,P,N=depaq(p); r=[]; pj=lambda X: proj(c,X,W)
    r.append((pj(S.PEAU.point(np.stack([np.full(nb,-230.7),vb],1)))-boud).ravel()/3); r.append((pj(G.peau(230.7,-140.3,"h"))-np.array(coinh)).ravel()/8)
    r.append((pj(S.PEAU.point(sv))-np.array([v[0] for v in vis])).ravel()/3); r.append(((sv-uv0)/np.array([.5,.7])).ravel())
    r.append((pj(S.PEAU.point(np.stack([np.full(nj,-qj),vj],1)))-joint_i).ravel()/6); r.append([(qj-233.7)/.5])
    R,o=poseP(P); r.append((pj(Lp@R.T+o)-ph).ravel()/3); r.append([(P[3]-math.radians(7.5))/math.radians(3),(P[4]+math.radians(2.5))/math.radians(2),P[5]/math.radians(2)])
    R,o=poseN(N); r.append((pj(Ln@R.T+o)-In).ravel()/3); r.append(N[3:]/math.radians(10))
    r.append([(c[6]-7.6)/1.0])
    if detail: 
        for n,a in zip("boud coin vis prior joint qj phare angP nav angN f".split(),r): print("%6s"%n,np.round(np.asarray(a),2)[:40])
    return np.concatenate([np.asarray(a,float).ravel() for a in r])
best=None
for az in (25,40,55):
  for D in (30,60):
    for el in (0,8):
        ce=np.array([238.5,3.3,-138.5]); d=np.array([math.sin(math.radians(az))*math.cos(math.radians(el)),math.sin(math.radians(el)),math.cos(math.radians(az))*math.cos(math.radians(el))]); C=ce+D*d; f=1070/ (12/ D)
        p0=np.concatenate([regarde(C,ce),C,[math.log(f)],np.linspace(-3,6,nb),uv0.ravel(),np.linspace(-5,5,nj),[233.7],[237.6,3.2,-141,math.radians(7.5),math.radians(-2.5),0],[240.6,3.4,-141.5,0,0,0]])
        try: q=least_squares(res,p0,loss="soft_l1",max_nfev=300)
        except Exception as e: print(e); continue
        print(az,D,el,"cout %.1f"%q.cost)
        if best is None or q.cost<best.cost: best=q
p=best.x; c,vb,sv,vj,qj,P,N=depaq(p); res(p,True)
R=Ro.from_rotvec(c[:3]).as_matrix(); print("camera C",c[3:6],"f",math.exp(c[6]),"axe",R[2],"droite",R[0])
print("phare centre",P[:3],"lacet %.1f site %.1f roulis %.1f"%tuple(np.degrees(P[3:]))); Rp,o=poseP(P); print("bouts",(np.array([[-2.697,0,0],[2.697,0,0]])@Rp.T+o)); print("nav base avant",N[:3],"rot",np.degrees(N[3:])); Rn,o=poseN(N); print("nav onglet",Rn@np.array([3.8,0,2.33])+o)
print("vis (x,a)",np.c_[S.PEAU.point(sv)[:,[0,2]]]); print("qj",qj)
json.dump(dict(c=c.tolist(),W=W,P=P.tolist(),N=N.tolist()),open(sys.argv[2]+"/n2pd.json","w"))
