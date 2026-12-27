import numpy as np, sys
from PIL import Image
from scipy import ndimage as nd
from scipy.interpolate import splprep,splev
from scipy.spatial.transform import Rotation as Rot
v=np.load(sys.argv[1]); p=v[:7]; f=p[0]; R=Rot.from_rotvec(p[1:4]).as_matrix(); t=p[4:7]; C=-R.T@t; sg=np.sign(C[2])
im=np.asarray(Image.open(sys.argv[2]).convert('RGB'),float); mask=im.min(2)<225
def onZ(u,z):
    u=np.atleast_2d(np.array(u,float)); d=(R.T@np.c_[(u[:,0]-1000)/f,(u[:,1]-1000)/f,np.ones(len(u))].T).T
    s=(z-C[2])/d[:,2]; return C+s[:,None]*d
cl=np.array([(262,905),(300,960),(340,1010),(400,1090),(460,1165),(540,1250),(620,1325),(700,1385),(800,1450),(900,1510),(1000,1560),(1100,1605),(1200,1645),(1300,1665),(1400,1680),(1500,1680),(1600,1655),(1700,1600),(1780,1530),(1830,1440),(1850,1340),(1835,1240),(1790,1150),(1740,1080)],float)
# recentre each point on the rope
tck,u=splprep(cl.T,s=0); uu=np.linspace(0,1,1500); q=np.array(splev(uu,tck)).T; d=np.gradient(q,axis=0); d/=np.linalg.norm(d,axis=1)[:,None]; nrm=np.c_[-d[:,1],d[:,0]]
off=np.zeros(len(q)); wid=np.zeros(len(q)); s=np.arange(-80,80,0.5)
for i in range(len(q)):
    c=q[i]+s[:,None]*nrm[i]; val=nd.map_coordinates(mask.astype(float),[c[:,1],c[:,0]],order=1)>0.5; l,nn=nd.label(val)
    if nn==0: continue
    idx=[np.where(l==j)[0] for j in range(1,nn+1)]; r=min(idx,key=lambda r:abs(s[r]).min()); off[i]=(s[r[0]]+s[r[-1]])/2; wid[i]=s[r[-1]]-s[r[0]]
off=nd.median_filter(off,61); c=q+off[:,None]*nrm
G=onZ(c,sg*8.); arc=np.r_[0,np.cumsum(np.linalg.norm(np.diff(G,axis=0),axis=1))]
print('rope length on the ground from the knot to near the hole (mm)',arc[-1].round(0))
lum=np.array([nd.map_coordinates(im.mean(2),[[y],[x]],order=1)[0] for x,y in c]); red=np.array([nd.map_coordinates(im[:,:,0],[[y],[x]],order=1)[0] for x,y in c])
bl=red<120; l,nn=nd.label(nd.binary_closing(bl,iterations=6)); cen=[]
for j in range(1,nn+1):
    k=np.where(l==j)[0]
    if arc[k[-1]]-arc[k[0]]>5: cen.append((arc[k].mean().round(1),c[k].mean(0).round(0).tolist()))
print('black strand centres (arc mm)',[a for a,_ in cen]); print('spacing',np.diff([a for a,_ in cen]).round(1))
