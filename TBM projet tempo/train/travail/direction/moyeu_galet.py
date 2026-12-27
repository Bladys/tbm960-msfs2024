from pose import *
import math
D = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/direction/"
P = {"10": np.load(D + "pose_galet10.npz")["q"], "00": np.load(D + "pose_galet.npz")["steer2_00"], "01": np.load(D + "pose_galet.npz")["steer2_01"]}
a = np.arctan2(.17, 3.64) + np.arctan2(.30, 3.63); U = np.array([-np.cos(a), 0, np.sin(a)]); V_ = np.array([-np.sin(a), 0, -np.cos(a)])
def ray(n, p):
    q = P[n]; R = Ro.from_rotvec(q[:3]).as_matrix(); d = R.T @ np.array([(p[0] - CX) / F, (p[1] - CY) / F, 1.0]); return centre(q), d / np.linalg.norm(d)
def aY(n, p, y): o, d = ray(n, p); w = o + d * (y - o[1]) / d[1]; return w @ U, w @ V_
def aV(n, p, v): o, d = ray(n, p); w = o + d * (v - o @ V_) / (d @ V_); return w @ U, w[1]
if __name__ == "__main__":
    print("arc avant du moyeu, vue de dessus")
    for p in [(300.8, 224.2), (271.6, 224.2), (261.4, 219.2), (241, 213.4), (220.6, 211), (200.2, 214.8), (185.6, 222.1), (171, 235.2), (147.7, 251.3), (130.2, 274.6)]:
        print(p, *("y %.2f (%.3f %.3f) r %.3f |" % (y, *aY("10", p, y), math.hypot(*aY("10", p, y))) for y in (-.30, -.45, -.62, -.95)))
    print("vue avant : (u,y) dans un plan v")
    for t, p in dict(coin_haut_g=(628, 393), pied_haut=(612, 404), haut_bras=(570, 403), coin_haut_d=(787, 420), coin_bas_d=(767, 535), bas_g=(618, 503), bas_bras=(609, 478), bas1=(640, 519), bas2=(680, 532), bas3=(720, 539), bas4=(750, 542)).items():
        print(t, *("v %.2f (%.3f %.3f)" % (v, *aV("00", p, v)) for v in (-.76, -.6, -.3, 0, .1)))
    print("vue arriere")
    for t, p in dict(ht_g=(139, 422), h1=(130, 432), h2=(121, 446), h3=(117, 460), h4=(116, 474), h5=(118, 490), h6=(125, 503), h7=(137, 517), h8=(147, 527), h9=(151, 537), bas_g=(152, 549), bas_fente=(185, 549), bas_d=(323, 530), haut_d=(321, 405), haut_fente=(178, 418), crete1=(200, 462), crete2=(250, 455), crete3=(230, 478), pied_h=(333, 417), pied_h2=(345, 426), pied_b=(330, 507), pied_b2=(343, 488), pied_b3=(360, 480), ecrou=(315, 457), rond=(292, 463), tete=(98, 470)).items():
        print(t, *("v %.2f (%.3f %.3f)" % (v, *aV("01", p, v)) for v in (.2, .4, .6, .75)))
