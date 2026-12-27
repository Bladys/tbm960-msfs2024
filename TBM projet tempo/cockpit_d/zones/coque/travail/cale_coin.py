"""cale_coin.py : retrouve l'oeil de la photo du joueur (vue entiere 1440 x 810) depuis les boutons de la planche"""
import numpy as np, json
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Ro
K=[((20.12,14.83,-113.15),(584,518)),((20.34,13.46,-113.75),(577,559)),((20.62,11.89,-113.37),(569,602)),((20.64,10.26,-113.54),(569,649)),((9.29,18.57,-114.7),(908,418)),((14.28,18.84,-114.45),(750,409)),((13.08,18.84,-114.45),(788,409)),((5.56,18.76,-114.2),(1028,413)),((3.93,18.88,-114.55),(1082,411)),((2.44,18.9,-114.55),(1132,411)),((15.81,9.83,-113.7),(706,667)),((12.39,9.83,-113.7),(807,669)),((8.97,9.83,-113.7),(909,671)),((21.2,5.89,-115.1),(543,790)),((19.43,8.23,-114.05),(0,0)),((17.79,12.31,-120.3),(606,675)),((17.5,11.51,-120.8),(613,711))]
K=[k for k in K if k[1]!=(0,0)]; X=np.array([k[0] for k in K]); Y=np.array([k[1] for k in K],float)
def proj(p,X):
    e=p[:3]; R=Ro.from_rotvec(p[3:6]).as_matrix(); d=(X-e)@R.T; return np.stack([720+p[6]*d[:,0]/d[:,2],405-p[6]*d[:,1]/d[:,2]],1)
# repere camera : x a droite (= -x H), y haut, z devant (= a)
base=np.array([[-1,0,0],[0,1,0],[0,0,1.]])
def f(p): e=p[:3]; R=Ro.from_euler("yxz",p[3:6]).as_matrix()@base; d=(X-e)@R.T; return np.stack([720+p[6]*d[:,0]/d[:,2],405-p[6]*d[:,1]/d[:,2]],1)
r=least_squares(lambda p:(f(p)-Y).ravel(),[11.4,25,-135,0,0,0,800],loss="soft_l1",f_scale=3); print(r.x.round(3)); print(np.abs(f(r.x)-Y).max(1).round(1)); json.dump(r.x.tolist(),open("cale_coin.json","w"))
R=Ro.from_euler("yxz",r.x[3:6]).as_matrix()@base; print("oeil",r.x[:3].round(2),"regard",R[2].round(3),"haut",R[1].round(3),"champ horizontal %.1f deg"%(2*np.degrees(np.arctan(720/r.x[6]))))
json.dump(dict(oeil=r.x[:3].tolist(),R=R.tolist(),f=r.x[6],W=1440,H=810),open("cale_coin.json","w"))
