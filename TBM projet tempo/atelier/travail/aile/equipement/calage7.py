# -*- coding: utf-8 -*-
"""Calage dans H de la photo AOPA du TBM 980 (29 vis du boudin gauche, vis et silhouette du radome)."""
from calage6 import *
q = lambda L, x0, y0, k: np.array([(x0 + x / k, y0 + y / k) for x, y in L], float)
EXT = q([(48,1090),(152,1020),(257,948),(357,876),(472,795),(587,717),(700,638),(815,560),(927,481),(1040,404),(1155,327),(1290,235)], 3370, 500, 6.0)
INT = q([(1842,75),(1743,143),(1644,211),(1547,280),(1447,349),(1350,417),(1250,485),(1150,555),(1040,628),(932,702),(823,777),(715,852),(605,925),(495,1000),(387,1077),(284,1146),(185,1217)], 2960, 730, 5.6)
XE = np.array([4.725,4.814,4.902,4.991,5.09,5.188,5.285,5.386,5.485,5.584,5.682,5.80]) / .0254; XI = np.array([4.274,4.189,4.099,4.01,3.921,3.835,3.746,3.66,3.564,3.469,3.375,3.281,3.185,3.093,2.998,2.911,2.824]) / .0254
X = np.r_[XE, XI]; UB = np.concatenate([EXT, INT]); P0 = G.peau(X, G.BOUDIN_H(X) - .33, "h", .02)
AN = q([(735,510),(745,778),(862,300),(872,948)], 3240, 660, 7.0); PA = np.array([pt(-45, 0, 6.02), pt(-90, 0, 6.02), pt(0, 0, 6.02), pt(-135, 0, 6.02)])
SI = q([(1000,262),(1200,268),(1400,297),(1600,365),(1700,445),(1765,560),(1778,640),(1750,760),(1680,850),(1580,905),(1400,950),(1200,967),(1000,965)], 3240, 660, 7.0)
W, H = 4000, 2250
def flex(P, t): u = (P[:, 0] - 178) / 75; return P + np.stack([0 * u, t * u * u, 0 * u], 1)
best = None
for px, py, pa in ((40, 60, 60), (-60, 120, 200), (0, 200, 300), (60, 100, 100), (-150, 200, 150), (100, 150, 60), (0, 80, 20)):
    pos0 = np.array([px, py, pa], float); R0 = regard(pos0, np.array([178.0, -4, -135]), (0, 1, 0)); u = proj(dict(R=R0, pos=pos0, f=1.0, cx=0, cy=0), P0[[0, 11]]); f0 = np.linalg.norm(UB[0] - UB[11]) / np.linalg.norm(u[0] - u[1]); w = proj(dict(R=R0, pos=pos0, f=f0, cx=0, cy=0), OR[None])[0]
    def err(p, tout=False):
        cam = dict(R=rv(p[:3]) @ R0, pos=p[3:6], f=f0 * math.exp(p[6]), cx=W / 2, cy=H / 2); Q = flex(P0 + np.array([0, 0, p[8]]), p[7]); e = [(proj(cam, Q) - UB) / 1.0, (proj(cam, PA) - AN) / 1.0, silh(cam, SI)[:, None] / 2.0]
        return (cam, e) if tout else np.r_[np.concatenate([z.ravel() for z in e]), p[7] / 1.0, (p[8] - .6) / .5]
    # rotation de depart : vise un point qui met le radar au bon endroit de l'image
    s = least_squares(err, np.r_[0, 0, 0, pos0, 0, 0, .6], x_scale=np.r_[.1, .1, .1, 60, 60, 60, .3, 1, .5], loss="soft_l1", f_scale=4.0, max_nfev=1500)
    print("  depart", pos0, "cout %.1f" % s.cost, "pos", s.x[3:6], "f %.0f" % (f0 * math.exp(s.x[6])))
    if best is None or s.cost < best[0]: best = (s.cost, s.x, R0, f0)
c, x, R0, f0 = best; cam, E = err(x, True); print("A980 cout %.1f" % c, "pos", cam["pos"], "f %.0f" % cam["f"], "fleche %.2f da %.2f" % (x[7], x[8])); print(" vis boudin rms %.2f" % math.sqrt((E[0] ** 2).mean())); print(" vis radome", E[1].round(1).tolist()); print(" silhouette", (2 * E[2].ravel()).round(1).tolist()); print(" echelle %.1f px/in" % (cam["f"] / ((OR - cam["pos"]) @ cam["R"][2])))
C = json.load(open(ICI + "/cams.json")); C["a980"] = dict(R=cam["R"].tolist(), pos=list(cam["pos"]), f=cam["f"], cx=cam["cx"], cy=cam["cy"], w=W, h=H, image="photos_videos/TBM980_AOPA_260115-3_air_dessus_avant_droite_4000.jpg"); json.dump(C, open(ICI + "/cams.json", "w"), indent=1)
