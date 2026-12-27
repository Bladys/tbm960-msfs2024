# jeu de la levre avec les pieces fixes pendant l'ouverture : baguette du bout et volume moule
exec(open("H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte_pilote/travail/charge.py").read().replace("avion/src/fuselage","porte_pilote/travail/creux/src/fuselage"))
import mouvement_fus as MV2, inspect
D=dict(np.load("avant.npz")); D.update(np.load("coque.npz")); FIX=[k[:-2] for k in D if k.endswith("|V") and (":" in k or k[:-2] in ("PP_HABILLAGE_CLAIR","PP_GACHES","PP_CADRE","PP_CADRE_JOINT"))]
es=np.linspace(0,1,401); Ms=[np.array(MV2.etat(pilote=e)["PORTE_PILOTE"]) for e in es]; an=np.array([math.degrees(math.acos(min(1,max(-1,(np.trace(m[:3,:3])-1)/2)))) for m in Ms])
rng=np.random.default_rng(0); F_P=[];F_N=[]
for n in FIX:
    V,T_=D[n+"|V"],D[n+"|T"]
    if not len(T_): continue
    t=V[T_]; k=(t.max(1)>[17,8,-146]).all(1)&(t.min(1)<[26,30,-111]).all(1); t=t[k]
    if not len(t): continue
    a=np.linalg.norm(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]),axis=1)/2+1e-9; m=int(min(250000,a.sum()*1500)+50); i=rng.choice(len(t),m,p=a/a.sum()); u=rng.random((m,2)); b=u.sum(1)>1; u[b]=1-u[b]; p=t[i,0]+(t[i,1]-t[i,0])*u[:,:1]+(t[i,2]-t[i,0])*u[:,1:]; k=(p>[17,8,-146]).all(1)&(p<[26,30,-111]).all(1); F_P.append(p[k]); F_N+= [n]*k.sum()
F_P=np.concatenate(F_P); F_N=np.array(F_N); print("points fixes",len(F_P))
# grille de hachage
H_=.35; dic={}
for j,c in enumerate(map(tuple,np.floor(F_P/H_).astype(int))): dic.setdefault(c,[]).append(j)
dic={k:np.array(v) for k,v in dic.items()}; off=[(a,b,c) for a in (-1,0,1) for b in (-1,0,1) for c in (-1,0,1)]
def dist(Q):
    d=np.full(len(Q),9.0); w=np.full(len(Q),-1)
    C_=np.floor(Q/H_).astype(int); u,inv=np.unique(C_,axis=0,return_inverse=True); inv=inv.ravel()
    for a,c in enumerate(u):
        J=[dic[t] for t in (tuple(c+o) for o in off) if t in dic]
        if not J: continue
        J=np.concatenate(J); k=np.nonzero(inv==a)[0]; m=((Q[k][:,None]-F_P[J])**2).sum(2); j=m.argmin(1); d[k]=np.sqrt(m[np.arange(len(k)),j]); w[k]=J[j]
    return d,w
# points de la porte : baguette + bord du volume
cap={}
P.coque=lambda G,*a,**k: cap.setdefault("G",np.asarray(G)); P.bord_levre(); G=cap["G"]; S_=[float(v) for v in np.r_[71.0,71.4,71.8,72.2,72.6,73.0,73.4,73.8,74.3,74.9,75.6,np.arange(76.6,88.5,1.9),88.9,89.5,90.0,90.5,91.0,91.5,92.0,92.5,93.0,93.4,93.8,94.2,94.6]]
print(G.shape)
Q=[];QS=[]
G2=np.concatenate([G,(G+np.roll(G,-1,1))/2],1)
for i,s in enumerate(S_): Q.append(G2[i]); QS+= [s]*len(G2[i])
for s in np.arange(60,106,.5):          # contour exterieur du champ
    q,w,_=au([s]); e=np.arange(-2.4,1.6,.04); d=np.arange(-3.7,-1.2,.04); E,Dd=np.meshgrid(e,d,indexing="ij"); X=K.point(np.repeat(q,E.size,0)+E.ravel()[:,None]*w,Dd.ravel()); f=f_haut(X); g=np.abs(f)<.022; Q.append(X[g]); QS+=[s]*g.sum()
Q=np.concatenate(Q); QS=np.array(QS); nb=len(G2)*G2.shape[1]
D_=[]
for a in (0,.25,.5,1,1.5,2,3,4,6,8,12,20,35,60,90,119):
    M=Ms[min(int(np.searchsorted(an,a)),400)]; d,w=dist(Q@M[:3,:3].T+M[:3,3]); D_.append((d,w))
dm=np.stack([d for d,_ in D_]); ia=dm.argmin(0); A_=(0,.25,.5,1,1.5,2,3,4,6,8,12,20,35,60,90,119)
print("s : jeu ferme / jeu mini en ouvrant (angle, piece, point e d)")
for s in np.unique(QS):
    k=np.nonzero(QS==s)[0]; j=k[dm[:,k].min(0).argmin()]; j0=k[dm[0,k].argmin()]; r=REL(Q[j][None])[:,0]
    if dm[:,j].min()<.4: print("%.1f  %.3f  %.3f  %s deg %s  e %.2f d %.2f %s"%(s,dm[0,j0],dm[:,j].min(),A_[ia[j]],F_N[D_[ia[j]][1][j]],r[3],r[2],"baguette" if j<nb else ""))
