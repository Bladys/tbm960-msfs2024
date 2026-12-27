exec(open("com.py").read()); exec(open("gl.py").read())
exec("def pt_tri"+open("sec.py").read().split("def pt_tri")[1].split("cen=tOV")[0])
d=Doc("TBM960_TABLETTE_LOD0.gltf")
s_=np.load("saillie_v.npy"); vb=s_[0].astype(int); D=s_[1]
PV=V[np.load("pv.npy")]; EV=R["PP_ETIQUETTE_PRISE"]["v"]
tr=cKDTree(PV)
G=V[T]; 
def sem(t,n=5):
    w=np.array([(i,j,n-i-j) for i in range(n+1) for j in range(n+1-i)])/n
    return (t.transpose(0,2,1)@w.T).transpose(0,2,1).reshape(-1,3)
for p in [0,.05,.1,.2,.3,.4,.5,.6,.7,.8,.9,.95,1.0]:
    best=(1e9,"")
    for n,m,t in d.mailles({"TAB_CORPS":p,"TAB_GRIFFES":p,"TAB_PORTE":0}):
        if "ZONE" in n: continue
        lo,hi=t.reshape(-1,3).min(0),t.reshape(-1,3).max(0)
        if (lo>PV.max(0)+2).any() or (hi<PV.min(0)-2).any(): continue
        # plus petite distance points du bossage -> triangles de la tablette
        ct=cKDTree(t.mean(1)); 
        dd,ix=cKDTree(sem(t,6)).query(PV); k=np.argsort(dd)[:300]
        for i in k:
            nb=np.atleast_1d(ct.query(PV[i],min(80,len(t)))[1]); x=pt_tri(PV[i],t[nb]).min()*MM
            if x<best[0]: best=(x,n+" "+m)
    print("tablette position %3d %% : distance mini au bossage %s"%(p*100,("%.1f mm (%s)"%best) if best[0]<1e8 else "> 50 mm"))
