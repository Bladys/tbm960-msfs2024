from camera import *
def sur_S(cam, UV, s0=60, s1=150, n=9000):
    """points de la peau S vus par la camera cam aux pixels UV (cote gauche)"""
    out = []
    p = cam.pos; dd = cam.rayon(np.array(UV, float))
    for d in dd:
        s = np.linspace(s0, s1, n); Q = p + s[:, None] * d; m = (Q[:, 2] < -73.15) & (Q[:, 2] > -120) & (Q[:, 0] > 0) & (Q[:, 0] < 40)
        q = Q[m]; yc = S.YC(q[:, 2]); th = np.arctan2(q[:, 0], q[:, 1] - yc); R = S.point(th, q[:, 2]); ok = np.hypot(q[:, 0], q[:, 1] - yc) <= np.hypot(R[:, 0], R[:, 1] - yc); out.append(q[np.argmax(ok)] if ok.any() else np.full(3, np.nan))
    return np.array(out)
if __name__ == "__main__":
    c = charge("LVYd_j")
    L = dict(contour=[(880,588),(883,575),(895,566),(910,561),(1000,563.5),(1015,566),(1025,571),(1029,578),(1027,590),(1022,600),(1015,608)], vis_haut=[(897,569),(921,565),(946,566),(972,567),(997,568),(1019,574)], vis_g=[(886,582),(884,593),(881,601),(885,609)], vis_d=[(1022,587)], maison=[(979,605),(984,596),(992,592),(1000,590),(1007,598),(1002,606)], papillon=[(992,588),(1001,588),(992,599),(1001,599)], purge=[(976,610),(991,610)], vis_hors=[(1030,588)], porte_bas=[(870,430),(1010,430.3)], loquets=[(850,371)])
    for k, U in L.items():
        print(k); print("   ", "  ".join("(%.1f %.1f %.1f)" % tuple(p) for p in sur_S(c, U)))
