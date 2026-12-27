exec(open("com.py").read())
def unit(v): return v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-15)
c,ea,eb,n=np.load("axes.npy")
if ea[1]<0: ea=-ea
P=V[T]; g=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); fn=unit(g)
# normale geometrique moyenne par sommet (soudes), ponderee par l'aire
W=cKDTree(V*MM).query_pairs(.003,output_type="ndarray"); gg=coo_matrix((np.ones(len(W)),(W[:,0],W[:,1])),(len(V),len(V))); _,lab=connected_components(gg,directed=False)
acc=np.zeros((lab.max()+1,3))
for k in range(3): np.add.at(acc,lab[T[:,k]],g)
acc=unit(acc)
dev=np.degrees(np.arccos(np.clip((TN*acc[lab[T]]).sum(2),-1,1)))
for nom,ix in (("creux",ic),("ebrasement+bossage",ie)):
    d=dev[ix]; print(nom,"ecart normale livree / normale du maillage : mediane %.1f p99 %.1f max %.1f deg ; coins > 12 deg : %d"%(np.median(d),np.percentile(d,99),d.max(),(d>12).sum()))
    bad=np.argwhere(d>12)
    if len(bad) and nom=="creux":
        Q=V[T[ix][bad[:,0],bad[:,1]]]; a=(Q-c)@ea*MM; b=(Q-c)@np.cross(n,ea)*MM; h=(Q-c)@n*MM
        for s,m in (("bout haut",a>30),("milieu",np.abs(a)<=30),("bout bas",a<-30)):
            if m.any(): print("    %s : %d coins, max %.1f deg ; profondeur %.0f a %.0f mm ; en travers %.1f a %.1f"%(s,m.sum(),d[bad[:,0],bad[:,1]][m].max(),-h[m].max(),-h[m].min(),b[m].min(),b[m].max()))
# fond du creux : normales le long du fond
