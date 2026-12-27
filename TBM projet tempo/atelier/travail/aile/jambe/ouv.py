import sys; sys.argv=['x']
import numpy as np
from scipy.optimize import least_squares
import cale
pj,_,_=cale.camera('g')
np.set_printoptions(precision=2,suppress=True)
def cyl(px,R=2.3,q0=(0,14)):
    # az : 0 = exterieur, 90 = avant, -90 = arriere
    f=lambda q: np.asarray(pj(np.array([R*np.cos(q[0]),R*np.sin(q[0]),q[1]]))[0]).ravel()-px
    r=least_squares(f,q0); return np.degrees(r.x[0]),r.x[1],np.abs(r.fun).max()
def p(u,d,h): return np.asarray(pj(np.array([u,d,h],float))[0]).ravel()
if __name__=='__main__':
    print('axe du fut h=8,18.45',p(0,0,8),p(0,0,18.45)); 
    for az in (-90,-60,-30,0,30,60,90): print('haut R2.3 az',az,p(2.3*np.cos(np.radians(az)),2.3*np.sin(np.radians(az)),18.45),'h 11',p(2.3*np.cos(np.radians(az)),2.3*np.sin(np.radians(az)),11))
    print('bord de l ouverture sur C-GOWX');
    for q in ((900,505),(930,513),(980,517),(1040,519),(1100,521),(1150,523),(1190,523)): print(q,'az %.0f h %.2f (err %.2f)'%cyl(np.array(q)))
    print('coin haut de la plage de la valve'); 
    for q in ((1145,465),(1185,480),(1190,500)): print(q,'az %.0f h %.2f (err %.2f)'%cyl(np.array(q),2.3,(.8,17)))
