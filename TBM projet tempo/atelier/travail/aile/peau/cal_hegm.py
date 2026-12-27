"""camera de F-HEGM recalee sur les vis du boudin, le profil de la cloison et les bouts du boudin ; donne les ecarts en pouces"""
import sys, json, numpy as np; sys.dont_write_bytecode = True
sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile"); sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun")
import cotes_aile as G
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Ro
np.set_printoptions(suppress=True, precision=2, linewidth=170)
TR = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/"
c = json.load(open(TR + "equipement/cams.json"))["hegm"]; R0 = np.array(c["R"]); p0 = np.array(c["pos"])
b3 = lambda u, v: (3300 + u / (1700 / 2460), 1000 + v / (1700 / 2460)); b2 = lambda u, v: (u, 1200 + v)
UH = [b2(23, 566), b2(264, 540), b2(516, 513), b2(753, 487), b2(1001, 461), b2(1253, 433), b2(1509, 407), b3(398, 248), b3(626, 224), b3(857, 200), b3(1097, 175), b3(1372, 147), b3(1657, 117)]
XH = np.array([3.66, 3.746, 3.835, 3.921, 4.01, 4.099, 4.189, 4.725, 4.814, 4.902, 4.991, 5.09, 5.188]) / .0254
UB = [b2(142, 1042), b2(382, 1018), b2(634, 992), b2(893, 967), b2(1156, 942), b3(325, 612), b3(557, 590), b3(797, 566), b3(1041, 542), b3(1297, 518), b3(1560, 492)]
cl = G.CLOISON; hy = lambda a, h: (cl["x"], float(G.y_haut(cl["x"], a)) + h / 25.4, a)
UC = [b2(766, 360), b2(800, 290), b2(850, 220), b2(905, 178), b2(1000, 160)]      # contour du nez de la cloison
AV = np.array([[a, h] for a, h in cl["avant"]]); L = np.concatenate([[(cl["avant"][0][0] + .04, 2.0)], AV, [(a, 50.) for a in np.arange(-143.5, -160, -.5)]]); CL = np.array([hy(a, h) for a, h in L])
def proj(q, X): R = Ro.from_rotvec(q[:3]).as_matrix() @ R0; d = (np.atleast_2d(X) - q[3:6]) @ R.T; f = np.exp(q[6]); return np.stack([2880 + f * d[:, 0] / d[:, 2], 1920 + f * d[:, 1] / d[:, 2]], 1)
def distl(U, P):
    a, b = P[:-1], P[1:]; d = b - a; t = np.clip(((U[:, None] - a) * d).sum(2) / np.maximum((d * d).sum(1), 1e-9), 0, 1); q = a + t[..., None] * d - U[:, None]; k = np.linalg.norm(q, axis=2).argmin(1); return q[np.arange(len(U)), k]
vis = lambda x, f, face, e: G.PEAU.point(G.uv(x, f(np.asarray(x)) + e, face), .03)
def fit(k0, dv=0.30, tout=False):
    xb = np.r_[31.6 + 3.555 * (k0 + np.arange(5)), 31.6 + 3.555 * (k0 + 11 + np.arange(6))]
    PH, PB = vis(XH, G.BOUDIN_H, "h", dv), vis(xb, G.BOUDIN_B, "b", dv)
    def res(q, t=False):
        e1, e2, e3 = proj(q, PH) - np.array(UH), proj(q, PB) - np.array(UB), distl(np.array(UC, float), proj(q, CL)); return (e1, e2, e3) if t else np.r_[(e1 / 8).ravel(), (e2 / 8).ravel(), (e3 / 8).ravel(), (q[6] - np.log(16840)) / .2]
    s = least_squares(res, np.r_[0, 0, 0, p0, np.log(16840)], x_scale=[.02, .02, .02, 10, 10, 10, .05], loss="soft_l1", f_scale=2, max_nfev=800); return s, res(s.x, True), xb
if __name__ == "__main__":
    B = None
    for k0 in range(28, 38):
        s, e, xb = fit(k0); r = np.sqrt((np.concatenate(e) ** 2).sum(1).mean()); print(k0, xb[[0, 5]], "cout %.1f" % s.cost, "ecart %.1f px" % r)
        if B is None or s.cost < B[0].cost: B = (s, e, xb, k0)
    s, e, xb, k0 = B; q = s.x; D = np.linalg.norm(np.array([185, -4, -132.]) - q[3:6]); k = np.exp(q[6]) / D; print("pos", q[3:6], "f %.0f" % np.exp(q[6]), "px par pouce %.1f" % k)
    for n, z in zip(("vis extrados", "vis intrados", "cloison"), e): print(n, "\n", (z / k).T, "in")
    np.save(TR + "peau/cam_hegm.npy", np.r_[q, k0]); np.savez(TR + "peau/cam_hegm.npz", R=Ro.from_rotvec(q[:3]).as_matrix() @ R0, pos=q[3:6], f=np.exp(q[6]))
