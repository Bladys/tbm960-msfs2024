exec(open("H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte_pilote/travail/charge.py").read().replace("avion/src/fuselage","porte_pilote/travail/creux/src/fuselage"))
R0=REL(np.zeros((1,3))); t=P._REL[0]
for i in range(0,len(LV0),max(1,len(LV0)//60)):
    p=CV0[i]; s=LV0[i]; 
    # direction sortante de la glace : gradient de w
    G=np.array([[p[0]+d,p[1]] for d in (.3,-.3)]+[[p[0],p[1]+d] for d in (.3,-.3)]); w=t.lit2(t.t2b,G)[:,1]; n=np.array([w[0]-w[1],w[2]-w[3]]); n/=np.linalg.norm(n)
    x=p+np.arange(0,5,.05)[:,None]*n; D=t.lit2(t.t2b,x)[:,7].astype(float); X=K.point(x,D); r=REL(X); q=paroi(r); ww=r[4]; j=np.nonzero(q>0)[0]; L=ww[j.max()] if len(j) else -1
    m=ww>L+.9; k=np.argmax(np.where(m,q,-9)); print("%.1f crete w %.2f ; q au-dela : max %.2f a w %.2f ; q(w=3.15) %.2f"%(s,L,q[k],ww[k],q[np.abs(ww-3.1).argmin()]), end=" | " if i%2 else "\n")
