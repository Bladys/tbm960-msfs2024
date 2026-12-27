import numpy as np, json, sys
from PIL import Image, ImageDraw
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Rot
J=json.load(open(sys.argv[1])); pol=np.array(J['outline']); L=300.
Rc=np.array(J['band']['centre']); d=np.array(J['band']['direction_down']); n=np.array(J['band']['normal'])
def S(s,h=0): q=Rc+s*d+h*n; return -q[0],q[1]
F=[((0,0,130),(646,210.5)),((0,L,130),(126,55))]
for s,near,far in ((-16.6,(597,341),(89.5,147)),(16.6,(568,420),(73,200.5))):
    x,z=S(s); F+=[((x,0,z),near),((x,L,z),far)]
F+=[((-77.5,0,9),(522.5,544)),((-77.5,L,9),(42,283)),((-68.5,0,0),(533,557.5)),((-68.5,L,0),(50,299))]
P=np.array([f[0] for f in F],float); U=np.array([f[1] for f in F],float)
def proj(Q,p):
    R=Rot.from_rotvec(p[3:6]).as_matrix(); q=(R@np.atleast_2d(Q).T).T+p[6:9]; return np.c_[p[1]+p[0]*q[:,0]/q[:,2], p[2]+p[0]*q[:,1]/q[:,2]]
p0=np.load(sys.argv[2])
r=lambda p: np.concatenate([(proj(P,p)-U).ravel(),[(p[1]-446)/120.,(p[2]-308)/120.]])
s=least_squares(r,p0,x_scale='jac',max_nfev=2000); p=s.x; e=proj(P,p)-U; print('rms',np.sqrt((e**2).mean()).round(2),'f',p[0].round(0),'pp',p[1:3].round(0)); print(e.round(1).tolist())
K=2; im=Image.open(sys.argv[3]).convert('RGB'); im=im.resize((im.width*K,im.height*K),Image.LANCZOS); im=im.point(lambda v:min(255,int(255*(v/255)**(1/1.6)))); dr=ImageDraw.Draw(im)
for y,c in ((0,(0,255,255)),(L,(255,0,255))):
    u=proj(np.c_[pol[:,0],np.full(len(pol),y),pol[:,1]],p)*K; dr.line([tuple(a) for a in u]+[tuple(u[0])],fill=c,width=1)
for v in (-62,-47,-32,-17,17,33,48.7,64):
    x,z=S(v); u=proj([(x,0,z),(x,L,z)],p)*K; dr.line([tuple(a) for a in u],fill=(0,255,0),width=1)
im.save(sys.argv[4]); print(im.size)
