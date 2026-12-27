# joint fit of camera and section on the 2016 photo : same section features digitised on the near and far end contours
import numpy as np, sys
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Rot
L=300.
N=[('cap low',(635.2,234.1),(112.6,70)),('floor0 a',(633.7,242.2),(112.8,73)),('floor0 b',(630.7,251.2),(112.0,79.5)),
('c1 a',(625.6,255.7),(106.1,86.9)),('c1 b',(623.6,268.3),(105.1,95.5)),('f1 a',(620.1,274.3),(105.6,99.8)),('f1 b',(618.1,286.3),(105.0,103.5)),
('c2 a',(613.6,291.4),(98.5,109)),('c2 b',(609,303.4),(96.5,118)),('f2 a',(609,311.4),(96.3,122.4)),('f2 b',(605,322.5),(95.4,131.5)),
('c3 a',(600,325.5),(88.6,135.3)),('c3 b',(597,338.6),(88.4,144.3)),
('L1 a',(566.8,425.1),(68.6,201.8)),('L1 b',(560.2,436.1),(64.8,212.8)),('L2 a',(558.7,441.2),(67.8,217.7)),('L2 b',(556.2,453.7),(65.9,223.0)),
('L3 a',(551.7,458.2),(59.5,231.3)),('L3 b',(548.7,469.8),(57.6,236.5)),('L4 a',(547.7,474.3),(59.1,240.3)),('L4 b',(544.7,484.3),(58.8,247.1)),
('L5 a',(539.2,491.4),(50.5,254.7)),('L5 b',(535.1,503.4),(49.5,260)),('L6 a',(534.6,510.4),(50.8,263.0)),('L6 b',(529.1,521),(48.2,273.6)),
('L7 a',(526.6,526),(42.9,278.5)),('L7 b',(522.6,544.6),(43.7,290.2))]
name=[a[0] for a in N]; near=np.array([a[1] for a in N],float); far=np.array([a[2] for a in N],float); n=len(N)
right=np.array([(645.2,211),(650.3,216),(651.8,223),(654.3,230.6),(659.3,234.1),(666.3,237.2),(670.4,240.2),(673.4,247.2),(674.4,257.2),(675.4,269.3),(675.9,277.3),(678.9,280.3),(679.4,286.9),(675.4,289.4),(676.9,301.4),(679.4,311.4),(681.4,320.5),(684,331.5),(687.4,333),(690,338.6),(690.4,344.6)],float)
base=np.array([(533.6,558.1),(545,549.5),(550,543),(561,537),(570,525.5),(574,524),(581,519),(582,515),(600,499)],float)   # lowest points of the near end contour (on the ground)
bandN=[(597,341),(564.3,418)]
def cam(p): return p[0],p[1],p[2],Rot.from_rotvec(p[3:6]).as_matrix(),p[6:9]
def proj(P,p):
    f,cx,cy,R,t=cam(p); q=(R@np.atleast_2d(P).T).T+t; return np.c_[cx+f*q[:,0]/q[:,2], cy+f*q[:,1]/q[:,2]]
def onY(u,p,y0):
    f,cx,cy,R,t=cam(p); C=-R.T@t; u=np.atleast_2d(np.array(u,float)); d=(R.T@np.c_[(u[:,0]-cx)/f,(u[:,1]-cy)/f,np.ones(len(u))].T).T
    s=(y0-C[1])/d[:,1]; P=C+s[:,None]*d; return P[:,[0,2]]
gb=np.array([(533.6,558.1),(550,543),(570,525.5),(582,515),(600,499)],float)
def run(ppsig,f0=1259):
    p0=np.load(sys.argv[1]).copy(); q=onY(near,p0,0.); x0=np.concatenate([p0,-q[:,0],q[:,1],[130.]])
    def res(v):
        p=v[:9]; x,z=v[9:9+n],v[9+n:9+2*n]
        A=np.c_[-x,0*x,z]; B=np.c_[-x,0*x+L,z]
        g=onY(gb,p,0.)      # ground points at z=0
        gr=onY([(684,331.5),(675.4,289.4)],p,0.); gl=onY(bandN,p,0.)   # symmetry of the recess edges left / right
        top=proj([[0,0,v[-1]],[0,L,v[-1]]],p)-np.array([(645,211),(123,55)])
        return np.concatenate([(proj(A,p)-near).ravel(),(proj(B,p)-far).ravel(),g[1:4,1]/1.0,[gr[0,0]+gl[1,0],gr[0,1]-gl[1,1],gr[1,0]+gl[0,0],gr[1,1]-gl[0,1]],[top[0,1],top[1,1]],[(p[1]-446.5)/ppsig,(p[2]-308)/ppsig]])
    s=least_squares(res,x0,max_nfev=4000,x_scale='jac',loss='soft_l1',f_scale=1.5); return s.x,res(s.x),s
for ppsig in (1.,20.,60.,200.):
    v,r,s=run(ppsig); p=v[:9]; x,z=v[9:9+n],v[9+n:9+2*n]; f,cx,cy,R,t=cam(p); C=-R.T@t
    W=2*max(x.max(),0); print('pp sigma',ppsig,'cost',s.cost.round(2),'f',f.round(0),'pp',np.round([cx,cy],0),'camera',C.round(0),'max width',W.round(1),'height',v[-1].round(1),'rms near/far',np.sqrt((r[:2*n]**2).mean()).round(2),np.sqrt((r[2*n:4*n]**2).mean()).round(2))
    np.save(sys.argv[2]+f'_{int(ppsig)}.npy',v)
    if ppsig in (1.,60.):
        kx,kz=155/W,130/v[-1]
        print('  raw  ',' '.join(f'{a}:({i:.1f},{j:.1f})' for a,i,j in zip(name,x,z)))
        print('  right side',' '.join(f'({i:.1f},{j:.1f})' for i,j in onY(right,p,0.)))
        print('  base',' '.join(f'({i:.1f},{j:.1f})' for i,j in onY(base,p,0.)))
