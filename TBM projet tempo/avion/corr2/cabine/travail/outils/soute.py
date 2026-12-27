import sys; sys.path.insert(0,sys.argv[2]); import mes,numpy as np; K=mes.K
p=K.soute()[0]
c=lambda p,T,F,N: (np.array([m for m in p.m])[F]!="") & (np.abs(p.v[T].mean(1)[:,2]+251)<9) & (p.v[T].mean(1)[:,1]>6)&(p.v[T].mean(1)[:,1]<27)
b=mes.dos(p,"zone des taches",sel=c,n=60)
if b: 
    b=np.array(b); 
    for q in b[:12]: print("   ",q)
# epaisseur face-dos carreau par carreau, le long de la normale locale
