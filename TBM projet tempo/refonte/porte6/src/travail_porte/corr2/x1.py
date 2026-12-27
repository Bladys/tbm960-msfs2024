# bl x1.py <apres.npz> : croisements de triangles entre les pieces fixes du module porte et tout le reste, avec la hauteur e devant S
import sys, json, numpy as np; T="H:/TBM 980/TBM 960/TBM projet tempo/"; sys.path.insert(0,T+"refonte/porte6/src"); import peau as K
from mathutils.bvhtree import BVHTree
np.set_printoptions(suppress=True,linewidth=220,precision=1)
f=sys.argv[-1]; Z=np.load(f); P=Z["P"]/.0254; M=Z["M"]; m=json.loads(str(Z["meta"])); no=np.array([x["noeud"] for x in m]); neuf=np.array([x["neuf"] for x in m]); mob=np.array([x["g"].startswith(("PORTE_PILOTE","PP_")) for x in m])
mi=np.array([n.startswith("PP6_") for n in no]); c=P.mean(1); bb=(c[:,2]>-153)&(c[:,2]<-100)&(np.abs(c[:,0])>8)
A=np.flatnonzero(mi[M]&bb); B=np.flatnonzero(~mi[M]&bb)
b=lambda I: BVHTree.FromPolygons(P[I].reshape(-1,3).tolist(),np.arange(len(I)*3).reshape(-1,3).tolist())
R=b(A).overlap(b(B)); from collections import defaultdict; D=defaultdict(list)
for i,j in R: D[(no[M[A[i]]],no[M[B[j]]]+"|"+m[M[B[j]]]["mat"])].append((A[i],B[j]))
for k,L in sorted(D.items(),key=lambda x:-len(x[1])):
    L=np.array(L); C=c[L[:,0]]; X=P[np.unique(L[:,1])].reshape(-1,3); q,e=K.vers_carte(X); print("%-20s x %-46s %5d"%(k[0],k[1],len(L)),"x",C[:,0].min().round(1),C[:,0].max().round(1),"y",C[:,1].min().round(1),C[:,1].max().round(1),"a",C[:,2].min().round(1),C[:,2].max().round(1)," e voisin",e.min().round(1),e.max().round(1))
