# Camera de la photo officielle d'un TBM 960 en vol, train rentre (tbm.aero, 044932tbm-960.webp, 1920 x 1080)
import sys, json, numpy as np
from unittest.mock import MagicMock
for m in ("bpy","bmesh","mathutils","mathutils.bvhtree","mathutils.kdtree","mathutils.geometry"): sys.modules.setdefault(m, MagicMock())
sys.path.insert(0, "src")
import pieces_capot as C, cotes_train as K
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Ro
np.set_printoptions(precision=2, suppress=True)
_m = {}
def yp(x, a):
    s = -3.85 - a; s_ = round(min(max(s, 24), 73.4), 2)
    if s_ not in _m: Q = np.array(C.section(s_, 240)); Q = Q[Q[:,1] < -6]; _m[s_] = Q[np.argsort(Q[:,0])]
    Q = _m[s_]; y = float(np.interp(x, Q[:,0], Q[:,1])); return y if s <= 73.4 else y + K.y_ventre(a) - K.y_ventre(-77.25)
def proj(p, X):
    R = Ro.from_rotvec(p[:3]).as_matrix(); Y = (R @ (np.atleast_2d(X) - p[3:6]).T).T; return np.c_[p[7] + p[6] * Y[:, 0] / Y[:, 2], p[8] + p[6] * Y[:, 1] / Y[:, 2]]
PTS = [((0,0,21.95),(669,474),1.5)]
g = K.OUIES; L = [((1083,757),(1088,765),(1055,762),(1062,769)), ((1100,763),(1107,773),(1073,770),(1080,778)), ((1118,771),(1124,780),(1092,777),(1100,785))]
for o,(p1,p2,p3,p4) in zip(g, L):
    PTS += [((o["x1"],yp(o["x1"],o["a0"]),o["a0"]),p1,3), ((o["x1"],yp(o["x1"],o["a1"])-.55,o["a1"]),p2,3), ((o["x0"],yp(o["x0"],o["a0"]),o["a0"]),p3,3), ((o["x0"],yp(o["x0"],o["a1"])-.55,o["a1"]),p4,3)]
PTS += [((10.8,yp(10.8,-62.8),-62.8),(1146,786),3)]
al = np.linspace(0, 2*np.pi, 361); CER = np.stack([10.05*np.cos(al), 10.05*np.sin(al), np.full(361,-3.85)],1)
LV = np.array(C.coupes_levre()[0]) if False else None
X3 = np.array([p[0] for p in PTS], float); U = np.array([p[1] for p in PTS], float); W = np.array([p[2] for p in PTS], float)
_Q = np.array(C.section(38.0, 240)); _Q = _Q[(_Q[:,0] > 5) & (_Q[:,1] < -8)]; _Q = _Q[np.argsort(_Q[:,1])]; NAC = (float(np.interp(-18.95, _Q[:,1], _Q[:,0])), -18.95, -41.85); print("naca", NAC)
def res(p):
    r = ((proj(p, X3) - U) / W[:, None]).ravel(); q = proj(p, CER); r = np.r_[r, (q[:,0].max()-880.5)/1.5, (q[:,1].max()-594)/1.5, (q[:,1].min()-430)/1.5]
    n = proj(p, [NAC])[0]; r = np.r_[r, (n - (1104,709))/4]
    return np.r_[r, (p[7]-960)/300, (p[8]-540)/300]
if __name__ == "__main__":
    best = None
    for pos in ((120,-60,120),(80,-50,80),(200,-100,150),(60,-40,60),(150,-60,60)):
        pos = np.array(pos,float); z = np.array([0,-12,-25.])-pos; z/=np.linalg.norm(z); up=np.array([0,1.,0]); x=np.cross(z,up); x/=np.linalg.norm(x); y=np.cross(z,x)      # image : x a droite, y en bas
        R = np.stack([x,y,z]); 
        for f in (2500,5000):
            try: s = least_squares(res, np.r_[Ro.from_matrix(R).as_rotvec(), pos, f, 960, 540], x_scale=np.r_[.1,.1,.1,20,20,20,1000,100,100], loss="soft_l1", max_nfev=800)
            except Exception as e: print("echec", e); continue
            if best is None or s.cost < best.cost: best = s
            print(pos, f, "cout %.2f" % s.cost, s.x)
    p = best.x; json.dump(list(p), open("cam_vol960.json","w"))
    for (X,u,w),q in zip(PTS, proj(p, X3)): print(np.array(X), u, q, "ecart", q-np.array(u))
    q = proj(p, CER); print("cercle", q[:,0].max(), q[:,1].max(), q[:,1].min())
