# Photo de face (AOPA) et photo en vol : ouies, trous, joints ; les levres arriere sont tenues par les quatre vues de cote
from grilles import *
from faisceau_v import look,cam,joint
T12=lambda x,y:(400.45+1.0259*x,61.45+1.0259*y); T11=lambda x,y:(-459.84+1.0265*x,61.25+1.0265*y)
z6=lambda X,Y:T12(500+X*.24211,180+Y*.24211); z7=lambda X,Y:T12(500+X*.24211,420+Y*.24211); z8=lambda X,Y:T11(60+X*.29474,130+Y*.29474); z9=lambda X,Y:T11(200+X*.24211,280+Y*.24211)
A=[] # (genre, args, (u,v), sigma)
def ou(c,k,**q): 
    for n,m in q.items(): A.append((n,(c,k),m,2.0))
ou(1,0,Fi=z6(380,440),Fo=z6(1500,232),Ri=z6(390,708),Ro=z6(1372,547)); ou(1,1,Fi=z6(285,772),Fo=z6(1330,590),Ri=z6(290,1055),Ro=z6(1178,925)); ou(1,2,Fi=z7(180,78),Fo=z6(1150,935),Ri=z7(195,365),Ro=z7(1030,240))
ou(-1,0,Fi=z9(1185,148),Fo=z9(130,62),Ri=z9(1235,405),Ro=z9(300,300)); ou(-1,1,Fi=z9(1400,465),Fo=z9(385,335),Ro=z9(590,655)); ou(-1,2,Fo=z9(680,660),Ro=z9(845,935))
CG=[z7(*p) for p in ((212,565),(260,505),(400,440),(600,385),(800,345),(950,330),(1040,335),(1078,352),(1060,375),(1000,405),(850,470),(700,525),(550,565),(400,590),(280,588),(225,578))]
CD=[z9(*p) for p in ((905,1050),(950,1033),(1050,1030),(1300,1060),(1550,1115),(1000,1100),(1200,1180),(1400,1225),(1585,1250))]
JG=[z6(1895,80),z6(1700,440),z6(1500,790),z6(1310,1080),z7(1250,215),z7(1100,430),z7(1045,560)]; JD=[z9(0,215),z9(300,520),z9(545,800),z9(800,1030),z9(1010,1275)]
TG=[z7(1045,570),z7(640,690),z7(130,750)]; TD=[z9(1010,1278),z9(1250,1330),z9(1600,1355)]
CO=[((-1),(65,262)),(1,(937,235))]
Fv=[]
for k,(p1,p2,p3,p4) in enumerate([((1083,757),(1088,765),(1055,762),(1062,769)),((1100,763),(1107,773),(1073,770),(1080,778)),((1118,771),(1124,780),(1092,777),(1100,785))]): Fv+=[("Fo",(1,k),p1,2.),("Ro",(1,k),p2,2.),("Fi",(1,k),p3,2.),("Ri",(1,k),p4,2.)]
P0=dict(fo=[-50.,-54.6,-59.2],fi=[-49.3,-54.,-58.6],ro=[-52.6,-57.2,-61.8],ri=[-51.95,-56.7,-61.4],xo=[11.9,12.1,12.3],xi=[7.4,7.5,7.6],hi=[.7],ho=[.7],trou=[10.6,-68.5,2.3,2.3],jl=[13.0,-.04,0.],jr=[-74.4,-74.0],jf=[-38.0,-37.8],at=[-74.5])
SG=dict(fo=[9]*3,fi=[9]*3,ro=[.25]*3,ri=[.3]*3,xo=[9]*3,xi=[9]*3,hi=[.5],ho=[.5],trou=[9,9,3,3],jl=[9,.3,.02],jr=[.35,.35],jf=[.35,.35],at=[9]); KEYS=list(P0)
def pack(P): return np.concatenate([np.asarray(P[k],float) for k in KEYS])
def unpack(v):
    o={}; i=0
    for k in KEYS: n=len(P0[k]); o[k]=v[i:i+n]; i+=n
    return o,i
al=np.linspace(0,2*np.pi,241); CER=np.stack([10.05*np.cos(al),10.05*np.sin(al),np.full(241,-3.85)],1)
def pt3(P,n,c,k):
    x=P["xo" if n[1]=="o" else "xi"][k]; a=P[n[0].lower()+n[1]][k]; h=0 if n[0]=="F" else P["ho" if n[1]=="o" else "hi"][0]; return np.array([c*x,float(yv(x,a))-h,a])
def cont(cm,X,M):          # distance signee des points M au contour projete
    Q=cm.p(X); r=[]
    for m in M: d=Q-np.array(m); i=np.argmin((d**2).sum(1)); i0,i1=i-1,(i+1)%len(Q); t=Q[i1]-Q[i0]; t=t/np.linalg.norm(t); r.append(d[i]@np.array([-t[1],t[0]]))
    return np.array(r)
