"""Image 1124,2 s (e1) : vue de face, cote gauche visible. Calage sur les reperes du capot gauche et du pare-brise."""
from droit_fit import *
def skg(s, y): return PC.pt(s, PC.abscisse(s, y=y), 1)
jg = lambda y: float(PC.joint_fl(y, 1))
OE = {}
OE["v2a"] = (skg(jg(-15.1) - .5, -15.1), (3163.4, 1449.4)); OE["v2b"] = (skg(jg(-15.1) + .5, -15.1), (3171.2, 1445.0)); OE["v1"] = (skg(jg(-7.68) - .5, -7.68), (3236.0, 1218.8))
OE["dec_h"] = (skg(PC.DEC_S - .4, PC.DEC_Y + PC.DEC_R - .02), (3109.0, 842.4)); OE["dec_b"] = (skg(PC.DEC_S - .4, PC.DEC_Y - PC.DEC_R + .02), (3102.1, 1179.1))
OE["ecope_pointe"] = (skg(7.07, -6.55), (2968.3, 1312.9)); OE["ecope_coin"] = (skg(22.35, float(PC._yl(22.35))), (3126.0, 1382.0))
OE["pb_ext"] = (np.array([24.9, 15.2, -107.6]), (3209.9, 624.4)); OE["pb_mil_bas"] = (np.array([0, 19.6, -96.1]), (2692.4, 527.1)); OE["pb_mil_haut"] = (np.array([0, 32.3, -121.9]), (2719.6, 344.0))
JG = np.array([PC.pt(s, PC.abscisse(s, y=0.0), 1) for s in np.linspace(.3, 9.6, 40)]); LG = np.array([(2880.2, 1053.9), (2970, 1043.6), (3068.4, 1032.3)])
def rese(q, tout=False):
    k = list(OE); p, z = cam(q, np.array([OE[n][0] for n in k])); r = p - np.array([OE[n][1] for n in k])
    if tout: return dict(zip(k, r.round(1).tolist())), pres(LG, cam(q, JG)[0]).round(1)
    return np.r_[r.ravel(), pres(LG, cam(q, JG)[0]), np.where(z < 5, 1000, 0)]
def calee(f=None):
    B = None
    for px in (10, 30, 50):
        for pa in (50, 80, 120):
            pos = np.array([px, 15, pa], float); q0 = np.r_[np.log((f or 2800) / 1000), depart((-6, 5, 0), pos), pos]; g = rese if f is None else (lambda q: rese(np.r_[np.log(f / 1000), q[1:]]))
            s = least_squares(g, q0, loss="soft_l1", f_scale=3, x_scale=np.r_[.1, .1, .1, .1, 10, 10, 10], max_nfev=300)
            if B is None or s.cost < B.cost: B = s
    return (B.x if f is None else np.r_[np.log(f / 1000), B.x[1:]]), B.cost
if __name__ == "__main__":
    for f in (None, 2620, 3076):
        q, co = calee(f); r, l = rese(q, True); print("f %.0f" % (1000 * np.exp(q[0])), "pos", q[4:7].round(1), "cout %.1f" % co, r, l)
        if f is None: np.save("face_cam.npy", q)
    q = np.load("face_cam.npy")
    G_ = anneaux(PC.AXE_ECH); C_ = coupe_peau(G_); mg = np.array([(3109, 862), (3200, 868), (3300, 874), (3400, 877), (3470, 876), (3540.7, 894.2), (3613.2, 1000.4), (3540.7, 1099.7), (3400, 1123), (3250, 1139), (3120, 1146)])
    e = 1000 * np.exp(q[0]) / np.linalg.norm(np.array([22, 0, -20]) - q[4:7]); print("tube gauche, silhouettes (po)", (ecart_v([cam(q, r)[0] for r in C_], mg) / e).round(2))
    p = np.load("droit_fit.npy"); D_ = coupe_peau(anneaux(axe(p, 36), *sect(p)) * [-1, 1, 1]); md = np.array([(2019.6, 871.7), (1939.6, 881.9), (1861.1, 891.3), (1802.2, 892.1), (1759, 907), (1721.4, 940.7), (1705.7, 997.3), (1715.9, 1028.6), (1743.3, 1064), (1810, 1090.7), (1892.5, 1107.1), (1974.9, 1116.6)])
    print("tube droit ajuste, silhouettes (po)", (ecart_v([cam(q, r)[0] for r in D_], md) / e).round(2))
    D_ = coupe_peau(G_ * [-1, 1, 1]); print("tube gauche en miroir, silhouettes (po)", (ecart_v([cam(q, r)[0] for r in D_], md) / e).round(2))
    for n, X, m in (("coin bas int gauche", (3.3, 19.5, -96.2), (2724.3, 527.1)), ("coin bas int droit", (-3.3, 19.5, -96.2), (2660.5, 527.1)), ("coin haut int gauche", (3.6, 32.2, -121.9), (2743.2, 344)), ("coin haut int droit", (-3.6, 32.2, -121.9), (2696.1, 344))):
        a = cam(q, np.array([X]))[0][0]; print(n, a.round(1), "lu", m)
