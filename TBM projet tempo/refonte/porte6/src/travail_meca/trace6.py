"""bl trace6.py l1,l2 : tout ce que traversent les rayons normaux (faces de dos comprises)"""
import sys; sys.dont_write_bytecode=True; import numpy as np; D="H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/"; sys.path.insert(0,D); import peau as K; from mathutils.bvhtree import BVHTree; from mathutils import Vector
Z=np.load(D+"travail_meca/scene6.npz"); P,M,n=Z["P"],Z["M"],Z["n"]; G=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); A=BVHTree.FromPolygons(P.reshape(-1,3).tolist(),np.arange(len(P)*3).reshape(-1,3).tolist()); c=K.C("porte_pilote")
for l in [float(v) for v in sys.argv[-1].split(",")]:
    for t in [float(v) for v in sys.argv[-2].split(",")]:
        q=c.a(l)+c.normale(l)*(t/25.4); N=K.normale(q)[0]; o=Vector(K.point(q)[0]+N*30/25.4); d=Vector(-N); r=0; L=[]
        while 1:
            h=A.ray_cast(o,d,8.)
            if h[0] is None: break
            r+=h[3]; L.append("%s%s@%.0f"%(n[M[h[2]]],"" if G[h[2]]@np.array(d)<0 else "(dos)",r*25.4-30)); r+=1e-4; o=h[0]+d*1e-4
        print(l,t,L)
