"""Calage de la vue de face e1 avec plus de reperes : roue principale droite, montant du pare-brise, vis et joint gauches, tubes ; sans supposer la position du cone."""
import face_cam as FC
from face_cam import *
from droit_sortie import bord
OE.pop("ecope_coin"); OE.pop("pb_ext")
OE["roue_d"] = (np.array([-74.3, -44.1, -160.8]), (1798.0, 1401.5))
OE["vis_av1"] = None; OE.pop("vis_av1")
def rese2(q, tout=False):
    k = list(OE); p, z = cam(q, np.array([OE[n][0] for n in k])); r = p - np.array([OE[n][1] for n in k]); w = np.array([.5 if n == "roue_d" else 1.0 for n in k])
    if tout: return dict(zip(k, r.round(1).tolist())), pres(LG, cam(q, JG)[0]).round(1)
    return np.r_[(r * w[:, None]).ravel(), pres(LG, cam(q, JG)[0]) * .5]
def cale3(f=None):
    B = None
    for px in (5, 15, 30):
        for pa in (45, 60, 80):
            pos = np.array([px, 8, pa], float); q0 = np.r_[np.log((f or 2800) / 1000), depart((-6, 5, 0), pos), pos]; g = rese2 if f is None else (lambda q: rese2(np.r_[np.log(f / 1000), q[1:]]))
            s = least_squares(g, q0, loss="soft_l1", f_scale=4, x_scale=np.r_[.1, .1, .1, .1, 10, 10, 10], max_nfev=300)
            if B is None or s.cost < B.cost: B = s
    return (B.x if f is None else np.r_[np.log(f / 1000), B.x[1:]]), B.cost
if __name__ == "__main__":
    for f in (None, 2620):
        q, co = cale3(f); r, l = rese2(q, True); print("f %.0f" % (1000 * np.exp(q[0])), "pos", q[4:7].round(1), "cout %.1f" % co, r, l)
        if f is None: np.save("face_cam2.npy", q)
        A = anneaux(PC.AXE_ECH, pas=.4); P = cam(q, bord(A, PC.COUPE_ECH))[0]; print("  sortie gauche : modele max x %.0f, lu 3613" % P[:, 0].max(), "; droite en miroir min x %.0f, lu 1706" % cam(q, bord(A, PC.COUPE_ECH) * [-1, 1, 1])[0][:, 0].min())
        t = np.linspace(0, 2 * np.pi, 361); C0 = np.stack([10.05 * np.cos(t), 10.05 * np.sin(t), np.full(361, -3.85)], 1); P = cam(q, C0)[0]; print("  base du cone : x %.0f..%.0f y %.0f..%.0f" % (P[:, 0].min(), P[:, 0].max(), P[:, 1].min(), P[:, 1].max()), "; pointe", cam(q, np.array([[0, 0, 21.95]]))[0][0].round(0), "lu (2116, 1225)")
