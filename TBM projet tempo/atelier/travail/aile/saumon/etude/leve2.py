import sys; exec(open(sys.argv[2]+"/cam.py",encoding="utf-8").read()); exec(open(sys.argv[2]+"/surf.py",encoding="utf-8").read())
J=json.load(open(sys.argv[2]+"/n2pd_c.json")); cN=np.array(J["c"]); WN=J["W"]; pA=np.array(json.load(open(sys.argv[2]+"/air.json"))); cA=pA[:7]; kA=pA[7]; WA=(2560,1707)
def fl(X): X=np.asarray(X,float).reshape(-1,3); return X+np.stack([0*X[:,0],kA*(np.minimum(np.abs(X[:,0]),260)/250)**2,0*X[:,0]],1)
CAM=dict(N=(lambda X: proj(cN,X,WN),cN[3:6]),A=(lambda X: proj(cA,fl(X),WA),cA[3:6]))
qs=np.arange(228,262,.25); vs=np.linspace(-14,14,225); QG,VG=np.meshgrid(qs,vs,indexing="ij"); UV=np.stack([-QG.ravel(),VG.ravel()],1); P3_=BOUT.point(UV); N3=BOUT.normale(UV)
def leve(px,cam):
    f,C=CAM[cam]; I=f(P3_); vis_=((C-P3_)*N3).sum(1)>0; d=np.where(vis_,((I-px)**2).sum(1),1e18); k=int(d.argmin()); p=UV[k].copy()
    for _ in range(30):
        X=np.array([p,p+[.01,0],p+[0,.01]]); q=f(BOUT.point(X)); Jc=np.stack([(q[1]-q[0])/.01,(q[2]-q[0])/.01],1)
        try: dp=np.linalg.solve(Jc+1e-9*np.eye(2),px-q[0])
        except np.linalg.LinAlgError: break
        p=p+np.clip(dp,-.4,.4)
        if abs(dp).max()<1e-4: break
    return p,np.linalg.norm(f(BOUT.point(p[None]))[0]-px)
def table(nom,L,cam):
    print(nom,cam); out=[]
    for px in L:
        p,e=leve(np.array(px,float),cam); X=BOUT.point(p[None])[0]; out.append((-p[0],p[1])); print("  px %-16s q %.2f v %.2f | x %.2f y %.2f a %.2f | derriere BA %.2f %s"%(px,-p[0],p[1],*X,float(ba(-p[0]))-X[2],"" if e<1 else "ERR %.1f"%e))
    return np.array(out)
if __name__=="__main__":
    src=open(sys.argv[2]+"/leve.py",encoding="utf-8").read(); i=src.index("FEN=["); k=src.index('if __name__'); exec(src[i:k])
    table("joint interieur N2PD",JI,"N"); table("joint exterieur N2PD",JE,"N"); table("vis N2PD",VI,"N"); table("fenetre N2PD",FEN[::2],"N")
    AIR=dict(bord_ar=[(2226.5,1249.5),(2233.3,1238.3)],joint_int=[(2248.3,1245.8),(2244.5,1259),(2240.8,1273.3)],joint_ar=[(2248.3,1245.8),(2262,1248),(2276.7,1250),(2281.7,1240),(2306.7,1243.3),(2312.5,1250)],vis=[(2226.7,1259.5),(2245.5,1260),(2250.8,1248),(2277.5,1250.8),(2306.7,1245.5)],fenetre=[(2244.2,1275.8),(2246,1265),(2251.7,1260.8),(2265,1260.8),(2280,1260.8),(2286.7,1256.7),(2293.3,1252.5),(2300,1251.7),(2306.7,1254.2),(2310.8,1258.3)])
    for k_,L in AIR.items(): table(k_,L,"A")
    # rayon aerien du bout interieur du phare, a hauteur y 3.5
    R=Ro.from_rotvec(cA[:3]).as_matrix()
    for px in ((2255.3,1266),(2281.7,1266)):
        d=R.T@np.array([(px[0]-WA[0]/2)/math.exp(cA[6]),(px[1]-WA[1]/2)/math.exp(cA[6]),1.]); C=cA[3:6]
        for a in (-137,-138,-139): t=(a-C[2])/d[2]; X=C+t*d; print("rayon aerien",px,"a",a,"x %.2f y %.2f (y sans fleche %.2f)"%(X[0],X[1],X[1]-kA*(X[0]/250)**2))
