# recalage des deux gros plans avec les arcs des deux bouts de douille ; geometrie du noeud ajustee en meme temps (commune aux deux cotes) ; puis tole par triangulation. Repere de l'anneau : X = x + 6,68 ; Y = y + 27,30 ; Z = z + 1,75
from repere_anneau import *
n_=lambda v: np.asarray(v,float)/np.linalg.norm(v); t=np.linspace(0,2*np.pi,181)
xi=float((ci-C0)@n); AP=(loc(PT["AP"])+loc(PT["APi"]))/2; Cb=loc(PT["C"])
def pg(q,P):
    p=np.atleast_2d(P)@Rot.from_rotvec(q[:3]).as_matrix().T+q[3:6]; a,b=p[:,0]/p[:,2],p[:,1]/p[:,2]; g=1+q[7]*(a*a+b*b); return np.stack([q[6]*a*g+475,q[6]*b*g+356],1)
rnx=lambda x,r: np.stack([np.full(181,x),r*np.cos(t),r*np.sin(t)],1); rny=lambda c,y,r: np.stack([c[0]+r*np.cos(t),np.full(181,y),c[1]+r*np.sin(t)],1)
ARC=dict(rh=dict(hc=[(280,71),(300,75.2),(320,80.8),(340.4,87.1),(360,93),(379.6,101.2)],hk=[(280,57),(300,60),(321.7,65.5),(340.5,73.1),(360,80),(376.3,86.8)],
                 bc=[(189.8,424.1),(200,430),(220,437.7),(240,442),(260,445.1),(280,446.8),(300,446.3)],bk=[(200,443.4),(220,452.2),(240,456.4),(260,458.6),(280,459),(300,457.3)]),
         lh=dict(hc=[(310,85.1),(320,86.5),(340,92),(360,100),(380,110.2),(392.6,118.7),(402,127.3)],hk=[(310,75.6),(320,75.6),(340,79.5),(360,86.8),(380,97.8),(392.7,106.8),(401.2,115.3)],
                 bc=[(183.1,404.9),(200,410.4),(220,416.6),(240,422.9),(260.1,429.4),(280.1,435.2),(300,440.5)],bk=[(200,425.4),(220,432.3),(240,439.4),(260.1,445.9),(280.1,450.2)]))
OB=dict(rh=dict(bague=(378,548,317,487),face=(None,598,268,532),axeA=(100,56),bordC=[((950,115),(950,215)),((750,202),(750,296))]),
        lh=dict(bague=(950-580,950-415,331,499),face=(None,950-368,286,547),axeA=(950-805,60),bordC=[((950,178),(950,270)),((750,247),(750,350))]))
# parametres communs : axe de la douille (x,z), bouts du corps, epaisseur et rayon des colliers, rayon du corps, rayon de la face
g0=np.array([.3,-2.22,2.65,-1.0,.13,.13,.73,.77,1.43]); sg=np.array([.25,.25,.3,.3,.06,.06,.03,.03,.03])
def dist(P,L): L=np.asarray(L,float); d=np.linalg.norm(P[None]-L[:,None],axis=2); i=d.argmin(1); r=[]
def ecart(P,L):
    r=[]
    for p in np.asarray(L,float):
        a,b=P[:-1],P[1:]; ab=b-a; s=np.clip(((p-a)*ab).sum(1)/(ab**2).sum(1),0,1); q=a+s[:,None]*ab; d=np.linalg.norm(q-p,axis=1); r.append(d.min())
    return r
def rg(q,g,v,det=False):
    o=OB[v]; c=(g[0],g[1]); u=pg(q,rnx(xi,.92)); r=[u[:,0].min()-o["bague"][0],u[:,0].max()-o["bague"][1],u[:,1].min()-o["bague"][2],u[:,1].max()-o["bague"][3]]
    u=pg(q,rnx(xi,g[8])); r+=[u[:,0].max()-o["face"][1],u[:,1].min()-o["face"][2],u[:,1].max()-o["face"][3]]; A=ARC[v]
    for k,y,ra in (("hc",g[2],g[7]),("hk",g[2]+g[4],g[6]),("bc",g[3],g[7]),("bk",g[3]-g[5],g[6])): r+=[.6*e for e in ecart(pg(q,rny(c,y,ra)),A[k])]
    def axe(p,d,ob,w): a,b=pg(q,np.array([p,p+d*4])); e=n_(b-a); return w*(np.array(ob,float)-a)@np.array([-e[1],e[0]])
    m=np.array([g[0],.87,g[1]]); r+=[axe(m,n_(AP-m),o["axeA"],.25)]+[axe(np.zeros(3),n_(Cb),(np.array(p)+np.array(p2))/2,.4) for p,p2 in o["bordC"]]; return np.array(r)
