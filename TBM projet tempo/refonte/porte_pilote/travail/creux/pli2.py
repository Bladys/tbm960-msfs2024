exec(open("H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte_pilote/travail/charge.py").read().replace("avion/src/fuselage","porte_pilote/travail/creux/src/fuselage"))
_n2=P._n2
for s in (74,76,78,84):
    q,w,_=au([s]); e=np.arange(-3.0,.2,.02); X=K.point(q+e[:,None]*w,-3.4); n=K.normale(np.repeat(q,len(e),0))
    for _ in range(12): g=C.gradient(f_haut,X,.01); X=X-np.clip(f_haut(X),-.1,.1)[:,None]*g
    N=_n2(C.gradient(f_haut,X,.012)); a=np.degrees(np.arccos(np.clip((N[1:]*N[:-1]).sum(1),-1,1))); k=np.nonzero(a>1.2)[0]; r=REL(X); ch,fa,dos=tronc(r,True); 
    print("s",s,[(round(float(r[3][i]),2),round(float(r[4][i]),2),round(float(a[i]),1),"ch%.2f q%.2f"%(ch[i],paroi_m(X[i:i+1],r[:,i:i+1])[0])) for i in k][:30])
