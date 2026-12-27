exec(open("com.py").read()); exec(open("gl.py").read())
exec("def pt_tri"+open("sec.py").read().split("def pt_tri")[1].split("cen=tOV")[0])
d=Doc("TBM960_TABLETTE_LOD0.gltf")
G=V[T]
def croise(A,B):  # aretes de A qui percent B
    S=np.concatenate([A[:,[0,1]],A[:,[1,2]],A[:,[2,0]]]); o=S[:,0]; dd=S[:,1]-S[:,0]
    a=B[:,0]; e1=B[:,1]-a; e2=B[:,2]-a; n=0; pts=[]
    bl,bh=B.min(1),B.max(1); lo=np.minimum(S[:,0],S[:,1]); hi=np.maximum(S[:,0],S[:,1])
    for i in np.flatnonzero(((lo<=bh.max(0))&(hi>=bl.min(0))).all(1)):
        m=((bl<=hi[i])&(bh>=lo[i])).all(1)
        if not m.any(): continue
        h=np.cross(dd[i],e2[m]); det=(e1[m]*h).sum(1); ok=np.abs(det)>1e-12; f=np.where(ok,1/np.where(ok,det,1),0); s=o[i]-a[m]; u=f*(s*h).sum(1); q=np.cross(s,e1[m]); v=f*(q@dd[i]); t=f*(e2[m]*q).sum(1)
        g=ok&(u>1e-6)&(v>1e-6)&(u+v<1-1e-6)&(t>1e-6)&(t<1-1e-6)
        if g.any(): n+=1; pts.append(o[i]+dd[i]*t[g][0])
    return n,np.array(pts)
s_=np.load("saillie_v.npy"); vb=s_[0].astype(int); D=s_[1]
for n,m,t in d.mailles({"TAB_PORTE":0,"TAB_CORPS":1.0,"TAB_GRIFFES":1.0}):
    if "ZONE" in n: continue
    lo,hi=t.reshape(-1,3).min(0),t.reshape(-1,3).max(0)
    if (lo>G.reshape(-1,3).max(0)).any() or (hi<G.reshape(-1,3).min(0)).any(): print(n,"loin"); continue
    k,p=croise(t,G); k2,p2=croise(G,t)
    print(n,m,"aretes qui percent la garniture haute :",k,"+",k2, "" if not len(p) else (p.min(0).round(2),p.max(0).round(2)))
    if n=="TAB_SUPPORT":
        # ou est le point le plus proche
        pts=t.reshape(-1,3); pts=pts[(pts[:,1]>16)]
        tr=cKDTree(G.mean(1)); best=(1e9,None)
        dd_,_=cKDTree(V[np.unique(T)]).query(pts); 
        for i in np.argsort(dd_)[:400]:
            nb=tr.query(pts[i],60)[1]; x=pt_tri(pts[i],G[nb]); j=x.argmin()
            if x[j]*MM<best[0]: best=(x[j]*MM,pts[i],nb[j])
        x,P,j=best; vit=K.C("vitre_porte"); c=np.load("axes.npy")[0]; lc=vit.proche(K.vers_carte(c[None])[0])[0][0]
        print("  point du support le plus proche de la garniture : %.1f mm en H %s ; abscisse x %+.0f mm du milieu du creux ; triangle %s"%(x,P.round(2),vit.proche(K.vers_carte(P[None])[0])[0][0]-lc,"creux" if j in set(ic) else "ebrasement"))
