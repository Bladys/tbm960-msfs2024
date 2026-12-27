import sys, time
from f4 import *
import f4 as H
STP2 = np.array([69.85, 32.2, -5.70, -6.73]); SST2 = np.array([.12, .3, .06, .05])
if __name__ == "__main__":
    ims = sys.argv[1].split(","); out = sys.argv[2]; meil = None; w = dict(soute=float(sys.argv[3]), ar=float(sys.argv[4]), bas=2.0)
    for f0 in (1200, 1500):
        k = f0 / 1450; cams = {"934": ((22 + 80 * k, 3, -62 - 50 * k), (22, 0, -66)), "846": ((22 + 62 * k, 2, -62 - 46 * k), (22, 2, -58)), "854": ((22 + 40 * k, 2, -62 - 36 * k), (22, 1, -58)), "906": ((18 + 42 * k, 9, -46 + 8 * k), (18, 3, -48))}
        P = [STP2.copy()] + [np.r_[regarde(np.array(cams[im][0], float), np.array(cams[im][1], float), f0), 0, 0, 0] for im in ims]; s = ajuste(ims, np.r_[np.concatenate(P), XP.ravel()], w, 80, f0=1400, st=STP2, sst=SST2); print("f0", f0, "cout %.1f" % s.cost, flush=True)
        if meil is None or s.cost < meil.cost: meil = s
    s = meil; montre(s.x, ims); R = res(s.x, ims); G.bil(R); G.NC = NC; G.dessine3(s.x, ims, out + "_"); np.save(os.path.join(D, out + ".npy"), s.x)
    for im in ims:
        for n in ("ar", "soute"): print(im, n, "ecarts px (dx, dy) :", " ".join("(%.0f,%.0f)" % tuple(v) for v in R[im, n]))
