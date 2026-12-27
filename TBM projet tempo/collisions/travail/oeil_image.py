import sys
sys.path[:0]=["H:/TBM 980/TBM 960/TBM projet tempo/collisions/travail","H:/TBM 980/TBM 960/TBM projet tempo/collisions"]
import numpy as np, oeil as o, volumes as v
from PIL import Image
def image(sortie, pose, me, yeux, n=420):
    vol=v.volumes(o.F); P,N,L,K,M,LK=o.scene(pose,vol); j=[i for i,x in enumerate(L) if x[1]==me]; ici=np.isin(N,j); q=P[ici].reshape(-1,3); ce=(q.min(0)+q.max(0))/2; ims=[]
    for e in yeux:
        de=np.linalg.norm(q-ce,axis=1).max(); ouv=min(60,np.degrees(np.arctan(de/np.linalg.norm(ce-np.array(e))))+3); D,U=o.oeil(P,e,ce,ouv,n); E,X=o.oeil(K,e,ce,ouv,n); nn=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); nn/=np.linalg.norm(nn,axis=1,keepdims=True)+1e-9; g=120+110*np.abs(nn@np.array([.3,.8,.52]))
        I=np.repeat(np.where(U>=0,g[np.maximum(U,0)],255)[...,None],3,2); m=(U>=0)&ici[np.maximum(U,0)]; I[m]=I[m]*[.75,.95,.75]; h=m&(X>=0)&(E<D-.05); I[h]=.4*I[h]+.6*np.array([255,30,30]); hh=(~m)&(X>=0)&(E<D-.05); I[hh]=.75*I[hh]+.25*np.array([40,90,255]); ims.append(I)
        print(e, "ecart D-E des pixels couverts (po) :", np.percentile((D-E)[h],[5,25,50,75,95]).round(2) if h.any() else "")
    Image.fromarray(np.concatenate(ims,1).clip(0,255).astype(np.uint8)).save(sortie)
if __name__=="__main__":
    q=sys.argv[1]
    if q=="soute": image("travail/o_soute.png",o.T,"PORTE_SOUTE_MESH",[(70,o.sol(-85)+65,-85),(55,o.sol(-85)+65,-60),(45,o.sol(-85)+60,-85)])
    if q=="cabine": image("travail/o_cabine.png",o.T,"PORTE_CABINE_MESH",[(85,o.sol(-215)+65,-215),(65,o.sol(-215)+65,-245),(10,12,-190)])
    if q=="pilote": image("travail/o_pilote.png",{},"PORTE_PILOTE_MESH",[(9.5,22,-141),(-9.5,22,-141),(0,20,-165)])
