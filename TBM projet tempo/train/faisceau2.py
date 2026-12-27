# Ajustement commun : 7 images de la video + photo de face AOPA + photos de cote N961PG (droite) et F-HAHF (gauche).
import sys,math,json,numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Rot
src=open("faisceau.py",encoding="utf-8").read(); src=src[:src.index("v0=np.r_[")]; sys.argv=["faisceau.py",".","3.3"]; exec(src)
A0=json.load(open("faisceau.json")); vb=np.array(A0["v"]); NB=len(vb)
L3=lambda X,Y:(980+X*400/1172,1700+Y*400/1172); L4=lambda X,Y:(980+X*650/1172,1650+Y*650/1172)
NV={"aopa":dict(c0=(4043/2,6061/2),f=(9000,6000),pts=dict(RMd=((1641.3,3676.4),2),RMg=((2182.9,3666.2),2),RPc=((1926.5,3638.6),2),VSd=((1834.8,3455.3),3),VSg=((2188.1,3432.8),4),APg=((2157,4013),4),APd=((1774,4013),4),LLg=((2228,4712),4),LLd=((1616,4712),4),BOc=((1919.3,4629.6),4),PHc=((2167.6,2985),3))),
    "n961":dict(c0=(3000,2000),f=(5500,300),pts=dict(ULd=((4673.6,2488.5),.7),APd=((4749.1,2500.1),.7),LLd=((4697.1,2553.4),.7),VSd=((4665.9,2444.2),1),PAd=((4598.1,2462.9),1.5),WCd=((4701,2680),1))),
    "fhahf":dict(c0=(2621+330,1747.5-707),f=(7652,60),pts=dict(ULg=(L3(452,603),.7),APg=(L3(284,614),.7),LLg=(L3(404,738),.7),PAg=(L3(634,544),1),GAg=(L3(687,632),1.2),WCg=(L4(241,726),.7)))}
KN=list(NV); NN=10   # rotvec, t, f/1000, braquage, glissement, k phare
def pts2(P,d,c):
    """points de la jambe pour un braquage d et un glissement c (positif = jambe plus comprimee)"""
    q=pts(P,0.0); col=lambda p: ry(d,p)
    q["ULd"]=q["ULg"]*[-1,1,1]; q["LLd"]=q["LLg"]*[-1,1,1]; q["PAd"]=q["PAg"]*[1,1,1]
    U=(q["ULg"]+q["ULd"])/2; Lb=(q["LLg"]+q["LLd"])/2; K=(q["APg"]+q["APd"])/2; r1=np.hypot(*(K-U)[1:]); r2=np.hypot(*(K-Lb)[1:]); L=Lb+[0,c,0]
    D=(L-U)[1:]; D_=np.hypot(*D); a=(r1*r1-r2*r2+D_*D_)/(2*D_); h=math.sqrt(max(r1*r1-a*a,1e-6)); e=D/D_; n=np.array([-e[1],e[0]]); k=U[1:]+a*e+h*n*(1 if n[1]>0 else -1)
    dk=np.array([0,k[0]-K[1],k[1]-K[2]]); q["APg"]=q["APg"]+dk; q["APd"]=q["APd"]+dk
    for n_ in("LLg","LLd","BOc","CLa","AXg"): q[n_]=q[n_]+[0,c,0]
    q["WCg"]=np.array([P["xj"][0],P["AX"][1]+c,P["AX"][2]]); q["WCd"]=q["WCg"]*[-1,1,1]
    for n_ in("ULg","ULd","TRg","APg","APd","RPc","LLg","LLd","BOc","CLa","AXg","WCg","WCd"): q[n_]=col(q[n_])
    xl,yl,zl,rl,ti=P["PH"]; q["PHc"]=np.array([xl,yl,zl]); return q
