import sys,numpy as np; sys.path.insert(0,"refonte/avion/src"); import gltf_np as G
M=G.Modele("cockpit_d/integration/final/projet/model/TBM960_PORTES_LOD0.gltf"); lo=99
for u in np.linspace(0,1,41):
    for n,k,mat,X,I in M.morceaux({"PORTE_PILOTE":u*5.3333}):
        if n[:3]!="MP_": continue
        T=X[I]/.0254; p=T.reshape(-1,3); q=(p[:,1]<-8.8)&(p[:,1]>-12.5)&(p[:,0]>21)&(p[:,0]<23); r=p[q]
        if len(r) and u in(0,.05,.1,.2,.5,1): print(round(u,2),n,"x>21,y<-8.8 : a",r[:,2].min().round(2),r[:,2].max().round(2))
        q=(p[:,1]<-8.8)&(p[:,1]>-12.6)
        if u==0 and q.any(): print("  replie",n,mat["name"],p[q].min(0).round(2),p[q].max(0).round(2))
