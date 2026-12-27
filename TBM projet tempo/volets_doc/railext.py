import numpy as np
from scipy.optimize import least_squares
up=np.array([(520,361.8),(560,350.5),(600,341.2),(640,333.8),(680,329.3),(720,326.3),(760,326),(800,327.7),(840,330.8),(860,333),(900,340),(940,348.8),(960,354.5),(1000,367.5),(1040,382),(1080,399.5),(1120,420.5),(1160,447)],float)
lo=np.array([(540,426),(560,420),(600,409),(640,401),(680,395.5),(720,392.5),(760,392),(800,394),(840,398),(860,401.8),(900,408.8),(940,418),(980,431.3),(1020,446),(1060,465),(1100,489.5),(1140,511)],float)
def one(P):
    f=lambda v:np.hypot(P[:,0]-v[0],P[:,1]-v[1])-v[2]
    s=least_squares(f,[750,900,550]); return s.x,np.abs(s.fun).max()
for n,P in (('haut',up),('bas',lo)):
    c,e=one(P); print(n,np.round(c,1),'ecart max %.2f'%e)
f=lambda v:np.r_[np.hypot(up[:,0]-v[0],up[:,1]-v[1])-v[2],np.hypot(lo[:,0]-v[0],lo[:,1]-v[1])-v[3]]
s=least_squares(f,[750,900,550,490]); print('commun',np.round(s.x,1),'ecart max %.2f rms %.2f'%(np.abs(s.fun).max(),np.sqrt((s.fun**2).mean())),'largeur %.1f rayon moyen %.1f'%(s.x[2]-s.x[3],(s.x[2]+s.x[3])/2))
# modele affine: ellipse d axe vertical (echelle y k)
g=lambda v:np.r_[np.hypot(up[:,0]-v[0],(up[:,1]-v[1])*v[4])-v[2],np.hypot(lo[:,0]-v[0],(lo[:,1]-v[1])*v[4])-v[3]]
t=least_squares(g,[750,900,550,490,1]); print('avec facteur vertical',np.round(t.x,3),'ecart max %.2f'%np.abs(t.fun).max())
C=s.x[:2]; R=(s.x[2]+s.x[3])/2
def ang(p): d=np.array(p)-C; return np.degrees(np.arctan2(d[0],-d[1]))
print('bout arriere (1160,480)',ang((1160,480)),np.hypot(*(np.array((1160,480))-C)),' bout avant (519,395)',ang((519,395)),np.hypot(*(np.array((519,395))-C)))
print('entre oreilles',np.hypot(62-115,280-595),' largeur/entre oreilles')
