# -*- coding: utf-8 -*-
"""Calage de la photo EBACE 554 (F-HAHF, TBM 960 vu de cote) sur le fuselage modelise et le winglet ; puis lecture de l'axe du radome."""
from calage3 import *
W, H = 3840, 2560
eb = lambda x, y: (1300 + x * 1400 / 1800, 820 + y * 880 / 1131)
po = lambda x, y: (1380 + x / 2.647, 1130 + y / 2.647)
m = lambda v: v / .0254
PTS = [("hublot 1", (25.6, 20.85, -160.2), eb(579, 198.5), 1), ("hublot 2", (25.6, 20.05, -184.5), eb(826, 211.5), 1), ("hublot 3", (25.3, 19.25, -214.95), eb(1139, 226), 1),
       ("TAS toit", (0, 38.4, -188.1), eb(836, 29), .6), ("GPS", (1.8, 37.1, -162.0), eb(576, 38), .5), ("iridium", (0, 35.3, -213.3), eb(1077, 66), .5), ("TAS ventre", (0, -29.2, -216.6), eb(1098, 700), .5),
       ("winglet haut BA", (m(6.405), 23.5, 43.25 - m(5.550)), eb(1335, 127), .4), ("winglet haut BF", (m(6.405), 23.5, 43.25 - m(5.793)), eb(1488, 137), .4), ("winglet bas BF", (m(6.11), 3.8, 43.25 - m(5.612)), eb(1297, 522), .3),
       ("ailette", (18.3, -24.4, -112.1), eb(78, 660), .3), ("roue droite", (-float(G.AXE_ROUE[0]) if hasattr(G, "AXE_ROUE") and np.size(G.AXE_ROUE) == 3 else -70.0, float(G.Y_ESSIEU_POSE), float(np.ravel(G.ESSIEU)[2]) if np.size(G.ESSIEU) == 3 else -160.0), eb(470, 790), .15)]
RAD = [po(*q) for q in [(82, 295), (90, 245), (110, 205), (150, 180), (200, 160), (300, 140), (400, 133), (500, 132), (590, 132), (95, 345), (130, 395), (200, 447), (300, 478), (400, 492), (500, 497), (600, 497)]]
JOI = [po(*q) for q in [(617, 137), (621, 200), (620, 300), (613, 400), (605, 497)]]
def err(p, tout=False):
    cam = dict(R=rv(p[:3]) @ R0, pos=p[3:6], f=f0 * math.exp(p[6]), cx=W / 2, cy=H / 2); e = [k * (proj(cam, np.array([X]))[0] - np.array(U)) for _, X, U, k in PTS]
    return (cam, e) if tout else np.r_[np.concatenate(e), p[6] * 3]
best = None
for px, py, pa in ((560, 0, -120), (700, 10, -100), (450, 0, -140), (900, 0, -80), (600, 20, -40)):
    pos0 = np.array([px, py, pa], float); R0 = regard(pos0, np.array([26.0, 8, -160]), (0, 1, 0)); q = proj(dict(R=R0, pos=pos0, f=1.0, cx=0, cy=0), np.array([PTS[0][1], PTS[2][1]], float)); f0 = np.linalg.norm(np.array(PTS[0][2]) - PTS[2][2]) / np.linalg.norm(q[0] - q[1])
    s = least_squares(err, np.r_[0, 0, 0, pos0, 0], x_scale=np.r_[.05, .05, .05, 40, 40, 40, .2], loss="soft_l1", f_scale=3.0, max_nfev=600)
    if best is None or s.cost < best[0]: best = (s.cost, s.x, R0, f0)
c, x, R0, f0 = best; cam, e = err(x, True); print("cout %.1f" % c, "pos", cam["pos"], "f %.0f" % cam["f"])
for (n, X, U, k), r in zip(PTS, e): print("   %-16s ecart px" % n, r / k)
def err2(p, tout=False):
    o, u, ex, ey, R = radome(p[0], p[1], joint=-129.4 + p[2], x0=178.0); S = surf_radome(o, u, ex, ey, R + p[3]); q = proj(cam, S.reshape(-1, 3)); ce = proj(cam, (o + u * 7)[None])[0]; w_ = q - ce; an = np.arctan2(w_[:, 1], w_[:, 0]); ra = np.linalg.norm(w_, axis=1); r = []
    for z in np.asarray(RAD):
        w = z - ce; mm = np.abs((an - math.atan2(w[1], w[0]) + np.pi) % (2 * np.pi) - np.pi) < .06; r.append(np.linalg.norm(w) - ra[mm].max())
    C = proj(cam, np.r_[S[0], S[0][:1]]); return np.r_[r, distl(JOI, C), p[3] * 3]
s = least_squares(err2, [-4.5, 0, 0, 0], x_scale=[.3, 2, .5, .1]); print("radome : y axe au joint %.2f, pique %.2f deg, decalage a %.2f, dR %.2f" % tuple(s.x), "ecarts px", err2(s.x).round(1)); ech = cam["f"] / ((np.array([178, -4.5, -129.4]) - cam["pos"]) @ cam["R"][2]); print("echelle au radar %.1f px/in" % ech, "nez y", s.x[0] - 16.1 * math.tan(math.radians(s.x[1])))
C = json.load(open(ICI + "/cams.json")); C["eb554"] = dict(R=cam["R"].tolist(), pos=list(cam["pos"]), f=cam["f"], cx=cam["cx"], cy=cam["cy"], w=W, h=H, image="photos_videos/TBM960_F-HAHF_2023-05_EBACE_EB237554_3840.jpg"); json.dump(C, open(ICI + "/cams.json", "w"), indent=1)
