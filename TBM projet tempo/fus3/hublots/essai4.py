import sys, numpy as np
D = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fus3/hublots/"; sys.path.insert(0, D); sys.argv = ["x"]
import chemin as C, pose_finale as PF, mouv_fus_vitrage as M
R = {}
for nom in ("cabine_geo_int.npz", "cabine_geo.npz"):
    C.Z = np.load(D + nom); H = PF.relief([n for n in C.FIXES if n.split("|")[1].startswith(("CABINE_", "ISSUE_CADRE"))]); P = PF.points(.3); R[nom] = (H, P)
def faut(nom, b, g, x=10.92, a=-7.79):
    H, P = R[nom]; T = M.panneau(x, 0, a, 0, b, g); Q = P @ T[:3, :3].T + T[:3, 3]; e = Q[:, 1] - PF.au(H, Q[:, 0], Q[:, 2]); return Q, e
for b, g in ((72.43, 8.43), (72.6, 8.4), (72.8, 8.5), (73.0, 8.6), (72.8, 8.3), (72.6, 8.6)):
    t = "%.2f %.2f " % (b, g)
    for nom in R:
        Q, e = faut(nom, b, g); y = -e.min(); z = e + y; q = [("%+d %d" % (sx, sa), round(float(z[(np.sign(Q[:, 0]) == sx) & ((Q[:, 2] < -190) == (sa < -190))].min()), 2)) for sx in (-1, 1) for sa in (-198, -183)]; t += " | %s y %.2f ecarts aux quatre appuis %s" % (nom[11:14] or "avant", y, q)
    print(t)