def ry(d,p): c,s=math.cos(d),math.sin(d); return np.array([c*p[0]+s*p[2],p[1],-s*p[0]+c*p[2]])
def pj(w,c0,X): Y=Rot.from_rotvec(w[:3]).apply(np.atleast_2d(X))+w[3:6]; return Y[:,:2]/Y[:,2:]*w[6]*1000+np.array(c0)
def ecarts(v):
    P=deplie(v[:NB])[4]; D={}
    for i,k in enumerate(KN):
        w=v[NB+NN*i:NB+NN*(i+1)]; q=pts2(P,w[7],w[8])
        for n,(m,s) in NV[k]["pts"].items(): D[(k,n)]=(pj(w,NV[k]["c0"],q[n])[0]-np.array(m),s)
    return D
def res2(v):
    r=list(res(v[:NB])); D=ecarts(v)
    for (k,n),(e,s) in D.items(): r+=list(e/s)
    for i,k in enumerate(KN):
        w=v[NB+NN*i:NB+NN*(i+1)]; f,sf=NV[k]["f"]; r+=[(w[6]*1000-f)/sf,w[7]/.12,w[8]/1.0,w[9]]
    return np.array(r)
def init(k,D):
    c0=NV[k]["c0"]; P=deplie(vb)[4]; q=pts2(P,0,0); f=NV[k]["f"][0]; best=None
    base={"aopa":[(az,el) for az in(-12,0,12) for el in(-15,0,15)],"n961":[(az,el) for az in(-100,-80,-65) for el in(-5,5,15)],"fhahf":[(az,el) for az in(100,85,70) for el in(-5,5,15)]}[k]
    for az,el in base:
        a,e=math.radians(az),math.radians(el); dc=np.array([math.sin(a)*math.cos(e),math.sin(e),math.cos(a)*math.cos(e)]); cib=np.array([0,2.,2.]); pos=cib+dc*D
        z=-dc; x=np.cross(z,[0,1,0]); x/=np.linalg.norm(x); y=np.cross(z,x); M=np.array([x,y,z])
        m=np.mean([p for p,s in NV[k]["pts"].values()],0); d=(m-np.array(c0))/f; Rr=Rot.from_rotvec([d[1],-d[0],0]).inv().as_matrix()@M
        def g(w): 
            qq=pts2(P,w[7],w[8]); return np.concatenate([(pj(w,c0,qq[n])[0]-np.array(mm))/s for n,(mm,s) in NV[k]["pts"].items()]+[[(w[6]*1000-f)/NV[k]["f"][1],w[7]/.12,w[8]/1.0,w[9]]])
        try: s=least_squares(g,np.r_[Rot.from_matrix(Rr).as_rotvec(),-Rr@pos,f/1000,0,0,0],x_scale=[.1,.1,.1,3,3,D/5,1,.1,.5,1],loss="soft_l1",max_nfev=400)
        except Exception as ex: continue
        if best is None or s.cost<best.cost: best=s
    print("depart",k,round(best.cost,1)); return best.x
if __name__=="__main__":
    v0=np.r_[vb,init("aopa",60),init("n961",420),init("fhahf",700)]
    s=least_squares(res2,v0,loss="soft_l1",x_scale="jac",max_nfev=500); v=s.x; cams,f1,f2,delta,P=deplie(v[:NB])
    print("cout",round(s.cost,1),"f",round(f1),round(f2),"braquage video",round(math.degrees(delta),2))
    for n in noms: print("%-4s"%n,np.round(P[n],2),"  avant",np.round(deplie(vb)[4][n],2))
    for i,k in enumerate(KN):
        w=v[NB+NN*i:NB+NN*(i+1)]; print(k,"camera",np.round(-Rot.from_rotvec(w[:3]).inv().apply(w[3:6]),1),"f",round(w[6]*1000),"braquage %.1f glissement %.2f"%(math.degrees(w[7]),w[8])); print("    ",{n:tuple(float(z) for z in np.round(e,1)) for (kk,n),(e,sg) in ecarts(v).items() if kk==k})
    json.dump(dict(v=[float(z) for z in v],NB=NB),open("faisceau2.json","w"))