def tot(x): g=x[16:]; return np.r_[rg(x[:8],g,"rh"),rg(x[8:16],g,"lh"),(x[6]-F_)/12,(x[14]-F_)/12,(x[7]-K1)/.03,(x[15]-K1)/.03,(g-g0)/sg]
best=None
for ay in (-.25,-.1,.05,.2):
    for az in (-.2,0,.2):
        R0=np.array([[0,0,1.],[0,-1.,0],[1.,0,0]]); R0=Rot.from_euler("xyz",[ay,az,-.15]).as_matrix()@R0; q0=np.r_[Rot.from_matrix(R0).as_rotvec(),np.array([0,.5,11.4]),F_,K1]
        s=least_squares(tot,np.r_[q0,q0,g0],loss="soft_l1",f_scale=3)
        if best is None or s.cost<best.cost: best=s
x=best.x; g=x[16:]; G=dict(rh=x[:8],lh=x[8:16]); print("cout %.1f"%best.cost)
for v,q in G.items(): R=Rot.from_rotvec(q[:3]).as_matrix(); print("gp_"+v,"f %.0f k1 %.2f"%(q[6],q[7]),"camera (repere anneau)",np.round(-R.T@q[3:6],2),"\n   reste px",np.round(rg(q,g,v),1))
print("noeud : axe douille x %.2f z %.2f ; corps y %.2f a %.2f ; colliers haut %.3f bas %.3f, rayon %.3f ; corps r %.3f ; face r %.3f"%(g[0],g[1],g[3],g[2],g[4],g[5],g[6],g[7],g[8]))
def ray(v,p):
    q=G[v]; xd,yd=(p[0]-475)/q[6],(p[1]-356)/q[6]; rd=math.hypot(xd,yd); r=rd
    for _ in range(20): r=rd/(1+q[7]*r*r)
    s=r/rd; R=Rot.from_rotvec(q[:3]).as_matrix(); d=R.T@np.array([xd*s,yd*s,1.]); return -R.T@q[3:6],d/np.linalg.norm(d)
def rayl(v,p):          # photos larges, pixels de la photo
    u=(950-p[0]) if v.startswith("lh") else p[0]; xd,yd=(u-475)/F_,(p[1]-356)/F_; rd=math.hypot(xd,yd); r=rd
    for _ in range(20): r=rd/(1+K1*r*r)
    s=r/rd; R,tt=cam(v); d=R.T@np.array([xd*s,yd*s,1.]); return loc(-R.T@tt),L@n_(d)
def croise(rays):
    A=sum(np.eye(3)-np.outer(d,d) for c,d in rays); b=sum((np.eye(3)-np.outer(d,d))@c for c,d in rays); p=np.linalg.solve(A,b); return p,[np.linalg.norm((np.eye(3)-np.outer(d,d))@(p-c)) for c,d in rays]
OBS=dict(Er=dict(gp_rh=(712,548),gp_lh=(705,482),rh1=(748.5,516.5),lh4=(690.5,318.7),lh3=(711,156.5),rh4=(927,366.5)),Ef=dict(gp_rh=(862,598),gp_lh=(857,536),rh1=(782,501),lh4=(717.5,330.5),lh3=(742,163.5),rh4=(947,371.5)),Rf=dict(gp_rh=(730,455),rh1=(742.3,453.1),lh3=(691.5,213.7)),Ra=dict(gp_rh=(607,415),gp_lh=(588,459)))
RY=lambda v,p: ray(v[3:],p) if v[:2]=="gp" else rayl(v,p)
for k,o in OBS.items():
    for nom,vs in (("tout",list(o)),("gros plans",[v for v in o if v[:2]=="gp"]),("RH",[v for v in o if "rh" in v]),("LH",[v for v in o if "lh" in v]),("larges",[v for v in o if v[:2]!="gp"])):
        if len(vs)>1: p,e=croise([RY(v,o[v]) for v in vs]); print("%s %-11s"%(k,nom),np.round(p,2)," ".join("%s:%.2f"%(v,z) for v,z in zip(vs,e)))
json.dump(dict(G={v:q.tolist() for v,q in G.items()},g=g.tolist(),xi=xi),open(W+"/train/travail/verin/cale_gp2.json","w"))
