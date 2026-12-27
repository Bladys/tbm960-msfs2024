"""Calage robuste (focale de la video 2620 px) sur le capot et le pare-brise seulement, trois images : d1 1158,9 s, d2 1160,2 s, d4 1164,3 s."""
from droit_cam import *
OBS["d1"] = dict(vis_haut=(2201.9, 1223.2), v1a=(2198.8, 1533.2), v1b=(2214.5, 1534.8), v2a=(2248.3, 1736.5), v2b=(2264.0, 1742.0), coin=(2196.4, 1487.7), vd=(2292.8, 948.0), vg=(2347.7, 946.5))
OBS["d2"].pop("joint0", None); CERCLE.update(d1=[], d2=[], d4=[]); COUT.update(d1=[(2209.0, 1202.0), (2224.7, 1162.8), (2244.3, 1135.3), (2271.8, 1103.9)], d4=[])
H["milieu_b"] = np.array([0.0, 19.6, -96.1])
for k in OBS: a, b = OBS[k].pop("vd"), OBS[k].pop("vg"); OBS[k]["milieu_b"] = tuple((np.array(a) + b) / 2)
JH = np.array([[*PC.pt(s, PC.abscisse(s, y=0.0), c)] for s in np.linspace(.6, 9.6, 40)]); LIGNE0 = dict(d1=[(2600.0, 1372.0), (2700.0, 1379.0), (2810.0, 1387.0)], d2=[(2250.0, 1441.0), (2350.0, 1444.5), (2470.0, 1449.0)], d4=[(870.0, 1494.0), (930.0, 1491.0), (980.0, 1488.5)])
def res2(q, im, tout=False):
    q = np.r_[np.log(2.62), q[1:]] if FIXE else q; r = res(q, im)
    p = cam(q, JH)[0]; return np.r_[r, pres(np.array(LIGNE0[im]), p) * .8]
FIXE = True
def cale2(im):
    B = None
    for px in (-60, -90, -120):
        for pa in (40, 70, 100):
            pos = np.array([px, 8, pa], float); q0 = np.r_[np.log(2.62), depart((-15, 0, -35), pos), pos]
            s = least_squares(res2, q0, args=(im,), loss="soft_l1", f_scale=3, x_scale=np.r_[.1, .1, .1, .1, 10, 10, 10], max_nfev=300)
            if B is None or s.cost < B.cost: B = s
    q = np.r_[np.log(2.62), B.x[1:]] if FIXE else B.x; return q, B.cost
if __name__ == "__main__":
    Q = {}
    for im in ("d1", "d2", "d4"):
        for FIXE in (True, False):
            q, co = cale2(im); print(im, "f %.0f" % (np.exp(q[0]) * 1000), "pos", q[4:7].round(1), "cout %.1f" % co, res(q, im, True), "joint", pres(np.array(LIGNE0[im]), cam(q, JH)[0]).round(1), pres(np.array(COUT[im]), cam(q, LT)[0]).round(1) if COUT[im] else "")
            if FIXE: Q[im] = q.tolist()
    json.dump(Q, open("droit_cam3.json", "w"))
