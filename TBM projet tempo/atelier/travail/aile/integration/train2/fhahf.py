# F-HAHF EB237554 (camera du critique) : portes lues en coordonnees fermees (x, a)
import ch, json, numpy as np, cotes_aile as G
from scipy.optimize import least_squares
C0 = json.load(open(ch.W + "travail/aile/integration/critique/cams_crit.json"))["eb554"]
J, B = np.array(G.de_ferme("porte_jambe")), np.array(G.de_ferme("porte_basse"))
def cam(p=np.zeros(6)):
    from scipy.spatial.transform import Rotation as Ro
    R = np.array(C0["R"]) @ Ro.from_rotvec(p[:3]).as_matrix(); return dict(R=R, C=np.array(C0["pos"]) + p[3:6], f=C0["f"])
def proj(c, X): q = (np.asarray(X, float).reshape(-1, 3) - c["C"]) @ c["R"].T; return np.stack([C0["cx"] + c["f"] * q[:, 0] / q[:, 2], C0["cy"] + c["f"] * q[:, 1] / q[:, 2]], -1)
def monde(M, q, dy=0.0): return (np.asarray(G.applique(M, G.peau(q[0], q[1], "b", 0))).reshape(-1, 3) + np.array([0, dy, 0]))
def ferme(c, uv, M, x0, dy=0.0):
    q = np.array(x0, float); f = lambda q: proj(c, monde(M, q, dy))[0]
    for _ in range(60): Jc = np.stack([(f(q + d) - f(q - d)) / .1 for d in (np.array([.05, 0]), np.array([0, .05]))], 1); q = q - np.linalg.lstsq(Jc, f(q) - uv, rcond=None)[0] * .8
    return q
P = lambda u, v: np.array((1650 + u * .3, 1300 + v * .3))
JB = dict(coin_ar=(667, 978), coin_av=(232, 968), cran_b=(682, 540), cran_h=(671, 512), arr=(672, 300), arr2=(667, 180), haut_ar=(640, 125), haut=(400, 100), haut_av=(165, 97), av1=(120, 130), av2=(102, 180), av3=(115, 235), desc=(180, 305), desc2=(240, 360), desc3=(290, 405), infl=(312, 440), col=(303, 520), av4=(285, 660), av5=(262, 780), av6=(245, 880))
BB = dict(levre_c=(718, 548), arr1=(724, 590), arr2=(731, 632), arr3=(736, 657), ep0=(742, 668), ep1=(755, 678), ep2=(768, 697), ep3=(782, 730), ep4=(794, 775), ep5=(802, 830), ep6=(802, 890), ep7=(796, 930), ep8=(785, 975), coin_ar=(770, 1018), bas1=(700, 1026), bas2=(500, 1025), bas3=(300, 1023), coin_av=(262, 1019), av=(248, 985))
if __name__ == "__main__":
    c = cam(); print("porte de jambe, camera du critique")
    for n, uv in JB.items(): print("  %-8s" % n, ferme(c, P(*uv), J, (62, -160)).round(2))
    for dy in (5.2, 5.7, 6.2):
        print("porte basse, enfoncement", dy)
        for n, uv in BB.items(): q = ferme(c, P(*uv), B, (45, -156), dy); print("  %-8s" % n, q.round(2), "r %.2f" % np.hypot(q[0] - 40.7, q[1] + 156.2))
