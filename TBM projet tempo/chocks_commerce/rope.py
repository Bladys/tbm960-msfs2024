# rope silhouette of the 950150 photo projected on the ground plane (camera of centre.py, real scale L=300)
import numpy as np, sys
from PIL import Image
from scipy import ndimage as nd
from scipy.spatial.transform import Rotation as Rot
v=np.load(sys.argv[1]); p=v[:7]; f=p[0]; R=Rot.from_rotvec(p[1:4]).as_matrix(); t=p[4:7]; C=-R.T@t
print('camera',C.round(0),'f',f.round(0))
im=np.asarray(Image.open(sys.argv[2]).convert('RGB'),float)
mask=(im.min(2)<225)
# rope only: remove the block (polygon region right/top)
lab,n=nd.label(mask); sz=nd.sum(mask,lab,range(1,n+1)); print('components',n,sorted(sz)[-3:])
def onZ(u,z):
    u=np.atleast_2d(np.array(u,float)); d=(R.T@np.c_[(u[:,0]-1000)/f,(u[:,1]-1000)/f,np.ones(len(u))].T).T
    s=(z-C[2])/d[:,2]; return C+s[:,None]*d
# medial axis on chosen windows: sample cross sections normal to a hand-picked centre line
cl=[(300,960),(340,1010),(400,1090),(460,1165),(540,1250),(620,1325),(700,1385),(800,1450),(900,1510),(1000,1560),(1100,1605),(1200,1645),(1300,1665),(1400,1680),(1500,1680),(1600,1655),(1700,1600),(1790,1530)]
cl=np.array(cl,float); sgn=np.sign(C[2])
for a,b in zip(cl[:-1],cl[1:]):
    m=(a+b)/2; d=(b-a)/np.linalg.norm(b-a); nrm=np.array([-d[1],d[0]]); W=[];E=[]
    for k in np.linspace(-0.45,0.45,25):
        c=m+(b-a)*k; s=np.arange(-90,90,0.5); q=c+s[:,None]*nrm; val=nd.map_coordinates(mask.astype(float),[q[:,1],q[:,0]],order=1)>0.5
        i=np.where(val)[0]
        if len(i)==0: continue
        # contiguous run nearest to the centre
        l,nn=nd.label(val); idx=[np.where(l==j)[0] for j in range(1,nn+1)]; r=min(idx,key=lambda r:abs(s[r]).min()); e0=c+s[r[0]]*nrm; e1=c+s[r[-1]]*nrm; W.append(s[r[-1]]-s[r[0]]); P=onZ([e0,e1],sgn*9.); E.append(np.linalg.norm(P[0]-P[1]))
    print(m.round(0),'width px mean',np.mean(W).round(1),'max',np.max(W).round(1),'  mm on ground mean',np.mean(E).round(1),'min',np.min(E).round(1),'max',np.max(E).round(1))
