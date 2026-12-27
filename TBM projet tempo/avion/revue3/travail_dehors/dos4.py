import sys; sys.path.insert(0, r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/revue3/travail_dehors")
from rast import *
S = [o for o in charge(("TBM960_FUSELAGE_LOD0",)) if o["nom"] == "FUSELAGE_MESH" and o["mat"] in ("TBM960_EMPENNAGE", "TBM960_FUSELAGE_AR")]
def tir(P0, d, S=S):
    h = []; d = np.array(d, float); d /= np.linalg.norm(d)
    for o in S:
        t = o["v"][o["idx"]]; e1, e2 = t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]; p = np.cross(d, e2); det = np.einsum("ij,ij->i", e1, p); ok = np.abs(det) > 1e-12; inv = 1 / np.where(ok, det, 1); s = P0 - t[:, 0]; u = np.einsum("ij,ij->i", s, p) * inv; q = np.cross(s, e1); w = q @ d * inv; k = np.einsum("ij,ij->i", e2, q) * inv
        for j in np.where(ok & (u >= 0) & (w >= 0) & (u + w <= 1) & (k > 0))[0]:
            im = tex(o["img"]); uv = o["uv"][o["idx"][j]]; g = uv[0] * (1 - u[j] - w[j]) + uv[1] * u[j] + uv[2] * w[j]; c = im[int(g[1] * im.shape[0]) % im.shape[0], int(g[0] * im.shape[1]) % im.shape[1]].tolist(); h.append((round(float(k[j]), 3), "face" if det[j] > 0 else "DOS", o["mat"][7:], c, np.round(P0 + d * k[j], 2).tolist()))
    return sorted(h)[:4]
for s in (1, -1):
    for a in (-305, -310, -315, -320, -325, -330, -336, -341):
        # vise le milieu du joint depuis le cote, un peu au-dessus
        r = None
        for y in np.arange(27.6, 30.7, .05):
            P0 = np.array([s * 30., y + 25.8 * .25, a]); h = tir(P0, (-s, -.25, 0))
            if h and h[0][1] == "DOS": r = (round(y, 2), h[:3]); break
        print("cote", s, "a", a, r)
