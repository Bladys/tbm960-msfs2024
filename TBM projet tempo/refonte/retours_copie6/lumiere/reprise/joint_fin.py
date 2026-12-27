# joint_fin.py <essai>... [detail] : joints CKP_COQUE / TBM960_* vus dans l'avion (points de joint_geo.npz, vues serrees). Critere du cahier par ENDROIT : medianes du rouge de 8 a 30 mm de part et d'autre, meme orientation ; plus le profil par tranches de 3 mm.
import sys, os, numpy as np
from PIL import Image; from scipy.spatial import cKDTree; from scipy import ndimage as ND; Image.MAX_IMAGE_PIXELS=None
T="H:/TBM 980/TBM 960/TBM projet tempo/"; L=T+"refonte/retours_copie6/lumiere/"; ZO=("pare-brise","montant","pieds","sol","plafond")
def geo():
    d=np.load(L+"reprise/joint_geo.npz"); G={k:d[k] for k in ("P","N","U","M","J","comp")}; P,N,M,J,comp=[G[k] for k in ("P","N","M","J","comp")]; ck=np.char.startswith(comp,"CKP_COQUE")[M]; t=cKDTree(P); Q=[]
    for q in J[np.unique(np.round(J/.02).astype(int),axis=0,return_index=True)[1]]:
        i=np.array(t.query_ball_point(q,.045)); 
        if len(i)<40: continue
        i0=i[np.argsort(np.linalg.norm(P[i]-q,axis=1))[:25]]; best=None
        for n in N[i0[::5]]:                    # le joint d'un rebord a plusieurs orientations : celle qui voit les deux cotes
            g=i[((N[i]@n)>.85)&(np.abs((P[i]-q)@n)<.008)]; r=np.linalg.norm(P[g]-q,axis=1); b=g[(r>.008)&(r<.030)]; s=min(ck[b].sum(),(~ck[b]).sum())
            if best is None or s>best[0]: best=(s,n,g,b)
        s,n,g,b=best
        if s<8: continue
        y=np.where(ck[g],1.,-1.); X=P[g]-q; X=X-np.outer(X@n,n); C=np.cov(X.T)+np.eye(3)*1e-7; w=np.linalg.solve(C,X[y>0].mean(0)-X[y<0].mean(0)); w-=n*(w@n); w/=np.linalg.norm(w); s=X@w; s-=(np.quantile(s[y>0],.03)+np.quantile(s[y<0],.97))/2; lat=np.abs(X@np.cross(n,w))<.014; a=q[2]/.0254
        moq=np.char.startswith(comp[M[b]],"TBM960_MOQUETTE").any(); zo="sol" if moq else "montant" if q[1]>.5 and abs(q[0])<.06 and a>-124 else "pare-brise" if q[1]>.5 and a>-133 else "pieds" if q[1]<.1 else "plafond"; Q.append((zo,q,b[ck[b]],b[~ck[b]],g,y,s,lat))
    # couleur vue de part et d'autre (meme regle que ombres.py : moins de 30 % d'ecart) : deux couleurs differentes ne font pas une cassure d'ombre
    B=np.full((len(P),3),.5); U=G["U"]
    for c in np.unique(d["alb"][M]):
        k=d["alb"][M]==c
        if c: a=np.asarray(Image.open(T+"cockpit_d/integration/final/projet/texture/"+c).convert("RGB")); h,w=a.shape[:2]; B[k]=a[(U[k,1]%1*h).astype(int)%h,(U[k,0]%1*w).astype(int)%w]/255.
    B*=d["fac"][M]; f=lambda q:(lambda x,y:np.abs(x-y).max()/max(x.max(),y.max(),.02))(np.median(B[q[2]],0),np.median(B[q[3]],0)); G["ecartes"]=[(q[0],(q[1]/.0254).round(1).tolist(),round(f(q),2)) for q in Q if f(q)>=.30]; G["Q"]=[q for q in Q if f(q)<.30]; return G
def lit(G,e):
    P,U,M,comp=[G[k] for k in ("P","U","M","comp")]; A=np.ones(len(P),np.float32)
    for c in np.unique(comp[M]):
        k=comp[M]==c; f=e.get(c) if isinstance(e,dict) else None
        if f is None: f=L+"essai/%s/%s"%(e if not isinstance(e,dict) else e.get("_","copie6"),c); f=f if os.path.exists(f) else T+"cockpit_d/integration/final/projet/texture/"+c
        a=np.asarray(Image.open(f).convert("RGB"))[...,0]/255. if isinstance(f,str) else f; h,w=a.shape; A[k]=ND.map_coordinates(a.astype(np.float32),[(U[k,1]%1)*h-.5,(U[k,0]%1)*w-.5],order=1,mode="nearest")
    return A
def prof(A,q,c):
    _,_,_,_,g,y,s,lat=q; r=[]
    for z in np.arange(0,.033,.003):
        k=lat&(y==c)&(s*c>=z)&(s*c<z+.003); r.append("%4.2f"%np.median(A[g][k]) if k.sum()>2 else "  . ")
    return " ".join(r)
def dit(nom,G,A,detail=False,zones=None):
    print("== %s : %d joints de meme couleur, %d d'une autre couleur ecartes"%(nom,len(G["Q"]),len(G["ecartes"]))); T_=[]
    for z in ZO+("tous",):
        r=[(abs(a-b)/max(a,b),a,b,q) for q in G["Q"] if z in (q[0],"tous") for a,b in ((float(np.median(A[q[2]])),float(np.median(A[q[3]]))),)]
        if r: x=np.array([v[0] for v in r]); print("  %-10s %3d joints | bandes 8-30 mm : median %4.1f %%, 90 %% sous %4.1f %%, au-dela de 10 %% : %3.0f %% | poste %.2f cabine %.2f"%(z,len(r),100*np.median(x),100*np.quantile(x,.9),100*(x>.1).mean(),np.median([v[1] for v in r]),np.median([v[2] for v in r])))
        if detail and z!="tous" and (zones is None or z in zones):
            for v in sorted(r,key=lambda v:tuple(v[3][1])): print("    x %5.1f y %5.1f a %6.1f %3.0f %% %.2f/%.2f poste %s | cabine %s"%(*(v[3][1]/.0254),100*v[0],v[1],v[2],prof(A,v[3],1),prof(A,v[3],-1)))
if __name__=="__main__":
    G=geo(); zs=[a[6:].split(",") for a in sys.argv if a.startswith("zones=")]
    for e in [a for a in sys.argv[1:] if a!="detail" and not a.startswith("zones=")]: dit(e,G,lit(G,e),"detail" in sys.argv,zs[0] if zs else None)
