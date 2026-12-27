import sys; exec(open(sys.argv[2]+"/cam.py",encoding="utf-8").read())
J=json.load(open(sys.argv[2]+"/n2pd.json")); c=np.array(J["c"]); W=J["W"]
R=Ro.from_rotvec(c[:3]).as_matrix(); C=c[3:6]
qs=np.arange(228,262,.25); vs=np.linspace(-14,14,225); QG,VG=np.meshgrid(qs,vs,indexing="ij"); UV=np.stack([-QG.ravel(),VG.ravel()],1); P3_=S.PEAU.point(UV); N3=S.PEAU.normale(UV); I=proj(c,P3_,W); vis_=((C-P3_)*N3).sum(1)>0
def leve(px):
    d=np.where(vis_,((I-px)**2).sum(1),1e18); k=int(d.argmin()); p=UV[k].copy()
    for _ in range(25):
        X=np.array([p,p+[.01,0],p+[0,.01]]); q=proj(c,S.PEAU.point(X),W); Jc=np.stack([(q[1]-q[0])/.01,(q[2]-q[0])/.01],1); 
        try: dp=np.linalg.solve(Jc+1e-9*np.eye(2),px-q[0])
        except np.linalg.LinAlgError: break
        p=p+np.clip(dp,-.5,.5)
        if abs(dp).max()<1e-4: break
    e=np.linalg.norm(proj(c,S.PEAU.point(p[None]),W)[0]-px); return p,e
def table(nom,L):
    print(nom)
    for px in L:
        p,e=leve(np.array(px,float)); X=S.PEAU.point(p[None])[0]; tt=np.linspace(-.6,.6,241); amax=S.brut(-p[0],tt)[:,2].max(); print("  px %s q %.2f v %.2f  x %.2f y %.2f a %.2f  derriere BA %.2f  err %.1f"%(px,-p[0],p[1],*X,amax-X[2],e))
FEN=[(440.5,738.6),(447.6,700.5),(471.4,657.6),(504.8,612.4),(554.8,571.9),(614,548),(676,529),(747.6,513.8),(819,508.6),(904.8,507.6),(985.7,506.7),(1047.6,498),(1067,492.6),(1123.5,473),(1184,461),(1227.8,460),(1293,468.7),(1358,486),(1423.5,512),(1475.7,544.8),(1506,584),(1510.4,607.8),(1497,653.5),(1458,701),(1401.7,744.8),(1314.8,788),(1249.6,810),(1184,822),(1123.5,823),(1054,818.7),(1019,818.6),(938,820.5),(842.9,826.7),(771,836),(676,839.5),(609.5,838.6),(542.9,829),(495,807.6),(457,772)]
JI=[(612,500.5),(533,553),(466.7,598),(409.5,667),(394,738.6),(402,772),(433,805),(485.7,831)]
JE=[(1541,462),(1593,492.6),(1627.8,531.7),(1645,584),(1638.7,623),(1614.8,675),(1571,727),(1506,777),(1401.7,823),(1314.8,847)]
VI=[(323,622),(466.7,522),(335.7,835),(485.7,864.8),(525,572.4),(537,836.7),(989,447.5),(1472.6,460),(1475.6,764),(1030,844),(1243,849),(710.5,857.6)]
if __name__=="__main__":
    table("fenetre",FEN); table("joint interieur",JI); table("joint exterieur",JE); table("vis",VI)
