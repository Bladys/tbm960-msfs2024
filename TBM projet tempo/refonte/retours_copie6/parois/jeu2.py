import sys,numpy as np; exec(open(sys.path[0]+"/jeu.py",encoding="utf-8").read().split("for c,x in")[0])
# distance signee : + = la casquette est du cote cabine du point, - = elle est entre le point et la glace (le point la traverse)
gN=np.cross(C[g][:,1]-C[g][:,0],C[g][:,2]-C[g][:,0]); 
for x in ("pare_brise_g","pare_brise_d"):
    v=K.verre(x); 
    for h in (3.6,0.):
        j=W.joint_glace(x,14.5,12.0,h=h); pass
        import math
        print(x,"h",h,len(j.V),j.V[:3].round(2).tolist())
        l=v.stations(24,5.0); m=len(l); J=j.V.reshape(6,-1,3); d,i=t.query(J); d=d*25.4; cote=((P[i]-J)*K.normale(K.vers_carte(J.reshape(-1,3))[0]).reshape(J.shape)).sum(-1)*25.4
        for k in range(J.shape[1]):
            if J[0,k,2]>-117.5 and J[0,k,2]<-111 and abs(J[0,k,0])>15: print(k,J[0,k].round(1),"d",d[:,k].round(1),"n",cote[:,k].round(1))
