"""camera of photo usine/tgl2 (bare fuselage TBM 910/930 seen from behind, 2018), 1600x1026. X arm, Y right +, Z up"""
import numpy as np
from scipy.optimize import least_squares
W, H = 1600, 1026
Q = {}
Q["frame top"] = ((10.300, 0, 2.387), (.010, .006, .010), (857.5, 522.5), (1, 1))
Q["frame bottom"] = ((10.318, 0, 1.936), (.010, .006, .010), (858.5, 874.5), (1, 1))
Q["frame R"] = ((10.300, .152, 2.14), (.010, .03, .05), (977.2, 690), (1, 8)); Q["frame L"] = ((10.300, -.152, 2.14), (.010, .03, .05), (741.8, 690), (1, 8))
Q["VF R rear bottom"] = ((9.127, .209, 1.409), (.010, .020, .010), (990, 939), (1.5, 1.5)); Q["VF L rear bottom"] = ((9.127, -.209, 1.409), (.010, .020, .010), (727.5, 938.5), (1.5, 1.5))
Q["VF R front bottom"] = ((8.190, .209, 1.105), (.010, .010, .010), (953.5, 901), (2.5, 3)); Q["VF L front bottom"] = ((8.190, -.209, 1.105), (.010, .010, .010), (751.5, 905), (4, 5))
Q["roof front"] = ((4.55, 0, 2.512), (.25, .03, .010), (846, 156.3), (6, 1))
Q["win R4 rear"] = ((7.092, .60, 2.10), (.012, .02, .06), (1069.5, 328), (2, 6))
Q["sil R"] = ((6.95, .650, 1.75), (.12, .010, .15), (1093, 545), (1.5, 25)); Q["sil L"] = ((6.95, -.650, 1.75), (.12, .010, .15), (608, 545), (1.5, 25))
Q["step on roof"] = ((8.677, 0, 2.440), (.02, .02, .010), (853, 311), (6, 6))
def rot(a):
    yaw, pit, rol = a
    f = np.array([-np.cos(pit)*np.cos(yaw), np.cos(pit)*np.sin(yaw), np.sin(pit)])
    r = np.cross(f, [0, 0, 1.0]); r /= np.linalg.norm(r)
    u = np.cross(r, f); c, s = np.cos(rol), np.sin(rol)
    return np.array([c*r + s*u, -s*r + c*u, f])
def proj(p, X):
    d = (np.atleast_2d(X) - p[:3]) @ rot(p[3:6]).T; F = np.exp(p[6])
    return np.c_[W/2 + p[7] + F*d[:, 0]/d[:, 2], H/2 + p[8] - F*d[:, 1]/d[:, 2]]
N = 9
import sys
drop = [k for k in Q if k == "step on roof"]
for k in drop: Q.pop(k)
keys = list(Q); P = np.array([Q[k][0] for k in keys], float); Sg = np.array([Q[k][1] for k in keys], float); U = np.array([Q[k][2] for k in keys], float); T = np.array([Q[k][3] for k in keys], float)
def res(x):
    X = x[N:].reshape(-1, 3); return np.concatenate([((X-P)/Sg).ravel(), ((proj(x[:N], X)-U)/T).ravel(), [x[7]/40., x[8]/60.]])
best = None
for D in (3.0, 4.5):
    x0 = np.r_[[10.3+D, 0., 3.0, 0., np.radians(-11), 0., np.log(777.*D), 0., 0.], P.ravel()]
    r = least_squares(res, x0, x_scale=np.maximum(np.abs(x0), .05), max_nfev=400)
    if best is None or r.cost < best.cost: best = r
cam = best.x[:N]; X = best.x[N:].reshape(-1, 3)
J = best.jac; C = np.linalg.pinv(J.T@J); sd = np.sqrt(np.diag(C))[:N]
def ray(uv):
    F = np.exp(cam[6]); return cam[:3], np.array([(uv[0]-W/2-cam[7])/F, -(uv[1]-H/2-cam[8])/F, 1.0]) @ rot(cam[3:6])
def atx(uv, a): C, d = ray(uv); return C + (a-C[0])/d[0]*d
def aty(uv, y): C, d = ray(uv); return C + (y-C[1])/d[1]*d
def atz(uv, z): C, d = ray(uv); return C + (z-C[2])/d[2]*d
if __name__ == "__main__":
    print("chi2 %.1f dof %d" % (2*best.cost, len(res(best.x))-len(best.x)))
    print("camera %.2f %.2f %.2f (sd %.2f %.2f %.2f) yaw %.2f pitch %.2f roll %.2f F %.0f (sd %.1f%%) pp %.0f %.0f" % (*cam[:3], *sd[:3], *np.degrees(cam[3:6]), np.exp(cam[6]), 100*sd[6], cam[7], cam[8]))
    for k, a, p, u, v in zip(keys, X, P, proj(cam, X), U): print("  %-18s (%.3f %.3f %.3f) shift mm %5.0f %5.0f %5.0f  px %.1f %.1f" % (k, *a, *(1000*(a-p)), *(u-v)))
    ZT = np.array([(7.0,2.492),(7.368,2.485),(8.645,2.446),(8.693,2.434),(9.282,2.402),(9.760,2.398),(10.30,2.387)])
    def top(uv):
        a = 8.5
        for _ in range(60): q = atz(uv, np.interp(a, ZT[:, 0], ZT[:, 1])); a = q[0]
        return q
    print("features on the top line")
    for n, uv in (("trapezoid front edge", (850, 226)), ("trapezoid rear edge", (851, 308)), ("transverse slot 1", (851, 314)), ("transverse line 2", (855, 394)), ("lens opening front", (855, 410)), ("lens opening rear", (855, 429)), ("V rails front L", (804, 424)), ("V rails front R", (907, 420)), ("black hole front", (857.5, 511)), ("seam ring", (850, 262)), ("bright line", (850, 201)), ("bright line 2", (850, 170))):
        q = top(uv); print("   %-22s arm %.3f y %.3f z %.3f" % (n, *q))
    print("end frame outline in the plane arm 10.300: y, z")
    for uv in ((857.5,522.5),(880,524),(900,529.5),(920,538),(940,552),(955,570),(963,590),(970,615),(975.5,650),(977.3,690),(975.5,710),(973,740),(970,775),(963,800),(950,822),(930,845),(905,862),(880,871),(858.5,874.5),(835,871),(810,861),(785,843),(767,820),(757,800),(750,775),(746,740),(743,705),(741.8,690),(743.5,650),(747,612),(755,590),(765,567),(780,552),(800,538),(820,528.5),(840,524)):
        q = atx(uv, 10.300); print("   %.3f %.3f" % (q[1], q[2]))
    print("cut-out outline"); 
    for uv in ((858,563.5),(900,577),(920,605),(926,650),(927.5,690),(926,730),(920,770),(905,792),(885,801),(858,803),(830,801),(808,790),(798,770),(792,730),(790.5,690),(792,650),(799,600),(815,577)): 
        q = atx(uv, 10.300); print("   %.3f %.3f" % (q[1], q[2]))
    print("round covers"); 
    for uv in ((759,629),(959,629)): q = atx(uv, 10.30); print("   %.3f %.3f" % (q[1], q[2]))
