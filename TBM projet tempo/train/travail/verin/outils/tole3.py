# tole de recentrage : quadrilatere plan ajuste sur les 8 photos larges et les 2 gros plans (cameras des gros plans recalees sur la geometrie vraie de l'anneau). Repere de l'anneau : x exterieur, y le long de la douille, z avant
from repere_anneau import *
n_=lambda v: np.asarray(v,float)/np.linalg.norm(v)
print("points (repere anneau)"); [print("  %-4s"%k,np.round(loc(p),2)) for k,p in PT.items()]
xi=(ci-C0)@n; xe=(ce-C0)@n; print("faces du roulement x %.2f %.2f"%(xi,xe))
# ---- gros plans : f et k1 communs, pose libre, dans le repere de l'anneau
Sa,Sb=loc(PT["Sa"]),loc(PT["Sb"]); da=n_(Sa-Sb); AP=(loc(PT["AP"])+loc(PT["APi"]))/2; Cb=loc(PT["C"]); SM=(Sa+Sb)/2
def pg(q,P,f=F_,k=K1):
    p=np.atleast_2d(P)@Rot.from_rotvec(q[:3]).as_matrix().T+q[3:6]; a,b=p[:,0]/p[:,2],p[:,1]/p[:,2]; g=1+k*(a*a+b*b); return np.stack([f*a*g+475,f*b*g+356],1)
t=np.linspace(0,2*np.pi,121); rnd=lambda c,d,r: (lambda a: c+r*(np.cos(t)[:,None]*a+np.sin(t)[:,None]*np.cross(d,a)))(n_(np.cross(d,(.3,.2,1.))))
OB=dict(rh=dict(bague=(378,548,317,487),face=(None,598,268,532),haut=(386.5,104),bas=(184,413),bas2=(320,443),axeA=(100,56),bordC=[((950,115),(950,215)),((750,202),(750,296))]),
        lh=dict(bague=(950-580,950-415,331,499),face=(None,950-368,286,547),haut=(950-545,132),bas=(950-774,400),bas2=(950-640,446),axeA=(950-805,60),bordC=[((950,178),(950,270)),((750,247),(750,350))]))
def rg(q,o,R_=1.43,det=False):
    f=q[6]; r=[]; u=pg(q,rnd(np.array([xi,0,0]),np.array([1.,0,0]),.92),f); r+=[u[:,0].min()-o["bague"][0],u[:,0].max()-o["bague"][1],u[:,1].min()-o["bague"][2],u[:,1].max()-o["bague"][3]]
    u=pg(q,rnd(np.array([xi,0,0]),np.array([1.,0,0]),R_),f); r+=[u[:,0].max()-o["face"][1],u[:,1].min()-o["face"][2],u[:,1].max()-o["face"][3]]
    def axe(p,d,ob,w): a,b=pg(q,np.array([p,p+d*4]),f); e=n_(b-a); nn=np.array([-e[1],e[0]]); return [w*(np.array(ob)-a)@nn]
    lh,lb=pg(q,rnd(Sa,da,.77),f),pg(q,rnd(Sb,da,.77),f); e=lambda P,ob: P[np.argmin(np.linalg.norm(P-np.array(ob),axis=1))]-np.array(ob); r+=list(.5*e(lh,o["haut"]))+list(.5*e(lb,o["bas"]))+list(.5*e(lb,o["bas2"]))
    A0=SM; r+=axe(A0,n_(AP-A0),o["axeA"],.5)
    for p,p2 in o["bordC"]: r+=axe(np.zeros(3),n_(Cb),(np.array(p)+np.array(p2))/2,.5)
    d=n_(Cb); m=n_(np.cross(d,(0,1.,0)))
    return np.array(r) if det else np.r_[r,(f-F_)/15]
G={}
for v in ("rh","lh"):
    best=None
    for ax in (-.4,0,.4):
        for ay in (-.4,0,.4):
            R0=np.array([[0,0,1.],[0,-1.,0],[1.,0,0]]); R0=Rot.from_euler("xyz",[ax,ay,-.15]).as_matrix()@R0; q0=np.r_[Rot.from_matrix(R0).as_rotvec(),np.array([0,.5,11.4]),F_]
            s=least_squares(rg,q0,args=(OB[v],),loss="soft_l1",f_scale=4)
            if best is None or s.cost<best.cost: best=s
    G[v]=best.x; R=Rot.from_rotvec(best.x[:3]).as_matrix(); print("gp_"+v,"f %.0f"%best.x[6],"camera",np.round(-R.T@best.x[3:6],1),"reste px",np.round(rg(best.x,OB[v],det=True),1))
