exec(open("com.py").read()); exec(open("gl.py").read())
exec("def pt_tri"+open("sec.py").read().split("def pt_tri")[1].split("cen=tOV")[0])
M_=pickle.load(open("meca.pkl","rb"))
FIXE_M={"PP_CADRE","PP_CADRE_JOINT","PP_CADRE_VIS","PP_FERRURES_CADRE","PP_HABILLAGE_CLAIR","PP_HABILLAGE_GRIS","PP_SEUIL","PP_GACHES","PP_BAGUE_PICOTS"}
F=[]; N=[]
for n,o in R.items():
    if o["g"]=="FUSELAGE": t=o["v"][o["tv"]]; F.append(t); N+=[n]*len(t)
for n,o in M_.items():
    if n in FIXE_M: t=o["v"][o["tv"]]; F.append(t); N+=[n]*len(t)
for f in ("TBM960_COCKPIT_LOD0.gltf","TBM960_POSTE_LOD0.gltf"):
    d=Doc(f)
    for n,m,t in d.mailles():
        if any(k in n.upper() for k in ("COQUE","COLLISION","ZONE","OCCULT")) or "PRISE" in m or "COLLISION" in m: continue
        lo,hi=t.reshape(-1,3).min(0),t.reshape(-1,3).max(0)
        if hi[0]<14: continue
        F.append(t); N+=[n]*len(t)
F=np.concatenate(F); N=np.array(N)
g=(F.max(1)[:,0]>15)&(F.min(1)[:,0]<50)&(F.max(1)[:,2]<-60)&(F.min(1)[:,2]>-160); F=F[g]; N=N[g]
print("triangles fixes",len(F), sorted(set(N))[:60])
def sem(t,n):
    w=np.array([(i,j,n-i-j) for i in range(n+1) for j in range(n+1-i)])/n
    return (t.transpose(0,2,1)@w.T).transpose(0,2,1).reshape(-1,3)
# seme fin des triangles fixes (pas ~ 4 mm)
P=F*25.4; ed=np.maximum.reduce([np.linalg.norm(P[:,i]-P[:,(i+1)%3],axis=1) for i in range(3)])
pts=[];idx=[]
nsub=np.clip(np.ceil(ed/5).astype(int),1,40)
for n in np.unique(nsub):
    s=np.flatnonzero(nsub==n); x=sem(F[s],n); pts.append(x); idx.append(np.repeat(s,len(x)//len(s)))
pts=np.concatenate(pts); idx=np.concatenate(idx); tree=cKDTree(pts)
PV=V[np.load("pv.npy")]; EV=R["PP_ETIQUETTE_PRISE"]["v"]; PV=np.r_[PV,EV]
glob=(1e9,)
for t in np.linspace(0,1,101):
    Q=K.ouvre(PV,t) if t else PV
    dd,i=tree.query(Q,distance_upper_bound=20/MM if True else np.inf)
    k=np.argsort(dd)[:60]; best=(np.inf,None)
    for j in k:
        if not np.isfinite(dd[j]): break
        cand=np.unique(idx[tree.query(Q[j],24)[1]]); x=pt_tri(Q[j],F[cand]); a=x.argmin()
        if x[a]*MM<best[0]: best=(x[a]*MM,N[cand[a]],Q[j])
    if best[0]<glob[0]: glob=(best[0],t,best[1],best[2])
    if round(t*100)%10==0: print("porte %3d %% : mini %s"%(round(t*100), "%.1f mm (%s)"%(best[0],best[1]) if best[1] is not None else "> 20 mm"))
print("global : %s"%(("%.1f mm a %d %% avec %s en %s"%(glob[0],round(glob[1]*100),glob[2],glob[3].round(1))) if len(glob)>1 else "> 20 mm"))
