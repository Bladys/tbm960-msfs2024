exec(open("H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte_pilote/travail/charge.py").read().replace("avion/src/fuselage","porte_pilote/travail/creux/src/fuselage"))
D=np.load("mp.npz"); rng=np.random.default_rng(0)
for k in [k[:-2] for k in D if k.endswith("|V")]:
    V,T=D[k+"|V"],D[k+"|T"]; t=V[T]; a=np.linalg.norm(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]),axis=1)+1e-9; m=20000; i=rng.choice(len(t),m,p=a/a.sum()); u=rng.random((m,2)); b=u.sum(1)>1; u[b]=1-u[b]; p=t[i,0]+(t[i,1]-t[i,0])*u[:,:1]+(t[i,2]-t[i,0])*u[:,1:]
    f6=P.f_bas(p,6); f=P.f_bas(p); j=f6.argmin(); g=f6<.03; print("%-22s sans entaille %.3f en %s ; avec %.3f %s"%(k,f6[j],p[j].round(2),f.min(), "zone %s %s"%(p[g].min(0).round(2),p[g].max(0).round(2)) if g.any() else ""))
for a in (-128,-126,-124,-122.5,-121,-120,-119,-118,-117,-116.5):
    print("a",a)
    for y in np.arange(-8.0,-12.6,-.4):
        x=np.arange(17,27,.02); X=np.c_[x,np.full(len(x),y),np.full(len(x),a)]; f=P.f_bas(X,6)<0; g=np.nonzero(np.diff(f.astype(int)))[0]; f2=P.f_bas(X)<0; g2=np.nonzero(np.diff(f2.astype(int)))[0]
        if len(g) : print("   y %.1f sans %s  avec %s"%(y,x[g].round(2).tolist(),x[g2].round(2).tolist()))
