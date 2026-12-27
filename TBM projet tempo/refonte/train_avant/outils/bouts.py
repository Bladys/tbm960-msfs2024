"""Bouts de tuyaux libres, contre la piece ENTIERE (faces cachees comprises) : python bouts.py <essai> <sortie de durites.py>"""
import sys,os,re,numpy as np
from unittest.mock import MagicMock
MOI=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,MOI+"/../../avion/src")
for m in ("bpy","bmesh","mathutils","mathutils.geometry","mathutils.bvhtree"): sys.modules[m]=MagicMock()
import cotes_train as K
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
Z=np.load(sys.argv[1]+"/cachees_tout.npz"); T,n,noms,os_=Z["tri"].astype(float),Z["n"],Z["noms"],Z["os"]; pc=np.repeat(np.arange(len(n)),n); M=K.etat(1,0,0,0)
W=np.concatenate([T[pc==k]@M[str(os_[k])][:3,:3].T+M[str(os_[k])][:3,3] for k in range(len(n))])
p=W.reshape(-1,3); _,i=np.unique(np.c_[np.round(p*1000).astype(np.int64),np.repeat(pc,3)],axis=0,return_inverse=True); i=i.reshape(-1,3); N=i.max()+1
_,lab=connected_components(coo_matrix((np.ones(2*len(i)),(np.r_[i[:,0],i[:,1]],np.r_[i[:,1],i[:,2]])),shape=(N,N)),directed=False); comp=lab[i[:,0]]
h=np.random.default_rng(1); a=np.linalg.norm(np.cross(W[:,1]-W[:,0],W[:,2]-W[:,0]),axis=1)/2; q=np.minimum((a*300).astype(int)+3,4000); r=np.repeat(np.arange(len(W)),q); u=h.random((len(r),2)); s=u.sum(1)>1; u[s]=1-u[s]; P=W[r,0]+u[:,:1]*(W[r,1]-W[r,0])+u[:,1:]*(W[r,2]-W[r,0]); c=comp[r]; A=cKDTree(P)
G=[np.zeros(3)]; vus=0
for l in open(sys.argv[2],encoding="utf8",errors="replace"):
    if not l.startswith("LIBRE"): continue
    d=float(re.search(r" d\s+([\d.]+) mm",l)[1]); L=float(re.search(r" L\s+([\d.]+) mm",l)[1]); E=[np.array([float(x) for x in e.split()]) for e in re.findall(r"\(([-\d. ]+)\)",l)]
    if d>30: continue
    vus+=1; o=[]
    for e in E:
        x=e/.0254; j=A.query_ball_point(x,max(.6,d/25.4*1.1)); dd=np.linalg.norm(P[j]-x,axis=1); k=c[j]; own=k[np.argmin(dd)] if len(j) else -1
        g=dd[k!=own]; o.append(25.4*g.min() if len(g) else 99.)
    if max(o)>max(1.5,.6*d): print("%-24s L %5.0f d %4.1f  bouts a %4.1f et %4.1f mm  %s"%(l.split()[1],L,d,*o,[e.tolist() for e in E]), noms[pc[r[A.query(E[int(np.argmax(o))]/.0254)[1]]]])
print(vus,"tuyaux signales examines")
