import numpy as np
from scipy.spatial.transform import Rotation as Rot
p=np.load(__file__.replace('ring.py','cam_handle.npy')); f,cx,cy=p[:3]; R=Rot.from_rotvec(p[3:6]).as_matrix(); t=p[6:9]; C=-R.T@t
def ray(u): u=np.atleast_2d(np.array(u,float)); return (R.T@np.c_[(u[:,0]-cx)/f,(u[:,1]-cy)/f,np.ones(len(u))].T).T
def onY(u,y0): d=ray(u); s=(y0-C[1])/d[:,1]; return C+s[:,None]*d
# centre line of the limb welded on the disc (bar axis about 10 mm outside the end face)
limb=[(620,435),(640,421),(660,407),(680,394),(700,381)]
Q=onY(limb,-10); print('limb x,z',Q[:,[0,2]].round(1).tolist())
c=Q.mean(0); u,s,v=np.linalg.svd(Q-c); d=v[0]; d/=np.linalg.norm(d); print('limb direction',d.round(3),'angle to horizontal',np.degrees(np.arctan2(d[2],d[0])).round(1))
n=np.cross(d,[0,1,0]); n/=np.linalg.norm(n)
def onP(u): r=ray(u); s=((c-C)@n)/(r@n); return C+s[:,None]*r
outer=[(592,470),(600,490),(620,510),(650,528),(680,537),(710,540.5),(745,538),(780,527),(805,507),(825,484),(845,455),(857,425),(853,403),(838,385),(815,372),(785,362),(755,356.5),(725,356),(700,360)]
inner=[(620,452),(622,462),(640,480),(665,495),(690,504),(715,506),(745,500),(770,488),(790,468),(810,446),(828,426),(826,416),(810,404),(790,394),(765,386),(740,381),(715,381),(700,385),(680,395),(660,408),(640,424),(625,440)]
for nm,pts in (('outer',outer),('inner',inner)):
    q=onP(pts)-c; a=q@d; b=-(q[:,1]); print(nm,'along limb',a.round(0).tolist()); print('      outward (from bar axis plane)',b.round(0).tolist())
    print('   extent along limb',(a.max()-a.min()).round(1),' outward max',b.max().round(1),'min',b.min().round(1))
