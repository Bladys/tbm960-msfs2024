import sys,pickle,collections; T="H:/TBM 980/TBM 960/TBM projet tempo/"; W=T+"refonte/porte6/"; C=W+"img/prise/controle_1/"; sys.dont_write_bytecode=True
import numpy as np
IN=25.4
G=pickle.load(open(C+"geo.pkl","rb")); o=G["gele_pieces6_porte/PP_GARNITURE_HAUT"]
V=o["V"]; Tt=o["T"]; CN=o["CN"][o["L"]]; mats=o["mats"]; print("materiaux",mats, "sommets",len(V),"tris",len(Tt))
cr=np.array([22.4,20.2,-129.4])
# soudure
def soude(P,tol_mm):
    key=np.round(P*IN/tol_mm).astype(np.int64); u,inv=np.unique(key,axis=0,return_inverse=True); inv=inv.ravel(); R=np.zeros((len(u),3)); R[inv]=P; return R,inv
P,inv=soude(V,2e-3); F=inv[Tt]
X=P[F]; g=np.cross(X[:,1]-X[:,0],X[:,2]-X[:,0]); a=np.linalg.norm(g,axis=1)/2*IN*IN; n=g/(np.linalg.norm(g,axis=1)[:,None]+1e-30)
ang=np.degrees(np.arccos(np.clip((n[:,None]*CN).sum(2)/np.linalg.norm(CN,axis=2),-1,1)))
pres=np.linalg.norm(X.mean(1)-cr,axis=1)<4.5
print("zone prise : %d triangles ; aire min %.5f mm2 ; degeneres(<1e-4) %d ; faces retournees (normale>90) %d ; ecart normale/face max %.1f ; p99 %.1f"%(pres.sum(),a[pres].min(),(a[pres]<1e-4).sum(),((ang.max(1)>90)&pres&(a>1e-3)).sum(),ang[pres&(a>1e-2)].max(),np.percentile(ang[pres],99)))
E=collections.defaultdict(list)
for i,f in enumerate(F.tolist()):
    if len(set(f))<3: continue
    for k in range(3): E[(f[k],f[(k+1)%3])].append(i)
und=collections.defaultdict(list)
for (x,y),l in E.items(): und[(min(x,y),max(x,y))]+=[(x,y)]*len(l)
bord=[k for k,l in und.items() if len(l)==1]; multi=[k for k,l in und.items() if len(l)>2]; meme=[k for k,l in und.items() if len(l)==2 and l[0]==l[1]]
near=lambda k: np.linalg.norm((P[k[0]]+P[k[1]])/2-cr)<4.5
print("aretes de bord (total %d, pres prise %d) ; multiples pres %d ; orientation incoherente pres %d"%(len(bord),sum(map(near,bord)),sum(map(near,multi)),sum(map(near,meme))))
# boucles de bord pres de la prise : longueur et position
adj=collections.defaultdict(set)
for x,y in bord: adj[x].add(y); adj[y].add(x)
seen=set()
for s in adj:
    if s in seen: continue
    st=[s]; comp=[]; seen.add(s)
    while st:
        i=st.pop(); comp.append(i)
        for j in adj[i]:
            if j not in seen: seen.add(j); st.append(j)
    Q=P[comp]
    d=np.linalg.norm(Q-cr,axis=1).min()
    if d<6: print("  boucle bord : %d pts, min dist au creux %.1f po, boite min %s max %s"%(len(comp),d,Q.min(0).round(2),Q.max(0).round(2)))
# T-jonctions : sommet de bord pose sur une arete de bord
bv=np.array(sorted({i for k in bord if near(k) for i in k})); be=np.array([k for k in bord if near(k)])
tj=[]
if len(bv):
    A=P[be[:,0]]; B=P[be[:,1]]; u=B-A; L2=(u*u).sum(1)
    for i in bv:
        t=np.clip(((P[i]-A)*u).sum(1)/L2,0,1); d=np.linalg.norm(A+t[:,None]*u-P[i],axis=1)*IN; d[(be==i).any(1)]=9e9; m=d.min()
        if m<0.3: tj.append((float(m),i))
tj.sort()
print("sommets de bord a moins de 0,3 mm d'une autre arete de bord (fente fine / jonction en T) : %d"%len(tj)); print("   ", [(round(m,4),P[i].round(2).tolist()) for m,i in tj[:6]])
# plis d'ombrage : normales differentes au meme point
acc=collections.defaultdict(list)
for i,f in enumerate(F.tolist()):
    if not pres[i] or a[i]<1e-3: continue
    for k in range(3): acc[f[k]].append(CN[i,k]/np.linalg.norm(CN[i,k]))
br=[]
for v,l in acc.items():
    l=np.array(l); c=np.clip(l@l.T,-1,1).min(); d=np.degrees(np.arccos(c))
    if d>5: br.append((d,v))
br.sort(reverse=True); print("points a normales multiples >5 deg : %d"%len(br), [(round(d,1),P[v].round(2).tolist()) for d,v in br[:8]])
# angles diedres entre faces voisines
di=[]
for k,l in und.items():
    if len(l)!=2 or not near(k): continue
    fs=E.get((k[0],k[1]),[])+E.get((k[1],k[0]),[])
    if len(fs)!=2 or a[fs[0]]<1e-2 or a[fs[1]]<1e-2: continue
    d=np.degrees(np.arccos(np.clip(n[fs[0]]@n[fs[1]],-1,1))); di.append((d,k,fs))
dd=np.array([d for d,_,_ in di]); print("diedres : n %d, p50 %.1f p99 %.1f max %.1f ; >10 deg %d ; >25 deg %d"%(len(dd),np.median(dd),np.percentile(dd,99),dd.max(),(dd>10).sum(),(dd>25).sum()))
h=[(d,((P[k[0]]+P[k[1]])/2)) for d,k,_ in di if d>12]; h.sort(key=lambda t:-t[0])
print("   plus vifs :",[(round(d,1),p.round(2).tolist()) for d,p in h[:10]])
pickle.dump(dict(P=P,F=F,n=n,a=a,CN=CN),open(C+"haut.pkl","wb"))
