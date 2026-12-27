# ajustement commun aile gauche + aile droite : camera (7 inconnues) et corrections symetriques (dx, da en mm) des elements du spoiler et de la cloison, avec a priori
import sys, json, math; sys.path[:0] = [r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun", r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile"]
import numpy as np, cotes_aile as G
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Ro
B = r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/gauchissement/"
def y(x, a, face): return float((G.y_haut if face == "h" else G.y_bas)(abs(x), a)) if isinstance(face, str) else face
def ajuste(cam, W, H, fixes, libres, px=1.5, sx=40.0, sa=12.0):
    """fixes : (point H, pixel, sigma) ; libres : (cle, x, a, face, pixel) ; cle -> correction (dx, da) commune aux deux ailes"""
    cles = sorted({l[0] for l in libres}); n = len(cles); R0 = np.array(cam["R"]); c0 = np.r_[Ro.from_matrix(R0).as_rotvec(), cam["pos"], math.log(cam["f"]), np.zeros(2 * n), 0.0]
    def proj(c, X): R = Ro.from_rotvec(c[:3]).as_matrix(); q = (np.atleast_2d(X) - c[3:6]) @ R.T; f = math.exp(c[6]); p = q[:, :2] / q[:, 2:3]; p = p * (1 + c[-1] * (p ** 2).sum(1, keepdims=True)); return np.array([W / 2, H / 2]) + f * p
    F = np.array([f[0] for f in fixes], float); FU = np.array([f[1] for f in fixes], float); FS = np.array([f[2] for f in fixes], float)[:, None]
    def libre(c, l): i = cles.index(l[0]); dx, da = c[7 + 2 * i:9 + 2 * i] / 25.4; s = 1 if l[1] > 0 else -1; x, a = l[1] + s * dx, l[2] + da; return [x, y(x, a, l[3]) if isinstance(l[3], str) else l[3], a]
    def res(c):
        r = [((proj(c, F) - FU) / FS).ravel()]; X = np.array([libre(c, l) for l in libres]); U = np.array([l[4] for l in libres], float); r.append(((proj(c, X) - U) / px).ravel()); r.append(c[7:-1:2] / sx); r.append(c[8:-1:2] / sa); r.append([c[-1] / .08]); return np.concatenate(r)
    s = least_squares(res, c0, loss="soft_l1", f_scale=2.0, x_scale="jac", max_nfev=600); c = s.x; J = s.jac; cov = np.linalg.pinv(J.T @ J); sig = np.sqrt(np.diag(cov))
    print("  focale %.0f px, position %s, distorsion k1 %+.4f (+/- %.4f)" % (math.exp(c[6]), np.round(c[3:6], 1), c[-1], sig[-1])); e = proj(c, F) - FU; print("  points fixes, ecarts px :", np.round(np.hypot(*e.T), 1).tolist()); X = np.array([libre(c, l) for l in libres]); e = proj(c, X) - np.array([l[4] for l in libres], float); print("  points libres, ecarts px :", np.round(np.hypot(*e.T), 1).tolist())
    for i, k in enumerate(cles): print("    %-22s dx %+6.1f mm (+/- %.0f)   da %+6.1f mm (+/- %.0f)" % (k, c[7 + 2 * i], sig[7 + 2 * i], c[8 + 2 * i], sig[8 + 2 * i]))
    return c
m = lambda p: [-p[0], p[1], p[2]]; le, li, ca, vo = [238.69, 3.92, -164.9], [199.99, -.28, -166.72], [202.2, 2.85, -149.1], [201.21, -3.53, -181.0]; h = "h"
print("== N2PD"); cam = json.load(open(B + "cam_n2pd.json"))
fix = [(le, [559, 1965], 2), (li, [1007, 2001.4], 2), (ca, [1014, 1964.7], 1.5), (vo, [959, 2043], 1.5), (m(le), [5339, 1881], 2), (m(li), [4992.2, 1924.4], 2), (m(ca), [4926.2, 1892.2], 1.5), (m(vo), [5077, 1958.4], 1.5)]
lib = [("spoiler bout ext", 196.4, -167.44, h, [1054.2, 2004]), ("spoiler bout int", 148.6, -169.81, h, [1584.3, 2048.3]), ("spoiler bout ext", -196.4, -164.16, h, [4942.5, 1924]), ("spoiler bout int", -148.6, -166.6, h, [4521.6, 1983.5]), ("encoche", -158.36, -165.37, h, [4602.7, 1966.5]), ("encoche", -160.24, -165.28, h, [4619.7, 1965.6]), ("cloison", 143.2, -177.4, -8.18, [1606, 2072.5]), ("cloison", -143.2, -177.4, -8.18, [4536, 2010.5]), ("cloison", -143.2, -177.4, -6.18, [4536, 1990.8])]
ajuste(cam, 5760, 3840, fix, lib)
print("== DGA 1372"); cam = json.load(open(B + "cam_dga.json"))
fix = [(le, [386.6, 1601.4], 1.5), (li, [683.7, 1495.7], 1.5), (ca, [585.7, 1427.1], 1.5), (m(le), [2513.9, 550.3], 1.5), (m(li), [2413.1, 625.3], 1.5), (m(ca), [2348.6, 583.1], 1.5), ([239.75, 1.143, -177.565], [437.1, 1670.9], 2), ([201.63, -3.42, -180.96], [741.4, 1567.1], 2)]
lib = [("spoiler bout ext", 196.4, -167.44, h, [711.9, 1483.3]), ("spoiler bout ext", 196.4, -164.16, h, [700.5, 1472.9]), ("spoiler bout int", 148.6, -169.81, h, [1027.9, 1370.5]), ("spoiler bout int", 148.6, -166.6, h, [1012.4, 1359.0]), ("encoche", 160.24, -165.28, h, [938.6, 1381]), ("encoche", 158.36, -165.37, h, [951, 1376.9]), ("cloison", 143.2, -177.4, -8.18, [1084.5, 1398.3]), ("cloison", 143.2, -177.4, -6.18, [1085.7, 1390]),
       ("spoiler bout ext", -196.4, -167.44, h, [2402.2, 633.1]), ("spoiler bout ext", -196.4, -164.16, h, [2390.8, 626.4]), ("spoiler bout int", -148.6, -169.81, h, [2268.6, 734.2]), ("spoiler bout int", -148.6, -166.6, h, [2255.6, 726.7]), ("encoche", -158.36, -165.37, h, [2281.1, 702.2]), ("encoche", -160.24, -165.28, h, [2286, 700]), ("cloison", -143.2, -177.4, -6.18, [2295.3, 752.2])]
ajuste(cam, 3488, 2128, fix, lib)
