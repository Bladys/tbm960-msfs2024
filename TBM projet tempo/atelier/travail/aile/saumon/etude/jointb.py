# ajustement commun : camera N2PD, phare, feu ; contours releves dans N2PD puis compares a la photo aerienne ; tailles reelles des deux blocs Whelen
import sys, io, contextlib
src=open(sys.argv[2]+"/pose6.py",encoding="utf-8").read(); src=src[:src.index("def ajuste(")]
with contextlib.redirect_stdout(io.StringIO()): exec(src)
from scipy.ndimage import map_coordinates
fA,CA=CAM["A"]
Gq=np.arange(214,263,.1); Gv=np.arange(-14,14.01,.1); qq_,vv_=np.meshgrid(Gq,Gv,indexing="ij"); GP=pt(qq_,vv_); GN=nm(qq_,vv_); print("grille",GP.shape)
co=lambda q,v: np.stack([(np.asarray(q,float)-Gq[0])/.1,(np.asarray(v,float)-Gv[0])/.1])
def S3(q,v): k=co(q,v); return np.stack([map_coordinates(GP[...,i],k,order=1,mode="nearest") for i in range(3)],-1)
g5=GP[::5,::5]; n5=GN[::5,::5]; q5,v5=qq_[::5,::5],vv_[::5,::5]
def lever(c,px):
    px=np.asarray(px,float); I=proj(c,g5.reshape(-1,3),WN); vis=((c[3:6]-g5)*n5).sum(-1).ravel()>0; d=((I[None]-px[:,None])**2).sum(2)+np.where(vis,0,1e9); k=d.argmin(1); q,v=q5.ravel()[k].copy(),v5.ravel()[k].copy()
    for _ in range(8):
        a=proj(c,S3(q,v),WN); b=(proj(c,S3(q+.1,v),WN)-a)/.1; e=(proj(c,S3(q,v+.1),WN)-a)/.1; r=px-a; det=b[:,0]*e[:,1]-b[:,1]*e[:,0]; det=np.where(np.abs(det)<30,np.sign(det)*30+1e-9,det); dq=(r[:,0]*e[:,1]-r[:,1]*e[:,0])/det; dv=(b[:,0]*r[:,1]-b[:,1]*r[:,0])/det; q=np.clip(q+np.clip(dq,-.4,.4),226.2,262); v=np.clip(v+np.clip(dv,-.4,.4),-13.8,13.8)
    return q,v
haut=np.array([(600,484),(800,461),(1000,437),(1200,424),(1400,429),(1600,434),(1800,437)],float); bas=np.array([(100,906),(200,904),(300,899),(400,891),(500,883),(600,876),(720,870),(850,865),(1000,848),(1100,850),(1200,856),(1300,858),(1400,861),(1500,861),(1600,861),(1700,859),(1850,855)],float); gE=GP[:420:6,::5]
def env(c):
    I=proj(c,gE.reshape(-1,3),WN).reshape(gE.shape[:2]+(2,)); r=[]
    for X,s in ((haut[:,0],-1),(bas[:,0],1)):
        Y=[]
        for j in range(I.shape[1]): x,y=I[:,j,0],I[:,j,1]; o=np.argsort(x); Y.append(np.interp(X,x[o],y[o]))
        Y=np.array(Y); r.append(Y.min(0) if s<0 else Y.max(0))
    return r[0]-haut[:,1],r[1]-bas[:,1]
