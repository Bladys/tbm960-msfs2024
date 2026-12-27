# $PY verif.py : maillage de l'ebrasement (faces, bords, normales), raccords, distances au mecanisme et a la tablette
import sys,pickle; T="H:/TBM 980/TBM 960/TBM projet tempo/"; W=T+"refonte/porte6/src/"; sys.dont_write_bytecode=True; sys.path.insert(0,W); import numpy as np, peau as K, pieces6_prise as PR, collections
IN=25.4; m=PR.ebrasement(); t=m.triangles(); X=m.V[t]; g=np.cross(X[:,1]-X[:,0],X[:,2]-X[:,0]); a=np.linalg.norm(g,axis=1)/2*IN*IN; n=g/(np.linalg.norm(g,axis=1)[:,None]+1e-15)
ang=np.degrees(np.arccos(np.clip((n[:,None]*m.N[t]).sum(2),-1,1))); print("triangles",len(t),"aire min mm2 %.4f"%a.min(),"retournes",int((ang.max(1)>90).sum()),"ecart normale/face max %.1f, 99e centile %.1f deg"%(ang.max(),np.percentile(ang,99)))
key=np.round(m.V*IN/2e-3).astype(int); u,inv=np.unique(key,axis=0,return_inverse=True); inv=inv.ravel(); E=collections.Counter(); D=set()
for f in inv[t].tolist():
    for k in range(3): E[(f[k],f[(k+1)%3])]+=1
ouv=[e for e in E if (e[1],e[0]) not in E]; mul=[e for e in E if E[e]>1]; P=u*2e-3/IN; c=K.C("vitre_porte"); q=c.a(c.stations(24)); S=K.point(q)
nx=collections.defaultdict(list)
for x,y in ouv: nx[x].append(y)
reste=set(nx); boucles=[]
while reste:
    i=s=reste.pop(); L=[s]
    while True:
        i=nx[i][0]
        if i==s or i not in reste: break
        reste.discard(i); L.append(i)
    boucles.append(L)
print("aretes en double",len(mul),"boucles ouvertes",[(len(b),"bord de S" if min(np.linalg.norm(P[b[0]]-S,axis=1))*IN<.02 else "glace, ecart max %.2f mm"%abs(K.vers_carte(P[b],"X")[1]).max()) for b in boucles])
b=next(b for b in boucles if min(np.linalg.norm(P[b[0]]-S,axis=1))*IN<.02); print("bord cote cabine : %d points, stations du panneau %d, ecart max %.4f mm"%(len(b),len(S),max(np.linalg.norm(S-P[i],axis=1).min() for i in b)*IN))
# hors du bossage
nu=PR._ordinaire()[0]; x=np.linspace(300,540,121); T_=PR._lit(x); 
gz=np.linspace(0,1,12)**1.25; G=nu.V.reshape(12,-1,3); xs=PR._ordinaire()[2]; h=[i for i in range(len(xs)) if 290<xs[i]<560]; e=[np.linalg.norm(PR._hermite(PR._lit(np.full(12,xs[i])),gz)-G[:,i],axis=1).max()*IN for i in h]; print("ebrasement ordinaire recalcule : ecart max %.3f mm"%max(e))
# levre et paroi le long du creux
v=np.linspace(1,3,1200)
for x0 in (-39,-20,0,20,39): s=PR.surface(np.full(1200,PR.XC+x0),v); ab=PR._ab(s); w=int(np.argmax(s@PR._repere(PR._lit(np.array([PR.XC])))[1][0])); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(s,axis=0),axis=1))]*IN; k=w+int(np.argmin(abs(ab[w:,1]-PR.B0))); print("  x %+d e %.2f : levre %.1f mm"%(x0,PR._forme(PR.XC+x0),d[k]-d[w]))
rim,S0,an,fo,*_=PR.creux(); Cr=np.r_[an.V,fo.V]
def ech(h,t,pas=.06):
    A=h[t]; n=np.clip((np.linalg.norm(A[:,1:]-A[:,:1],axis=2).max(1)/pas).astype(int)+1,1,14); L=[]
    for k in np.unique(n): i,j=np.meshgrid(range(k+1),range(k+1)); o=i+j<=k; f=np.stack([i[o],j[o]],1)/k; B=A[n==k]; L.append((B[:,None,0]+f[None,:,:1]*(B[:,None,1]-B[:,None,0])+f[None,:,1:]*(B[:,None,2]-B[:,None,0])).reshape(-1,3))
    return np.concatenate(L)
bos=PR.surface(*np.meshgrid(np.linspace(320,505,75),np.linspace(1,3.9,60)))
def dist(nom,h,t):
    c0=np.array([21.6,20.5,-127.5]); g=(np.linalg.norm(h[t]-c0,axis=2).min(1)<9)
    if not g.any(): return
    Y=ech(h,t[g]); r=[PR._mesh_dist(Cr[::2],Y),PR._mesh_dist(bos[::2],Y)]; print("  %-26s creux %.1f  bossage %.1f"%(nom,*r))
objs=pickle.load(open(W+"travail_prise/objets.pkl","rb"))
for k,(h,t_,mt) in objs.items():
    if k.startswith("mecanisme") and len(t_): dist(k.split("/")[1],h,t_)
R=pickle.load(open(W+"travail_porte/blend.pkl","rb"))[0]
for r in R:
    if r[0] in ("PP_JOINT_GLACE",): dist(r[0],r[2],r[5])
V=pickle.load(open(W+"travail_porte/voisins.pkl","rb"))
for a in V:
    if a[1]=="TABLETTE": print("  tablette",a[2][:24],a[3][:20] if isinstance(a[3],str) else "","creux %.1f  bossage %.1f (sommets)"%(PR._mesh_dist(Cr[::2],a[4]),PR._mesh_dist(bos[::2],a[4])))
xz=PR._colonnes(300,540); r=[]
for v_ in PR.V_RANGS[4:-3]: p=PR.surface(xz,np.full(len(xz),v_)); d=K._unit(np.diff(p,axis=0)); r.append(np.degrees(np.arccos(np.clip((d[1:]*d[:-1]).sum(1),-1,1))).max())
print("silhouette : %d colonnes, angle max entre segments %.2f deg ; contour du creux %.2f deg"%(len(xz),max(r),180/46))
