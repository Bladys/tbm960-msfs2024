import sys; sys.argv=['x']
sys.path.insert(0,'C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/jambe')
import numpy as np
from anneau_fit import proj
from scipy.optimize import least_squares
KU,U0=.1079,-.111
mil=lambda d:U0+KU*d
pj=lambda q: np.asarray(proj(q),float).ravel()
def flg(px,off=-.85):
    r=least_squares(lambda q: pj((mil(q[1])+off,q[0],q[1]))-px,[5,3]); return (mil(r.x[1])+off,*r.x)
def cyl(px,R=2.2):
    r=least_squares(lambda q: pj((-R*np.sin(q[1]),q[0],R*np.cos(q[1])))-px,[3,.6]); return (-R*np.sin(r.x[1]),r.x[0],R*np.cos(r.x[1]),np.degrees(r.x[1]))
if __name__=='__main__':
    np.set_printoptions(precision=2,suppress=True)
    print('ligne du ressaut'); 
    for p in ((808,281),(825,281),(840,279),(855,274.5),(865,269),(875,262),(885,253),(900,235)): print(p,'flasque u,h,d',np.round(flg(np.array(p)),2),'cylindre 2.05 u,h,d,az',np.round(cyl(np.array(p),2.05),2))
    print('bord gauche de la bande claire')
    for p in ((893,250),(880,266),(868,280),(858,290),(848,305),(845,320)): print(p,'flasque',np.round(flg(np.array(p)),2),'cylindre',np.round(cyl(np.array(p),2.14),2))
    print('bord droit de la bande claire')
    for p in ((915,248),(905,258),(890,278),(880,290),(870,310),(866,320)): print(p,'ame -.21',np.round(flg(np.array(p),-.21),2),'cylindre',np.round(cyl(np.array(p),2.14),2))
