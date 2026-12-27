import numpy as np
from scipy.optimize import least_squares
# y>0 = cote gauche de l'avion, z = par rapport a l'axe d'helice, x = arm
P=[ # nom, pt (u,v), (x,y,z), poids
('pare-brise centre avant',(72.2,353.4),(3.57,0.0,0.49),1),
('pare-brise G coin ext avant',(84.4,359.8),(3.79,0.60,0.42),1),
('pare-brise G coin ext arriere',(91.5,347.4),(4.37,0.47,0.86),1),
('pare-brise centre arriere',(82.2,342.6),(4.24,0.0,0.89),1),
('vitre poste coin bas avant',(88.6,359.8),(4.08,0.655,0.42),1),
('vitre poste coin bas arriere',(100.3,351.2),(4.79,0.655,0.52),1),
('vitre poste coin haut arriere',(99.2,345.1),(4.79,0.56,0.82),1),
('debut arete dorsale',(130.7,315.1),(7.29,0,0.99),1),
('coude arete/derive',(155.0,295.8),(8.88,0,1.33),0.6),
('saumon derive AR',(192.2,250.4),(11.16,0,2.866),1),
('pied bord de fuite',(180.1,291.0),(10.53,0,0.87),1),
('bout cone',(192.1,286.6),(11.32,0,0.85),1),
('empennage G saumon BF',(225.7,304.7),(10.95,2.49,0.85),1),
('empennage G saumon BA',(213.6,311.9),(10.24,2.40,0.85),0.6),
('empennage D saumon BA',(138.6,273.3),(10.30,-2.49,0.85),0.6),
('empennage D saumon BF',(151.4,267.1),(10.95,-2.42,0.85),1),
('hublot G1',(106.0,344.2),(5.175,0.66,0.60),1),
('hublot G2',(115.5,339.4),(5.785,0.66,0.60),1),
('hublot porte',(125.2,334.5),(6.565,0.65,0.60),0.5),
]
uv=np.array([p[1] for p in P]); X=np.array([p[2] for p in P]); w=np.array([p[3] for p in P])
# affine
A=np.c_[X,np.ones(len(X))]
W=w[:,None]
M,_,_,_=np.linalg.lstsq(A*W,uv*W,rcond=None)
r=A@M-uv
s=np.linalg.norm(M[0])
print('affine: pt/m axe x',np.round(M[0],3),'axe y',np.round(M[1],3),'axe z',np.round(M[2],3))
for p,e in zip(P,r): print(f'  {p[0]:34s} {e[0]:6.2f} {e[1]:6.2f}')
print('rms',np.sqrt((r**2).sum(1).mean()))
# projective
def proj(h,X):
    H=np.append(h,1.0).reshape(3,4); q=np.c_[X,np.ones(len(X))]@H.T; return q[:,:2]/q[:,2:]
h0=np.r_[M[:,0],M[:,1],0,0,0]
sol=least_squares(lambda h:((proj(h,X)-uv)*W).ravel(),h0,x_scale=np.maximum(abs(h0),1e-2),loss='soft_l1',f_scale=1.0,max_nfev=5000)
h=sol.x; r2=proj(h,X)-uv
print('projective rms',np.sqrt((r2**2).sum(1).mean()))
for p,e in zip(P,r2): print(f'  {p[0]:34s} {e[0]:6.2f} {e[1]:6.2f}')
np.savez('cam838.npz',M=M,h=h)
