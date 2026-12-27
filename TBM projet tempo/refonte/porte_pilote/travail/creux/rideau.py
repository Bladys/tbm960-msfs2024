# bord de la coque (et des pieces fixes) projete le long du mouvement d'ouverture sur la profondeur DREF : enveloppe interieure, dans le plan (s, e)
exec(open("H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte_pilote/travail/charge.py").read().replace("avion/src/fuselage","porte_pilote/travail/creux/src/fuselage"))
import mouvement_fus as MV2; DREF=-2.85
D=dict(np.load("avant.npz")); D.update(np.load("coque.npz")); FIX=[k[:-2] for k in D if k.endswith("|V") and (k.startswith(("coque:","plafond:")) or k[:-2] in ("PP_HABILLAGE_CLAIR","PP_GACHES","PP_CADRE","PP_CADRE_JOINT"))]
es=np.linspace(0,1,401); Ms=[np.array(MV2.etat(pilote=e)["PORTE_PILOTE"]) for e in es]; an=np.array([math.degrees(math.acos(min(1,max(-1,(np.trace(m[:3,:3])-1)/2)))) for m in Ms]); M2=Ms[int(np.searchsorted(an,2.0))]
def inv(P): return REL(P)
rng=np.random.default_rng(0)
def ech(n,N=400000):
    V,T=D[n+"|V"],D[n+"|T"]
    if not len(T): return np.zeros((0,3))
    t=V[T]; k=(t.max(1)>[17,14,-140]).all(1)&(t.min(1)<[26,30,-112]).all(1); t=t[k]
    if not len(t): return np.zeros((0,3))
    a=np.linalg.norm(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]),axis=1)+1e-9; m=int(min(N,max(200,a.sum()/2*4000))); i=rng.choice(len(t),m,p=a/a.sum()); u=rng.random((m,2)); u[u.sum(1)>1]=1-u[u.sum(1)>1]; return np.concatenate([t[i,0]+(t[i,1]-t[i,0])*u[:,:1]+(t[i,2]-t[i,0])*u[:,1:],V[np.unique(T[k])]])
R={}
for n in FIX:
    P_=ech(n)
    if not len(P_): continue
    r=REL(P_); k=(r[2]<-1.6)&(r[2]>-4.2)&(np.abs(r[3])<2.2); P_=P_[k]
    if not len(P_): continue
    # deplacement de la piece fixe dans le repere de la porte : inverse
    Pi=np.linalg.inv(M2); Q=P_@Pi[:3,:3].T+Pi[:3,3]; r0,r1=REL(P_),REL(Q); dd=r1[2]-r0[2]; kq=(r1[:2]-r0[:2])/dd; q=r0[:2]+(DREF-r0[2])*kq; R[n]=(q.T,r0[2],kq.T)
# (s, e) du point projete
def se(q):
    i=np.concatenate([((g[:,None]-CF)**2).sum(2).argmin(1) for g in np.array_split(q,1+len(q)//4000)]); e=T.distance(q,CE)*np.where(T.dedans(q,CE),-1,1); return LS[i],e
env={}
for n,(q,d0,kq) in R.items():
    s,e=se(q); b=np.round(s/.1).astype(int)
    for bb in range(610,1060):
        k=b==bb
        if k.any():
            j=np.nonzero(k)[0][e[k].argmin()]
            if e[j]<env.get(bb,(9,))[0]: env[bb]=(e[j],n,d0[j],q[j],kq[j])
for bb in list(range(610,800,2))+list(range(800,1060,10)):
    if bb in env: v=env[bb]; print("%.1f e* %.3f d %.2f %s q %s k %s"%(bb/10,v[0],v[2],v[1],v[3].round(2),v[4].round(3)))
np.savez("rideau.npz",s=np.array(sorted(env))/10,e=np.array([env[b][0] for b in sorted(env)]),d=np.array([env[b][2] for b in sorted(env)]),q=np.array([env[b][3] for b in sorted(env)]),k=np.array([env[b][4] for b in sorted(env)]))
