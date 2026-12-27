import numpy as np, sys
from scipy.spatial.transform import Rotation as Rot
v=np.load(sys.argv[1]); p=v[:9]; H=v[-1]; f,cx,cy=p[:3]; R=Rot.from_rotvec(p[3:6]).as_matrix(); t=p[6:9]; C=-R.T@t
def onY(u,y0):
    u=np.atleast_2d(np.array(u,float)); d=(R.T@np.c_[(u[:,0]-cx)/f,(u[:,1]-cy)/f,np.ones(len(u))].T).T
    s=(y0-C[1])/d[:,1]; return (C+s[:,None]*d)[:,[0,2]]
def proj(P): q=(R@np.atleast_2d(P).T).T+t; return np.c_[cx+f*q[:,0]/q[:,2], cy+f*q[:,1]/q[:,2]]
W=2*66.9; kx,kz=155/W,130/H; print('W used',W,'H',H.round(1),'kx,kz',round(kx,3),kz.round(3))
S=lambda q: np.c_[-q[:,0]*kx,q[:,1]*kz]
farc=[(123,55),(120.3,55.2),(115.8,58.2),(112.2,62.4),(112.4,65.0),(112.8,72.6),(112.4,77.9),(111.6,80.1),(109.0,83.5),(106.1,86.9),(105.2,90.7),(105.1,95.2),(105.6,99.8),(105.4,102.8),(102.9,105.1),(99.2,108.1),(96.9,112.6),(96.5,117.9),(96.3,122.4),(96.1,128.5),(95.4,131.5),(92.4,133.4),(88.6,135.3),(88.4,139.0),(88.4,144.3),(90.9,145.9),(89,148),(87.2,154.9),(72.1,201.1),(68.6,201.8),(66.7,206.3),(64.8,212.8),(67.8,217.7),(65.9,223.0),(62.5,226.0),(59.5,231.3),(57.3,235.8),(59.1,240.3),(58.8,247.1),(55.0,249.4),(50.5,254.7),(49.3,259.2),(50.8,263.0),(49.7,269.8),(48.2,273.6),(42.9,278.5),(43.3,285.6),(43.7,290.2),(45.9,295.5),(48.2,300)]
q=S(onY(farc,300.)); print('FAR scaled'); print(' '.join(f'({a:.1f},{b:.1f})' for a,b in q))
nearc=[(645.2,211),(639.7,211),(638.2,225.1),(635.2,234.1),(633.7,242.2),(630.7,251.2),(625.6,255.7),(623.6,268.3),(620.1,274.3),(618.1,286.3),(613.6,291.4),(609,303.4),(609,311.4),(605,322.5),(600,325.5),(597,338.6),(597,341),(564.3,418),(566.8,425.1),(560.2,436.1),(558.7,441.2),(558.2,451.2),(556.2,453.7),(551.7,458.2),(548.7,469.8),(547.7,474.3),(544.7,484.3),(539.2,491.4),(535.1,503.4),(534.6,510.4),(529.1,521),(526.6,526),(522.6,544.6),(533.6,558.1)]
q=S(onY(nearc,0.)); print('NEAR scaled'); print(' '.join(f'({a:.1f},{b:.1f})' for a,b in q))
# band : corners of the film on the photo, true width and length (raw scale L=300)
import itertools
B=dict(nt=(591.5,340.6),nb=(564.5,417.5))
for k,u in B.items(): print(k,S(onY([u],3.))[0].round(1))
a=onY([B['nt']],3.)[0]; b=onY([B['nb']],3.)[0]; print('band width raw',np.linalg.norm(a-b).round(1),'scaled',np.linalg.norm((a-b)*[kx,kz]).round(1))
a=onY([(90.9,146.5)],299.)[0]; b=onY([(72.6,201)],299.)[0]; print('band width at the far end raw',np.linalg.norm(a-b).round(1),'scaled',np.linalg.norm((a-b)*[kx,kz]).round(1))
# disc and ring in the same camera, raw scale
import json; np.save(sys.argv[2],np.r_[p,kx,kz])
