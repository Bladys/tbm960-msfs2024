from gl import *
from PIL import Image;Image.MAX_IMAGE_PIXELS=None
from scipy.spatial import cKDTree
import os
TX=r'C:\Users\Rays\AppData\Local\Temp\claude\s\422729026642\scratchpad\avion\revue2\texture'
if not os.path.isdir(TX): TX=r'C:\Users\Rays\AppData\Local\Temp\claude\s\422729026642\scratchpad\avion\projet\texture'
rs=np.random.RandomState(4)
def ech(p,n):
    P,I,U=p['P'].astype(float),p['I'],p['uv'].astype(float);c=np.cross(P[I[:,1]]-P[I[:,0]],P[I[:,2]]-P[I[:,0]]);a=np.linalg.norm(c,axis=1)/2;k=rs.choice(len(I),n,p=a/a.sum());q=rs.rand(n,2);s=np.sqrt(q[:,0]);w=np.stack([1-s,s*(1-q[:,1]),s*q[:,1]],1);return np.einsum('kj,kjd->kd',w,P[I[k]]),np.einsum('kj,kjd->kd',w,U[I[k]]),c[k]/(2*a[k][:,None]),a.sum()
IM={}
def lit(nom,U):
    if nom not in IM: im=Image.open(os.path.join(TX,nom)).convert('RGB').reduce(4);IM[nom]=np.asarray(im,float)
    A=IM[nom];h,w=A.shape[:2];return A[np.clip((U[:,1]%1*h).astype(int),0,h-1),np.clip((U[:,0]%1*w).astype(int),0,w-1)]