vb=np.linspace(-6,6,121); B3=S3(np.full(121,230.73),vb)
AIR=dict(joint_int=[(2248.3,1245.8),(2244.5,1259),(2240.8,1273.3)],joint_ext=[(2281.7,1240),(2306.7,1243.3),(2312.5,1250)],fenetre=[(2244.2,1275.8),(2246,1265),(2251.7,1260.8),(2265,1260.8),(2280,1260.8),(2286.7,1256.7),(2293.3,1252.5),(2300,1251.7),(2306.7,1254.2),(2310.8,1258.3)]); AIR={k:np.array(v,float) for k,v in AIR.items()}
JEp2=JEp; FEp=FENp
Bn=np.stack([[0,0,-1.0],[0,1.0,0],[1.0,0,0]],1); ROL=6.4
def Rn_(r): return Ro.from_rotvec(r).as_matrix()@Ro.from_euler("z",ROL,degrees=True).as_matrix()@Bn
def res(p,det=False,w=None):
    w=w or {}; W_=lambda k,d: w.get(k,d); c=p[:7]; P,N=p[7:13],p[13:19]; r={}
    r["boudin"]=dcourbe(boud,proj(c,B3,WN))/W_("boudin",3); h,b=env(c); r["haut"]=h/W_("haut",5); r["bas"]=b/W_("bas",7)
    Rp=Rphare(*P[3:]); r["phare"]=(proj(c,VPH@Rp.T+P[:3],WN)-IPH).ravel()/W_("phare",1.5); r["phare_ang"]=np.array([(P[3]-0)/rad(3),(P[4]+rad(2.5))/rad(2),(P[5]-rad(6.5))/rad(1.5)])*W_("ang",1)
    Rn=Rn_(N[3:]); r["feu"]=(proj(c,LN@Rn.T+N[:3],WN)-IN).ravel()/W_("feu",3); r["feu_ang"]=N[3:]/rad(1.5)*W_("ang",1)
    q,v=lever(c,FEp); F_=fA(S3(q,v)); r["air fenetre"]=dcourbe(AIR["fenetre"],F_,True)/W_("air",1.0); q2,v2=lever(c,JEp2); r["air joint ext"]=dcourbe(AIR["joint_ext"],fA(S3(q2,v2)))/W_("air",1.0)/1.5; q3,v3=lever(c,JIp); r["air joint int"]=dcourbe(AIR["joint_int"],fA(S3(q3,v3)))/W_("air",1.0)/1.5
    b_=fA(np.array([[-L,0,0],[L,0,0]])@Rp.T+P[:3])[:,0]; r["air phare"]=(b_-np.array([2255.3,2281.7]))/W_("air",1.0); r["face"]=np.array([(P[0]-239.0)/.5])*W_("face",1); r["marge"]=np.maximum(prof(coins@Rp.T+P[:3])+.10,0)/.05; r["focale"]=np.array([(c[6]-math.log(2900))/1.0])
    if det: 
        for k,a in r.items(): print("  %-14s"%k,np.round(a,1).tolist()[:44])
        print("  fenetre q %.2f a %.2f, v %.2f a %.2f ; joint ext max q %.2f ; joint int q"%(q.min(),q.max(),v.min(),v.max(),q2.max()),np.round(q3,2).tolist())
    return np.concatenate([np.ravel(a) for a in r.values()])
if __name__=="__main__":
    best=None
    for ff,dx in ((3455,0),(2400,0),(3000,1.0)):
        c0=c2.copy(); D0=(np.array([240.,3.8,-137.])-c0[3:6]); c0[3:6]=np.array([240.+dx,3.8,-137.])-D0*ff/math.exp(c0[6]); c0[6]=math.log(ff); p0=np.r_[c0,238.4,3.9,-137.2,0,rad(-2.5),rad(6.5),241.4,4.37,-138.8,0,0,0]
        s=least_squares(res,p0,loss="soft_l1",x_scale=np.r_[.01,.01,.01,1,1,1,.05,1,1,1,.05,.05,.05,1,1,1,.05,.05,.05],max_nfev=80); print(ff,"cout %.1f"%s.cost,"f %.0f"%math.exp(s.x[6]),"cam",np.round(s.x[3:6],1),"phare",np.round(s.x[7:10],2),np.round(np.degrees(s.x[10:13]),1),"feu",np.round(s.x[13:16],2),np.round(np.degrees(s.x[16:19]),1),"marge",prof(coins@Rphare(*s.x[10:13]).T+s.x[7:10]).max().round(2))
        if best is None or s.cost<best.cost: best=s
    res(best.x,True); np.save(sys.argv[2]+"/joint.npy",best.x)
    x=best.x; np.save(sys.argv[2]+"/jointb.npy",x)
    # tension : focale imposee
    for ff in (1800,2100,2400,2800,3300,4000):
        def g(p): return res(np.r_[p[:6],math.log(ff),p[6:]])
        D0=(np.array([240.,3.8,-137.])-x[3:6]); p0=np.r_[x[:3],np.array([240.,3.8,-137.])-D0*ff/math.exp(x[6]),x[7:]]; s=least_squares(g,p0,loss="soft_l1",x_scale=np.r_[.01,.01,.01,1,1,1,1,1,1,.05,.05,.05,1,1,1,.05,.05,.05],max_nfev=60); y=np.r_[s.x[:6],math.log(ff),s.x[6:]]; 
        with contextlib.redirect_stdout(io.StringIO()): pass
        h,b=env(y[:7]); print("f",ff,"cout %.1f"%s.cost,"cam",np.round(y[3:6],1),"phare",np.round(y[7:10],2),np.round(np.degrees(y[10:13]),1),"feu",np.round(y[13:16],2),np.round(np.degrees(y[16:19]),1),"boudin %.1f haut %.1f bas %.1f px"%(np.sqrt((dcourbe(boud,proj(y[:7],B3,WN))**2).mean()),np.sqrt((h**2).mean()),np.sqrt((b**2).mean())),"bas",np.round(b).astype(int).tolist())