CH={c:charn(c,K.A_AVANT) for c in(1,-1)}
CA=(571.5,576.1); CF=(960.,540.)
def resid(v,det=False,P=None):
    P,i=unpack(v); ca=cam(v[i:i+7],CA); cf=cam(v[i+7:i+14],CF+v[i+14:i+16]); r=[]; D=[]
    def ad(ph,n,ar,e,s): e=np.atleast_1d(e); r.extend(e/s); D.append((ph,n,ar,np.round(e.astype(float),1)))
    for n,(c,k),m,s in A: ad("A",n,(c,k),ca.p(pt3(P,n,c,k))[0]-np.array(m),s)
    for c,m in CO: ad("A","coin",c,ca.p(CH[c])[0]-np.array(m),3.)
    xc,ac,rx,ra=P["trou"]
    for c,M in ((1,CG),(-1,CD)):
        x=xc+rx*np.cos(al[:-1]); a=ac+ra*np.sin(al[:-1]); ad("A","trou",c,cont(ca,np.c_[c*x,yv(x,a),a],M),2.)
    aa=np.linspace(-80,-40,81); xj=P["jl"][0]+P["jl"][1]*(aa+60)+P["jl"][2]*(aa+60)**2
    for c,M in ((1,JG),(-1,JD)): ad("A","jl",c,cont(ca,np.c_[c*xj,yv(xj,aa),aa],M),2.)
    xx=np.linspace(5,15,41)
    for c,M in ((1,TG),(-1,TD)): ad("A","at",c,cont(ca,np.c_[c*xx,yv(xx,P["at"][0]),np.full(41,P["at"][0])],M),3.)
    for n,(c,k),m,s in Fv: ad("F",n,(c,k),cf.p(pt3(P,n,c,k))[0]-np.array(m),1.5)
    ad("F","tip",0,cf.p((0,0,21.95))[0]-np.array((669,474)),1.5); q=cf.p(CER); ad("F","cone",0,np.array([q[:,0].max()-880.5,q[:,1].max()-594,q[:,1].min()-430]),1.5)
    ad("F","coin",1,cf.p(CH[1])[0]-np.array((1024,756.6)),2.); hz=np.linspace(-45.05,-87.3,60); ad("F","charn",1,cont(cf,np.array([charn(1,a) for a in hz]),[(1035,760),(1083,778),(1100,786),(1145,799),(1168,808)]),1.5)
    x=xc+rx*np.cos(al[:-1]); a=ac+ra*np.sin(al[:-1]); q=cf.p(np.c_[x,yv(x,a),a]); ad("F","trou",1,np.array([q[:,0].min()-1130,q[:,0].max()-1162,q[:,1].min()-781,q[:,1].max()-791]),1.5)
    for k,v_,m in (("jf",611.5,1085.5),("jf",669.5,1071.5),("jr",600,1286),("jr",640,1283)): ad("F",k,v_,joint(k,P,None,v_,1,cf)-m,2.)
    j=i+16
    r.append(np.log(max(v[i+6],.01)*1000/2218)/.10); r.append(np.log(max(v[i+13],.01)*1000/3000)/1.0); r.extend(np.asarray(v[i+14:i+16])/150)
    for k in KEYS: r.extend((np.asarray(P[k])-np.asarray(P0[k]))/np.asarray(SG[k]))
    return (np.array(r),D,ca,cf) if det else np.array(r)
if __name__=="__main__":
    v=list(pack(P0)); xs=[.3]*len(v); cA=Cam.lit("aopa"); v+=list(Ro.from_matrix(cA.R).as_rotvec())+list(cA.O)+[2.218]; xs+=[.05]*3+[2]*3+[.3]
    best=None
    for pos,f in (((200,-100,200),2.5),((300,-150,300),4.5),((150,-80,120),2.0)):
        rv,po=look(pos,(0,-12,-20.)); v0=np.array(v+list(rv)+list(po)+[f,0,0]); x_=np.array(xs+[.05]*3+[20]*3+[.5,50,50]); s=least_squares(resid,v0,x_scale=x_,loss="soft_l1",max_nfev=300); print(pos,round(s.cost,1))
        if best is None or s.cost<best.cost: best=s
    s=best; r,D,ca,cf=resid(s.x,True); P,i=unpack(s.x); cov=np.linalg.pinv(s.jac.T@s.jac); Ps,_=unpack(np.sqrt(np.diag(cov)))
    for k in KEYS: print("%-5s"%k,np.round(P[k],3),"+-",np.round(Ps[k],3))
    print("A",np.round(ca.O,2),round(ca.f,1)," F",np.round(cf.O,0),round(cf.f),np.round(cf.c))
    for ph in "AF": print(ph," ".join("%s%s:%s"%(n,a,[float(x) for x in e]) for p,n,a,e in D if p==ph))
    np.save("faisceau_b.npy",s.x)
