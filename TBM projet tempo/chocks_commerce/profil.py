import numpy as np, sys
from scipy.spatial.transform import Rotation as Rot
v=np.load(sys.argv[1]); p=v[:9]
f,cx,cy=p[:3]; R=Rot.from_rotvec(p[3:6]).as_matrix(); t=p[6:9]; cam=-R.T@t
def onY(u,y0):
    u=np.atleast_2d(np.asarray(u,float)); d=(R.T@np.c_[(u[:,0]-cx)/f,(u[:,1]-cy)/f,np.ones(len(u))].T).T
    s=(y0-cam[1])/d[:,1]; P=cam+s[:,None]*d; return P[:,[0,2]]
src=open(sys.argv[2]).read()
ns={}
for name in ('left','right','far'):
    i=src.index(name+'=['); j=src.index(']',i); ns[name]=eval(src[i+len(name)+1:j+1])
Ln=onY(ns['left'],0); Rn=onY(ns['right'],0); Fr=onY(ns['far'],300)
Ln[:,0]*=-1; Fr[:,0]*=-1
def sn(P,G,Hh):
    e=(Hh-G)/np.linalg.norm(Hh-G); n=np.array([-e[1],e[0]]); 
    m=(G+Hh)/2; return (P-m)@e,(P-m)@n, np.degrees(np.arctan2(-e[1],e[0]))
G=onY([(1613,944)],0)[0]*[-1,1]; Hh=onY([(1550,1085)],0)[0]*[-1,1]
Gr=onY([(1799,816)],0)[0]; Hr=onY([(1812,893)],0)[0]
Gf=onY([(625,500)],300)[0]*[-1,1]; Hf=onY([(590.5,602)],300)[0]*[-1,1]
for nm,P,a,b in (('near-left',Ln,G,Hh),('near-right',Rn,Gr,Hr),('far-left',Fr,Gf,Hf)):
    s,n,ang=sn(P,a,b); print(nm,'slope angle',ang.round(1),'recess length',np.linalg.norm(b-a).round(1))
    print('  '.join(f"({si:.1f},{ni:.1f})" for si,ni in zip(s,n)))
