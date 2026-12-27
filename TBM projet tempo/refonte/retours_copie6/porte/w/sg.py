import sys,numpy as np; Q="H:/TBM 980/TBM 960/TBM projet tempo/refonte/retours_copie6/porte/"; sys.path[:0]=[Q+"src6","refonte/avion/src"]
import pieces6_porte as PO, gltf_np as G
C=G.Modele("cockpit_d/integration/final/projet/model/TBM960_COCKPIT_LOD0.gltf"); mx=0
for n,k,mat,X,I in C.morceaux():
    if n.startswith("SIE_005_01_ASSISE"):
        V=X/.0254; V=V[(V[:,0]>16)&(V[:,2]>-125.5)&(V[:,1]>-15)&(V[:,1]<.4)]
        for p in V:
            c=PO._coupe_capot(p[1]); 
            x=np.interp(p[2],c[:,1],c[:,0]) if p[2]>c[4,1] else 99
            if p[0]>x: mx=max(mx,min(p[0]-x,p[2]+124.54)); 
print("coussin dans le capot, mm",mx*25.4)
