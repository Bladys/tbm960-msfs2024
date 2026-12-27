import sys; sys.path.insert(0,sys.argv[2]); import mes,numpy as np; K=mes.K; np.set_printoptions(precision=2,suppress=True)
D={d["nom"]:d["p"] for d in K.sieges_passagers()}; p=D["CABINE_CEINTURES_PASSAGERS"]; T,F=mes.tris(p); c=p.v[T].mean(1)
for ce in ((16.2,-1.5,-231.5),(18.5,-4.3,-182.6)):
    m=np.linalg.norm(c-np.array(ce),axis=1)<1.3
    for i in np.nonzero(m)[0]: A,B,C=p.v[T[i]]; n=np.cross(B-A,C-A); print(F[i],p.m[F[i]],"aire %.2f"%(np.linalg.norm(n)/2),"n",n/np.linalg.norm(n),"c",c[i])
    print()
