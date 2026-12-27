from trace import *
def pan(n, L, ax, val, e=1):
    P = Photo(n); c = P.px([(1.9, 15.6, -4.0)])[0]; s = np.linalg.norm(P.px([(1.9, 14, -4)])[0] - P.px([(1.9, 15, -4)])[0]); q = 3.2 * s
    for k, (x, y) in L.items(): u, v = c[0] - q + x * 1.3563 / 900 * 2 * q, c[1] - q + y * 1.3563 / 900 * 2 * q; print(n, k, ax, val, P.sur(u, v, ax, val).round(2).tolist())
pan("ydy4d3", dict(valve_haut=(195, 285), valve_coude=(228, 292), valve_bout=(238, 328), b2_c=(218, 207), b2_g=(178, 207), b2_dr=(262, 207), b2_h=(218, 168), b2_b=(218, 240), b1_c=(262, 60), b1_dr=(300, 75), conge=(262, 252), bras_av=(330, 330), bras_ar=(405, 250), bras_ar_bas=(432, 400), bras_haut_ar=(362, 60)), "X", .66)
pan("ydy4d3", dict(galet_g=(318, 495), galet_d=(455, 468), galet_h=(385, 440), galet_b=(395, 528), galet_c=(385, 490), queue=(455, 455)), "X", 2.0)
Y = 666
pan("lksn93", {k: (x, y - Y) for k, (x, y) in dict(valve_c=(435, 985), valve_h=(430, 955), valve_b=(440, 1020), valve_g=(405, 985), valve_d=(470, 985), b2=(432, 898), b2_g=(385, 898), b2_d=(480, 898), b1=(385, 730), oeil=(250, 1160), oeil2=(325, 1165), bras_ar_bas=(222, 1110), bras_av_bas=(350, 1110), bas_oeil=(290, 1200)).items()}, "X", -.66)
Y = 1334
pan("6prd11", {k: (x, y - Y) for k, (x, y) in dict(galet_g=(357, 1817), galet_d=(418, 1817), tip=(432, 1817), galet_h=(388, 1772), galet_b=(388, 1863), tip_h=(428, 1790), tip_b=(428, 1842), oeil_g=(305, 1830), oeil_b=(330, 1865), ligne=(394, 1817)).items()}, "Z", -4.93)
