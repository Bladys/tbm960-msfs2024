from ang import *
from scipy.optimize import least_squares
f874=zz(230,0,9.5); f906=zz(340,0,1900/180); f934=zz(120,40,7.6)
Lm=float(PC.abscisse(33.0,y=PC.yd(33.0)+PC.JEU)); C=PC.pt(float(PC.sl(Lm,1))+PC.JEU,Lm,1,0.0); print('coin ferme',np.round(C,2))
obs={'874':f874((80,950))[0],'906':f906((70,990))[0],'934':f934((80,1330))[0]}
for im,p in obs.items():
    b=[]
    for deg in np.arange(78,92,.5):
        q=proj(im,tourne(np.array([C]),deg,3.365,.06))[0]; b.append((float(np.hypot(q[0]-p[0],q[1]-p[1])),deg,np.round(q[:2],0).tolist()))
    print(im,p,sorted(b)[:2])
# residu le long du bord avant a 87.5
for im in ims:
    for deg in (84,86,87.5):
        e0,q=mesure(im,deg,3.365,.06,E0,40); print(im,deg,[ '%.0f:%s'%(l,'--' if not np.isfinite(e) else '%.0f'%e) for l,e in zip(Lb[::3],e0[::3])])
