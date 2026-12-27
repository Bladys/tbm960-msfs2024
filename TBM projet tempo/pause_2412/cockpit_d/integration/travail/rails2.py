import sys; sys.path[:0]=["outils","../socle"]; import numpy as np, gltf_ecrit, morceaux as MO, cabine as C, collections
from scipy.spatial import cKDTree
def lit(f):
    d=gltf_ecrit.Doc(f+"/TBM960_FUSELAGE_LOD0.gltf"); t=MO.positions(d); n=next(n for n in d.j["nodes"] if n["name"]=="CABINE_MESH"); p=d.j["meshes"][n["mesh"]]["primitives"][0]; X,T,K=C.prend(d,p,t["CABINE_MESH"]); return X[T][:,:,:3]
A=lit(C.SRC+"model"); B=lit(C.FAIT+"/model"); N=C.noms()
def aire(V): return np.linalg.norm(np.cross(V[:,1]-V[:,0],V[:,2]-V[:,0]),axis=1)/2
for nom,V in (("0.7.0",A),("copie",B)):
    c=V.mean(1); g=(c[:,2]<-152.4)&(c[:,2]>-160)&(c[:,1]<-14); W=V[g]; e,i=N[0].query(W.mean(1),distance_upper_bound=.02); nm=np.where(np.isfinite(e),N[1][np.minimum(i,len(N[1])-1)],"(coupe ou autre)"); R=collections.Counter(); 
    for a,x in zip(aire(W),nm): R[x]+=a
    print(nom,len(W),{k:round(v,1) for k,v in R.items()})
# aire vue de dessus, par cases, entre la jonction et -160 : trous au plancher
D=B[(B[...,1].max(1)<-14)]
import tablette as TB
P,_=TB.seme(D[(D[...,2].min(1)<-152)&(D[...,2].max(1)>-162)],.12); P=P[(P[:,2]>-160)&(P[:,2]<-152.4)]; H=np.histogram2d(P[:,0],P[:,2],bins=[np.arange(-18,18.1,.5),np.arange(-160,-152.3,.5)])[0]; print("cases du plancher vides :",int((H==0).sum()),"sur",H.size); z=np.argwhere(H==0); print([(round(-18+.5*a,1),round(-160+.5*b,1)) for a,b in z][:20])
