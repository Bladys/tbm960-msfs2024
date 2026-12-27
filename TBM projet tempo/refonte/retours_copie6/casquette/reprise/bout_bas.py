import sys,numpy as np; sys.argv=["x"]; import maille as M
z=np.load("maille.npz"); A=z["G_A"];V=z["G_V"];N=z["G_N"];d=z["G_d"]; W=M.mur(1); no=np.unique(z["G_F"][z["G_noir"]])
for t in np.unique(A[A[:,0]>92,0]):
    i=np.flatnonzero((A[:,0]==t)); i=np.setdiff1d(i,no); i=i[:33]; dd=M.signee(V[i],W)[0]; print("t%.2f"%t); 
    for k in list(range(0,len(i),6))+list(range(len(i)-6,len(i))): print("   j%.2f"%A[i[k],1],V[i[k]].round(3),"d cible %.1f reel %.1f"%(d[i[k]],dd[k]),"planche %.1f"%((M.plan(V[i[k]][1:2])[0]-V[i[k]][2])*25.4) if hasattr(M,"plan") else "", N[i[k]].round(2))
