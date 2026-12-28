import sys; sys.argv=["x"]; src=open("refonte/retours_copie8/porte/releve.py",encoding="utf-8").read(); exec(src[:src.index("import peau as K")]); import pieces6_prise as PR, peau as K; IN=25.4
m,l,x,n=PR._ordinaire(1); G=m.V.reshape(12,n+1,3)[:, :n]; ix=np.flatnonzero((x>230)&(x<560)); A=G[:,ix]; s=np.r_[np.zeros((1,len(ix))),np.cumsum(np.linalg.norm(np.diff(A,axis=0),axis=2),0)]*IN
Q=np.stack([A[:-1,:-1],A[:-1,1:],A[1:,1:],A[1:,:-1]],2).reshape(-1,4,3); P=np.concatenate([Q[:,[0,1,2]],Q[:,[0,2,3]]]); 
w1=np.load(D+"cale3_0.npy"); z1=lambda X,Y:(300+X/1.7,620+Y/1.7)
S={"fente":[(140,185),(163,200),(172,235),(180,265),(205,325),(238,385)],"dehors":[(160,145),(230,146),(300,150),(335,260),(385,350),(430,420)],"dedans":[(195,240),(240,238),(290,238),(330,330),(400,420)],"joint":[(100,170),(200,340),(300,520)]}
for k,L in S.items():
    for X,Y in L:
        p=tir(w1,*z1(X,Y))
        if not np.isfinite(p).all(): print(k,X,Y,"hors"); continue
        b=(9e9,)
        for a in np.linspace(0,1,13):
            C=A[:,:-1]*(1-a)+A[:,1:]*a
            for c in np.linspace(0,1,13): q=C[:-1]*(1-c)+C[1:]*c; d=np.linalg.norm(q-p,axis=2); j,i=np.unravel_index(d.argmin(),d.shape); b=min(b,(d[j,i]*IN,x[ix[i]]*(1-a)+x[ix[i+1]]*a,s[j,i]*(1-c)+s[j+1,i]*c))
        print(k,X,Y,"ecart %.1f x %.0f s %.1f"%b)
