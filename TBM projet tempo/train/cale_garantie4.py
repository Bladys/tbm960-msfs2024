exec(open("cale_garantie.py").read().split("best=None")[0])
def proj(p,X):
    R=Rot.from_rotvec(p[:3]).as_matrix(); Y=(R@np.asarray(X,float).T).T+p[3:6]; r=Y[...,:2]/Y[...,2:3]; q=(r**2).sum(-1,keepdims=True); return np.array([p[9],p[10]])+p[6]*r*(1+p[11]*q)
AV=[((-6.0,-24,-45.4),(139,89.5),2),((5.85,-24,-45.3),(265,91.5),2),((6.5,-25.15,-88.1),(290,229.5),3),((10.8,-24.45,-62.8),(325,178),1.5),((-10.8,-24.45,-62.8),(160,177),3),((7.35,-24.2,-49.2),(288,118),2),((11.35,-23.9,-48.4),(329,112),2),((7.75,-24.5,-56),(296,150),3),
    ((-5.23,-23.89,-40.53),(118,48),1.5),((-5.23,-23.87,-39.7),(112,39),1.5),((4.7,-23.87,-39.7),(240,38),1.5),((4.7,-23.89,-40.5),(243,47),1.5),((-10.9,-23.83,-44.7),(81,84),3),((-11.9,-23.86,-48.9),(90,104),4),((12.77,-23.59,-44.96),(348,93),4),((13.23,-23.73,-51.34),(348,131),4)]
XA=np.array([K.h(*a[0]) for a in AV]); MA=np.array([a[1] for a in AV]); WA=np.array([a[2] for a in AV])
def res(p):
    O=pts(p[7],p[8]); P=proj(p,np.array([o[0] for o in O])); r=(P-np.array([o[1] for o in O]))/np.array([o[2] for o in O])[:,None]; r2=(proj(p,XA)-MA)/WA[:,None]/1.6; return np.r_[r.ravel(),r2.ravel(),p[7]/2,p[8]/8,(p[9]-343)/120,(p[10]-220)/120,p[11]/.0002]
best=None
for az in (0,15,30):
    for el in (0,20):
        B=np.array([[1,0,0],[0,-1,0],[0,0,-1.]]); R0=B@Rot.from_euler("yx",[az,el],degrees=True).as_matrix()
        for d,f in ((30,300),(45,450),(70,700)):
            p0=np.r_[Rot.from_matrix(R0).as_rotvec(),-10,10,d,f,-1,0,343,220,0]; s=least_squares(res,p0,loss="soft_l1",x_scale=np.r_[.1,.1,.1,5,5,10,100,1,5,50,50,.1],max_nfev=800)
            if best is None or s.cost<best.cost: best=s
p=best.x; print("cout",best.cost,"f %.1f  compression %.2f  braquage %.1f  centre %.0f %.0f k1 %.3f"%tuple(p[6:12])); R=Rot.from_rotvec(p[:3]).as_matrix(); C=-R.T@p[3:6]; print("camera dans H",np.round(K.t(*C),1))
O=pts(p[7],p[8]); P=proj(p,np.array([o[0] for o in O]))
for (X,m,w),q in zip(O,P): print(np.round(X,2),"mesure",m,"ecart",np.round(q-np.array(m),1))
for a,q in zip(AV,proj(p,XA)): print("avion",a[0],a[1],"ecart",np.round(q-np.array(a[1]),1))
T=K.H2T; RH=R@T[:3,:3]; tH=R@T[:3,3]+p[3:6]; json.dump(dict(R=RH.tolist(),t=tH.tolist(),f=float(p[6]),c=[float(p[9]),float(p[10])],k1=float(p[11]),taille=[686,440],compression=float(p[7]),braquage=float(p[8])),open("cam_garantie0.json","w"))
def rayon(m,plan):
    # intersection du rayon du pixel m avec un plan (point, normale) dans H, sans distorsion inverse exacte : quelques iterations
    m=np.array(m,float); r=(m-p[9:11])/p[6]; x=r.copy()
    for _ in range(20): x=r/(1+p[11]*(x@x))
    D=RH.T@np.r_[x,1]; O_=-RH.T@tH; P0,n=map(np.array,plan); return O_+D*((P0-O_)@n)/(D@n)
if __name__=="__main__":
    print("bas av porte D",np.round(rayon((135.5,145),((0,0,-44.9),(0,0,1.))),2),"haut",np.round(rayon((138,91),((0,0,-44.9),(0,0,1.))),2)); print("bas av porte G",np.round(rayon((258,141),((0,0,-44.9),(0,0,1.))),2),"haut",np.round(rayon((264,99),((0,0,-44.9),(0,0,1.))),2))
    print("bas ar porte G",np.round(rayon((307.5,254),((0,0,-88),(0,0,1.))),2),np.round(rayon((296.5,241),((0,0,-88),(0,0,1.))),2),"haut ar",np.round(rayon((300,222),((0,0,-88),(0,0,1.))),2))
    print("--- soute")
    for n,m in [("bord ar milieu",(265,230)),("bord ar gauche image",(242,230)),("ligne 1",(265,163)),("ligne 2",(262,206)),("trou du tube",(247,222)),("tube haut",(237,200)),("coin noir",(240,135)),("tige noire bout",(253,145)),("debut tige",(242,137))]:
        print("%-22s"%n,"plan y -25.15:",np.round(rayon(m,((0,-25.15,0),(0,1.,0))),2)," plan a -88.5:",np.round(rayon(m,((0,0,-88.5),(0,0,1.))),2)," a -74.5:",np.round(rayon(m,((0,0,-74.5),(0,0,1.))),2)," y -14:",np.round(rayon(m,((0,-14,0),(0,1.,0))),2)," y -8:",np.round(rayon(m,((0,-8,0),(0,1.,0))),2))
    print("--- corps, points du plan x=0 et du cote"); 
    A=lambda m,P0,n: np.round(K.h(*rayon(m,(K.t(*P0),K.dt(*n)))),2)
    for n,m,P0,nn in [("oreille G bord ext haut",(229,122),(0,0,3.0),(0,0,1)),("oreille G bord int",(216,127),(0,0,3.0),(0,0,1)),("oreille G boulon",(221,122.5),(0,0,4.0),(0,0,1)),("trou axe G",(228.5,130),(0,0,3.0),(0,0,1)),("oreille D int haut",(196,123),(0,0,3.0),(0,0,1)),("oreille D ext haut",(181,120),(0,0,3.0),(0,0,1)),("oreille D bas",(184,145),(0,0,2.5),(0,0,1)),("corps D bord",(192,163),(0,0,0),(0,0,1)),("corps G bord",(233.5,163),(0,0,0),(0,0,1)),("corps G bord haut",(238,130),(0,0,0),(0,0,1)),
        ("ame G haut",(264.5,98.5),(0,0,1.5),(0,0,1)),("ame G bas",(240,124),(0,0,1.0),(0,0,1)),("ame D haut",(176,100),(0,0,1.5),(0,0,1)),("ame D bas",(192,117),(0,0,1.0),(0,0,1)),("nervure haut",(205,156),(0,0,2.8),(0,0,1)),("nervure bas",(203,173),(0,0,2.9),(0,0,1)),("nervure 2 haut",(213,159),(0,0,2.5),(0,0,1)),("nervure 2 bas",(211,170),(0,0,2.5),(0,0,1)),("evasement G",(231.5,182),(0,0,0),(0,0,1)),("evasement D",(187,180),(0,0,0),(0,0,1)),("facette G",(237,190),(0,0,0),(0,0,1))]: print("%-24s"%n,A(m,P0,nn))
