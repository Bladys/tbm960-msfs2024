from gl import *
# la face qui porte le logo (devant) : signe z de la normale par niveau, pour les deux versions
for l in range(5):
    g=G('HELICE',l)
    for p in g.prims(dict(PROPELLER_PITCH=0.6)):
        if p['mat'] not in('TBM960_HELICE','TBM960_HELICE_ROTATION'): continue
        P,I,uv,N=p['P'],p['I'],p['uv'],p['N'];r=np.hypot(P[:,0],P[:,1]);m=(r[I]>0.55).all(1)
        c=np.cross(P[I[:,1]]-P[I[:,0]],P[I[:,2]]-P[I[:,0]]);a=np.linalg.norm(c,axis=1);av=m&(c[:,2]>0);ar=m&(c[:,2]<0)
        # position z moyenne des faces avant et arriere : la face tournee vers l'avant doit etre devant
        cen=P[I].mean(1)
        print('LOD%d %s %s : tri avant %d (uv u %.3f..%.3f v %.3f..%.3f z moy %.4f), arriere %d (uv u %.3f..%.3f v %.3f..%.3f z moy %.4f)'%(l,p['noeud'],p['mat'],av.sum(),*(np.r_[uv[I[av]].reshape(-1,2).min(0)[0],uv[I[av]].reshape(-1,2).max(0)[0],uv[I[av]].reshape(-1,2).min(0)[1],uv[I[av]].reshape(-1,2).max(0)[1]]),np.average(cen[av][:,2],weights=a[av]),ar.sum(),*(np.r_[uv[I[ar]].reshape(-1,2).min(0)[0],uv[I[ar]].reshape(-1,2).max(0)[0],uv[I[ar]].reshape(-1,2).min(0)[1],uv[I[ar]].reshape(-1,2).max(0)[1]]),np.average(cen[ar][:,2],weights=a[ar])))
