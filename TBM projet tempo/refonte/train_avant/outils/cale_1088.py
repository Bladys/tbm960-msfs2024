# -*- coding: utf-8 -*-
"""Cale une camera sur l'image 1088 s de la video d'un TBM 960 (roue avant vue de gauche) : levre de jante, bord interieur de la couronne, bout du moyeu, oeil de la fourche, bras.
Rien n'est cherche sur l'avion : seules les cotes deja connues de la roue et de la fourche servent.  Ecrit train_avant/outils/cameras_moi.json (meme format que T/train/cameras.json)."""
import sys, os, math, json
import numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Rot
MOI = os.path.dirname(os.path.abspath(__file__)); T_ = os.path.dirname(os.path.dirname(os.path.dirname(MOI))); sys.path.insert(0, os.path.join(T_, "refonte", "avion", "src")); sys.dont_write_bytecode = True
import cotes_train as K
G, X0, Y0 = 2.0078, 1639.5, 1690.3; src = lambda x, y: (X0 + x / G, Y0 + y / G)
XB = K.FOURCHE["bras_x"] + .19; ZE = K.AXE[2]
def rond(X, r, phi): p = np.radians(phi); return np.stack([np.full(len(p), X), r * np.cos(p), ZE + r * np.sin(p)], 1)      # phi : angle horaire vu de gauche ; vu de gauche l'avant est a gauche : z = -sin
def rond(X, r, phi): p = np.radians(phi); return np.stack([np.full(len(p), X), r * np.cos(p), ZE - r * np.sin(p)], 1)
H = lambda P: P @ K.T2H[:3, :3].T + K.T2H[:3, 3]
# contours lus sur l'image affichee
J = json.load(open(os.path.join(MOI, "points1088.json")))
LEVRE = np.array([[734.5,323.8],[781.2,401],[787.7,418.3],[792.5,436.1],[796,454.2],[799.8,491.4],[799,510.1],[796.9,528.7],[793.5,547.2],[788.3,565.3],[782.3,583.1],[773.8,599.9],[765.4,616.8],[754.2,631.9],[742.8,646.7],[731.2,661.3],[717.5,674.1],[702.7,685.4],[687.5,696],[671.9,705.9],[655,713.3],[603.1,730],[585.4,733.4],[549.9,737.4],[532,736],[514.3,734.9],[496.9,732],[479.5,729],[462.1,725.7],[445.6,719.3],[428.9,713.6],[413.7,704.5],[398.2,696.1],[383.6,686.3],[369.1,676.2],[355.2,665.1],[342.9,652.3],[330.3,639.6],[318.9,625.7],[308.6,611],[298.8,595.8],[290.5,579.6],[283.3,562.8],[276.3,545.7],[272,527.8],[267.5,509.8],[265.7,491.3],[264.2,472.6],[265,453.9],[267.1,435.3],[270.5,416.8],[274.7,398.4],[281.7,380.9],[289.3,363.6],[298.6,347.2],[309,331.6],[320,316.4],[332.5,302.3],[346.5,289.9],[361,278.2],[376.2,267.6],[392.4,258.5],[408.8,250.2],[425.8,243.6],[443.1,237.7]])
COUR = np.array([c[:2] for t, c in zip(J["T"], J["couronne"]) if (t >= 98 and t != 114) or t in (66, 70, 74, 78, 82, 86) or (232 <= t <= 324 and t not in (248, 256))])
CERCLES = [(2.085, 3.25, LEVRE, 1.0), (K.FOURCHE["bout_x"] - .02, .655, np.array(J["alesage"]), 1.0), (1.93, 2.335, COUR, .5)]
TUBE = [((484, 300), (665, 300)), ((528, 150), (706.5, 150)), ((572, 0), (748, 0))]
def cam(q): R = Rot.from_rotvec(q[:3]).as_matrix(); return R, q[3:6], q[6]
def proj(q, P): R, t, f = cam(q); C = P @ R.T + t; return np.stack([1920 + f * C[:, 0] / C[:, 2], 1080 + f * C[:, 1] / C[:, 2]], 1)
def residus(q, detail=False):
    L = []; F = np.arange(0, 360, 1.0)
    for X, r, P, p in CERCLES:
        S = (proj(q, H(rond(X, r, F))) - (X0, Y0)) * G; D = P[:, None] - S[None]; i = np.argmin((D ** 2).sum(2), 1); t = S[(i + 1) % 360] - S[(i - 1) % 360]; n = np.stack([-t[:, 1], t[:, 0]], 1) / np.hypot(*t.T)[:, None]; L.append(p * ((P - S[i]) * n).sum(1))
    y = np.linspace(1.6, 6.6, 60); T = np.stack([np.full(60, XB), y, np.interp(y, [.75, 1.7, 3.4, 5.0, 6.2], [ZE, .27, .21, .14, .07])], 1); C = proj(q, H(T)); s = K.FOURCHE["bras_d"] / 2 + .015; R, t, f = cam(q)
    for (xa, ya), (xb, yb) in TUBE:
        m = np.array(src((xa + xb) / 2, ya)); i = np.argmin(abs(C[:, 1] - m[1])); L.append([.5 * (C[i, 0] - m[0]) * G])
    return L if detail else np.concatenate(L)
az, el = math.radians(3), math.radians(27); d = np.array([math.cos(el) * math.cos(az), math.sin(el), math.cos(el) * math.sin(az)]); centre = H(np.array([[2.0, 0, ZE]]))[0]; pos = centre + 68 * d
best = None
for tilt in (8, 12, 16):
    e2 = math.radians(tilt); fwd = -np.array([math.cos(e2) * math.cos(az), math.sin(e2), math.cos(e2) * math.sin(az)]); right = np.cross(fwd, (0, 1, 0)); right /= np.linalg.norm(right); down = np.cross(fwd, right); R0 = np.stack([right, down, fwd]); q0 = np.r_[Rot.from_matrix(R0).as_rotvec(), -R0 @ pos, 2773.0]
    s = least_squares(residus, q0, loss="soft_l1", f_scale=1.5, x_scale=np.r_[.01, .01, .01, 1, 1, 1, 50], max_nfev=400)
    if best is None or s.cost < best.cost: best = s
q = best.x; L = residus(q, True); R, t, f = cam(q); C = -R.T @ t
print("focale %.0f, camera en H %s, distance a la roue %.1f in" % (f, np.round(C, 1), np.linalg.norm(C - centre)))
for n, l in zip(("levre", "alesage", "couronne", "tube", "tube", "tube"), L): l = np.asarray(l); l = l[l != 0]; print("%-9s ecart moyen %.1f px affiches, max %.1f" % (n, np.abs(l).mean(), np.abs(l).max()))
v = C - centre; v = K.T2H[:3, :3].T @ v; print("vu depuis : %.1f deg au-dessus de l'essieu, %.1f deg vers l'avant" % (math.degrees(math.atan2(v[1], v[0])), math.degrees(math.atan2(v[2], v[0]))))
json.dump(dict(cameras=dict(v1088=dict(f=float(f), c=[1920.0, 1080.0], R=R.tolist(), t=t.tolist(), braquage=0.0, compression=0.0)), vues=dict(v1088=dict(photo="v1088", x0=X0, y0=Y0, w=584, fichier=os.path.join(T_, "refs/train/video/g1088_1640_1690_586.jpg")))), open(os.path.join(MOI, "cameras_moi.json"), "w"), indent=1)
