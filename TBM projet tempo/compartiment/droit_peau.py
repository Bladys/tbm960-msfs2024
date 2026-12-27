"""Points lus sur les images, ramenes sur la peau du capot (cote droit) : bord de la decoupe, ecope, vis, joint."""
from droit_tube import *
SS = np.linspace(1.0, 66.0, 131); LL = np.linspace(2.0, 34.0, 129)
GP = np.array([[PC.pt(float(s), float(l), -1) for l in LL] for s in SS])
def sur_peau(im, px):
    q = np.array(Q[im]); p, z = cam(q, GP.reshape(-1, 3)); p = p.reshape(GP.shape[:2] + (2,)); z = z.reshape(GP.shape[:2]); out = []
    for m in np.atleast_2d(px):
        d = np.linalg.norm(p - m, axis=2) + np.where(z < 5, 1e6, 0); best = None
        # face visible : point le plus proche de la camera parmi ceux a moins de 1 maille
        i, j = np.unravel_index(np.argmin(d + 0.0), d.shape)
        def g(v):
            P = np.array([PC.pt(float(np.clip(v[0], .5, 68)), float(np.clip(v[1], 1, 36)), -1)]); return cam(q, P)[0][0] - m
        for k in np.argsort((d + .02 * z * 30).ravel())[:400:40]:
            i, j = np.unravel_index(k, d.shape)
            r = least_squares(g, [SS[i], LL[j]], x_scale=[1, 1], max_nfev=30)
            if r.cost < 1:
                P = PC.pt(float(r.x[0]), float(r.x[1]), -1); zz = cam(q, P[None])[1][0]
                if best is None or zz < best[0]: best = (zz, r.x[0], P)
        out.append([best[1], best[2][0], best[2][1]] if best else [np.nan] * 3)
    return np.array(out)
if __name__ == "__main__":
    PTS = dict(decoupe_haut=dict(d1=(2526.9, 1216.2), d2=(2177.4, 1293.5), d4=(789.3, 1351.4)), decoupe_avant=dict(d1=(2603, 1359), d2=(2261.4, 1447.4), d4=(859, 1474.4)), decoupe_bas=dict(d1=(2526.9, 1490.1), d2=(2187.6, 1570.6), d4=(778.2, 1635.3)),
        ecope_coin_bas_arr=dict(d1=(2305.0, 1667.0), d2=(1961.0, 1746.5), d4=(557.0, 1843.0)), ecope_bas=dict(d1=(2335, 1675.0), d2=(1981.5, 1755.5), d4=(578, 1850.0)), ecope_bord_haut_arr=dict(d1=(2288.0, 1455.0), d2=(1932.0, 1537.0), d4=(537.0, 1607.0)), ecope_pointe=dict(d1=(2552.0, 1614.0), d2=(2208.0, 1676.0), d4=(805.0, 1741.0)), ecope_ligne_mi=dict(d1=(2420, 1629.0), d2=(2064, 1710.0), d4=(690, 1778.0)),
        vis_joint_1=dict(d1=(2639.7, 1359.3), d2=(2280.4, 1422.0), d4=(876.3, 1485.0 - 0.0)), vis_joint_2=dict(d1=(2782.6, 1367.5), d2=(2420.8, 1424.6)))
    for n, D in PTS.items():
        for im, m in D.items(): print("%-22s %s  s %6.2f  x %7.2f  y %6.2f" % (n, im, *sur_peau(im, m)[0]))
