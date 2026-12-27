import numpy as np
Z=np.load("sortie/env.npz")
E=[("s%.3f"%k) for k in np.r_[np.linspace(1,.1,37),np.linspace(.1,0,21)]]+["det","comp"]+["b%d"%b for b in range(-28,29,2)]+["cb%d"%b for b in range(-28,29,4)]
G=Z["DIR_GALET_G"]; print("galet G : y max par tranche de a (tous etats)")
P=G.reshape(-1,3)
for a in np.arange(-58.5,-51.5,.5):
    q=(P[:,2]>=a)&(P[:,2]<a+.5)
    if q.any(): i=P[q][:,1].argmax(); print("  a %.1f y %.2f x %.2f..%.2f"%(a,P[q][:,1].max(),P[q][:,0].min(),P[q][:,0].max()),end=";")
print()
for i,e in enumerate(E):
    if e[0] in "bc" : print(e,round(float(G[i][:,1].max()),2),end=" ")
print(); 
for i,e in enumerate(E):
    if e[0]=="s" and G[i][:,1].max()>-15.7: print(e,round(float(G[i][:,1].max()),2),np.round(G[i][G[i][:,1].argmax()],1),end=" ")
print("\nverin : section dans la cloison (a -74.6..-75.2)")
V=Z["VERIN_CORPS_FUT"]; Q=[]
for i,e in enumerate(E[:58]):
    p=V[i]; q=(p[:,2]<-74.6)&(p[:,2]>-75.25)
    if q.any(): Q.append(p[q]); 
    if i%6==0 and q.any(): print("  ",e,p[q].min(0).round(2),p[q].max(0).round(2))
Q=np.vstack(Q); print("  tous",Q.min(0).round(2),Q.max(0).round(2))
for y in np.arange(-26,-16.4,.5):
    q=(Q[:,1]>=y)&(Q[:,1]<y+.5)
    if q.any(): print("   y %.1f : x %.2f %.2f"%(y,Q[q][:,0].min(),Q[q][:,0].max()),end=";")
print("\nrelais"); R=Z["DIR_RELAIS"].reshape(-1,3); q=(R[:,2]<-74.6)&(R[:,2]>-75.25); print(R[q].min(0).round(2),R[q].max(0).round(2))
B=Z["DIR_BIELLE"].reshape(-1,3); q=(B[:,2]<-74.6)&(B[:,2]>-75.4); print("bielle",B[q].min(0).round(2),B[q].max(0).round(2))
for n in ("PUITS_TUYAUX","VERIN_FLEXIBLES","PUITS_GAINE_ORANGE","PUITS_TIGE_ROTULE","TRAPPE_POUTRE_G","TRAPPE_LAMES_G","ATTACHE_G"):
    p=Z[n].reshape(-1,3); q=(p[:,2]<-74.6)&(p[:,2]>-75.2); p=p[q]; 
    if not len(p): print(n,"rien dans le plan"); continue
    # amas
    r=[]; 
    for x in p[:,:2]:
        for c in r:
            if np.min(np.linalg.norm(np.array(c)-x,axis=1))<.35: c.append(x); break
        else: r.append([x])
    print(n,[("x %.2f..%.2f y %.2f..%.2f"%(np.min(c,0)[0],np.max(c,0)[0],np.min(c,0)[1],np.max(c,0)[1]),len(c)) for c in r][:12])
