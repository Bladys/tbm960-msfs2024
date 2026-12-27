import sys; sys.path.insert(0,"travail"); exec(open("travail/tapis2.py",encoding="utf-8").read().split("h=n[:,1]>.95; V=")[0])
h=np.where(n[:,1]>.95)[0]; G={}
for t in h:
    S=np.c_[P[F[t]][:,[0,2]],np.ones(3)]
    if abs(np.linalg.det(S))<1e-5: continue
    m=np.linalg.solve(S,U[F[t]]); G.setdefault(tuple(m.round(3).ravel()),[]).append(t)
al=np.asarray(Image.open("travail/jeu/texture/CKP_COQUE_ALBD.png").convert("RGB")).astype(float); co=np.asarray(Image.open("travail/jeu/texture/CKP_COQUE_COMP.png").convert("RGB")).astype(float)
R=[]
for k,T_ in sorted(G.items(),key=lambda e:-len(e[1])):
    if len(T_)<4: continue
    V=np.unique(F[T_]); S=np.c_[P[V][:,[0,2]],np.ones(len(V))]; M,*_=np.linalg.lstsq(S,U[V],rcond=None); e=np.abs(S@M-U[V]).max()*4096
    print(len(T_),"ecart px %.2f"%e,"x",P[V][:,0].min().round(3),P[V][:,0].max().round(3),"z",P[V][:,2].min().round(3),P[V][:,2].max().round(3),"M",M.round(4).tolist())
    if e>1: continue
    tr=[np.linalg.inv(np.c_[P[F[t]][:,[0,2]],np.ones(3)].T) for t in T_]
    for x in np.arange(-.5,.5,.02):
        for z in np.arange(-3.8,-2.5,.03):
            g=np.stack(np.meshgrid(np.linspace(x-.053,x+.053,9),np.linspace(z-.135,z+.135,15)),-1).reshape(-1,2); d=np.zeros(len(g),bool)
            for q in tr: d|=((q@np.c_[g,np.ones(len(g))].T)>-.003).all(0)
            if d.all():
                a=np.c_[g,np.ones(len(g))]@M; c=[]
                for im in (al,co):
                    u0,u1=a[:,0].min()*4096,a[:,0].max()*4096; v0,v1=a[:,1].min()*4096,a[:,1].max()*4096; w=im[int(v0):int(v1)+1,int(u0):int(u1)+1]; c+=[w.mean((0,1)).round(1).tolist(),w.std((0,1)).round(1).tolist()]
                R.append((abs(x)+abs(z+3.07),round(x,3),round(z,3),c,k))
R.sort(key=lambda r:r[0]); print(len(R)); [print(r[:4]) for r in R[:12]]