pjl=lambda v,P: pg(G[v[3:]],P,G[v[3:]][6]) if v[:2]=="gp" else pj(v,glob(np.atleast_2d(P)))
# ---- lectures : coins (Ra arriere cote anneau, Rf avant cote anneau, Ef avant libre, Er arriere libre) et droites (deux coins : deux points de la photo)
CO={"rh1":dict(Rf=(742.3,453.1),Ef=(782,501),Er=(748.5,516.5)),"lh4":dict(Er=(690.5,318.7),Ef=(717.5,330.5)),"lh3":dict(Er=(711,156.5),Ef=(742,163.5),Rf=(691.5,213.7)),"rh4":dict(Er=(927,366.5),Ef=(947,371.5)),
    "gp_rh":dict(Rf=(730,455),Ef=(862,598),Er=(712,548)),"gp_lh":dict(Er=(705,482),Ef=(857,536))}
DR={"rh1":[("Er","Ra",(714,477.3),(747.7,515.6)),("Ra","Rf",(706.3,462.9),(742.3,453.1))],"lh4":[("Ra","Er",(662.5,372.9),(690.5,318.7)),("Rf","Ef",(688.2,389.6),(717.5,330.5))],
    "lh3":[("Ra","Er",(662.4,203.9),(709.8,158.1)),("Rf","Ef",(691.5,213.7),(740.5,167.1)),("Ra","Rf",(668.1,216.1),(691.5,213.7))],"rh4":[("Rf","Ef",(865.2,440),(947,372.5)),("Ra","Er",(898.5,404),(926.4,367.1))],"gp_rh":[("Rf","Ef",(745,477),(840,573)),("Ra","Rf",(610,416),(705,448)),("Ra","Er",(620,433),(700,517))],"gp_lh":[("Ra","Er",(592,460),(695,474))]}
N_=("Ra","Rf","Ef","Er"); W_=lambda v: 1/2.5 if v[:2]=="gp" else 1.0
def rq(x,vues,det=False):
    P=dict(zip(N_,x.reshape(4,3))); r=[]; D=[]
    for v in vues:
        for k,o in CO.get(v,{}).items(): e=pjl(v,P[k])[0]-np.array(o); r+=list(e*W_(v)); D.append((v,k,np.round(e,1)))
        for a,b,p,q in DR.get(v,[]):
            u=pjl(v,np.array([P[a],P[b]])); e=n_(u[1]-u[0]); nn=np.array([-e[1],e[0]]); s=[(np.array(z)-u[0])@nn for z in (p,q)]; r+=[z*W_(v) for z in s]; D.append((v,a+b,np.round(s,1)))
    plan=np.linalg.det(np.stack([P["Rf"]-P["Ra"],P["Er"]-P["Ra"],P["Ef"]-P["Ra"]]))/6; return D if det else np.r_[r,plan*8]
x0=np.array([(-.3,.4,1.6),(-.1,.4,3.2),(-3.5,.1,3.2),(-3.5,.2,1.8)]).ravel()
for nom,vues in (("photos larges",("rh1","lh4","lh3","rh4")),("gros plans",("gp_rh","gp_lh")),("cote RH",("gp_rh","rh1","rh4")),("cote LH",("gp_lh","lh3","lh4")),("toutes",tuple(CO))):
    s=least_squares(rq,x0,args=(vues,),loss="soft_l1",f_scale=3); P=s.x.reshape(4,3); print("\n"+nom,"eqm %.1f px"%math.sqrt((s.fun**2).mean()))
    for k,p in zip(N_,P): print("  ",k,np.round(p,2))
    print("   longueurs : base %.2f, avant %.2f, libre %.2f, arriere %.2f"%tuple(np.linalg.norm(P[(i+1)%4]-P[i]) for i in range(4)))
    print("  "," ".join("%s/%s%s"%(v,k,str(e).replace(" ",",")) for v,k,e in rq(s.x,vues,True)))
json.dump(dict(P=P.tolist(),G={v:q.tolist() for v,q in G.items()}),open(W+"/train/travail/verin/tole3.json","w"))
