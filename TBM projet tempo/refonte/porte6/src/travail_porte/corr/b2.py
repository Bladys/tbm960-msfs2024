from com import *
c=K.C("porte_pilote")
for f,n in (("voisins","COQ_CASQUETTE"),("casq","COQ_CASQUETTE")):
    P,N,m,o=npz(f)[n]; X=P.reshape(-1,3); q,e=K.vers_carte(X); l,d=c.proche(q); g=(q[:,0]>0)&(d<60)&(abs(e)<70); G=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); A=np.linalg.norm(G,axis=1); G/=A[:,None]+1e-20; a=(G[:,None]*N).sum(2)
    print(f,len(P),"nuls",(A<1e-8).sum(),"normales opposees",((a<0).all(1)&(A>1e-7)).sum(),"angle max pres porte",np.degrees(np.arccos(np.clip(a.reshape(-1)[g].min(),-1,1))).round())
    for lo,hi in ((-20,2),(2,4),(4,6),(6,9),(9,12),(12,20),(20,30),(30,45),(45,60)):
        k=g&(d>=lo)&(d<hi); print("   d",lo,hi,k.sum(),"e max",e[k].max().round(1) if k.any() else "-")
