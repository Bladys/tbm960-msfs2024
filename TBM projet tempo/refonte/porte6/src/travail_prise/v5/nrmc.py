# ecart normales livrees / normales du maillage (soude a 0,003 mm, ponderees par l'aire), creux et ebrasement ; triangles, plus petite aire, angle entre faces
import sys; import numpy as np, pieces6_prise as PR; from scipy.spatial import cKDTree; from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
for a,b in (eval(sys.argv[1]) if len(sys.argv)>1 else {}).items(): setattr(PR,a,b)
def lab(V): W=cKDTree(V*25.4).query_pairs(.003,output_type="ndarray"); return connected_components(coo_matrix((np.ones(len(W)),(W[:,0],W[:,1])),(len(V),len(V))),directed=False)[1]
U=lambda v: v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-15)
def ctl(nom,V,T,N,sel=None):
    P=V[T]*25.4; g=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); l=lab(V); acc=np.zeros((l.max()+1,3)); [np.add.at(acc,l[T[:,k]],g) for k in range(3)]; acc=U(acc); d=np.degrees(np.arccos(np.clip((U(N)[T]*acc[l[T]]).sum(2),-1,1))); E={}; fn=U(g)
    sel=np.ones(len(T),bool) if sel is None else sel; f=np.degrees(np.arccos(np.clip((U(N)[T]*fn[:,None]).sum(2),-1,1)))
    for i,t in enumerate(l[T].tolist()):
        for k in range(3): E.setdefault(tuple(sorted((t[k],t[(k+1)%3]))),[]).append(i)
    di=np.array([np.degrees(np.arccos(np.clip(fn[a[0]]@fn[a[1]],-1,1))) for a in E.values() if len(a)==2 and sel[a[0]] and sel[a[1]]]); L=np.linalg.norm(P-np.roll(P,1,1),axis=2); ar=np.linalg.norm(g,axis=1)/2
    print("%s : %d tri, aire mini %.4f mm2, allongement max %.0f ; livree/maillage med %.1f p99 %.1f max %.1f deg, coins >5 %d >12 %d ; livree/face max %.1f ; entre faces p99 %.1f max %.1f ; bords ouverts %d"%(nom,sel.sum(),ar[sel].min(),(L.max(1)**2/ar/2)[sel].max(),np.median(d[sel]),np.percentile(d[sel],99),d[sel].max(),(d[sel]>5).sum(),(d[sel]>12).sum(),f[sel].max(),np.percentile(di,99),di.max(),sum(len(a)==1 for a in E.values())))
    return d
if __name__=="__main__":
    r=PR.creux(); m=r[2]+r[3]; ctl("creux",m.V,m.triangles(),m.N); ctl("fond",r[3].V,r[3].triangles(),r[3].N)
    e=PR.ebrasement(); T=e.triangles(); C=cKDTree(m.V).query(e.V[T].mean(1))[0]; ab=PR._ab(e.V); prof=PR._ab(e.V[T].mean(1))[:,2]
    ctl("tout",e.V,T,e.N); g=cKDTree(m.V); dc=np.array([g.query(e.V[T[:,k]])[0] for k in range(3)]).max(0)*25.4<.003; d=ctl("creux dans l'ebrasement",e.V,T,e.N,dc)
    x=PR.K.C("vitre_porte").proche(PR.K.vers_carte(e.V)[0])[0]-PR.XC; b=~dc&(abs(x[T].mean(1))<130); ctl("bossage hors creux",e.V,T,e.N,b)
    h=np.argwhere((d>5)&dc[:,None]); a=ab[T[h[:,0],h[:,1]]]; q=np.unique(np.round(np.c_[a,d[h[:,0],h[:,1]]],1),axis=0); print("coins du creux > 5 deg (long, travers, enfoncement, ecart):",q[:14].tolist())
    h=np.argwhere((d>5)&b[:,None]); vv=e.V[T[h[:,0],h[:,1]]]; z=-PR.K.vers_carte(vv)[1]; q=np.unique(np.round(np.c_[x[T[h[:,0],h[:,1]]],z,d[h[:,0],h[:,1]]],0),axis=0); print("bossage > 5 deg (x, prof, ecart): %d sommets ; a plus de 3 mm sous la face :"%len(q),q[q[:,1]>3][:20].tolist())
