from trace import *
from camera import _c
def sur_capot(cam, uv):
    p = cam.pos; d = cam.rayon(np.array(uv, float))[0]; s = np.linspace(40, 160, 12000); Q = p + s[:, None] * d; A = _c["s"]; ok = np.zeros(len(s), bool)
    for j in np.nonzero((Q[:, 2] > -78) & (Q[:, 2] < -32) & (Q[:, 0] > 0))[0]:
        k = int(np.clip(round((-3.85 - Q[j, 2] - A[0]) / .25), 0, len(A) - 1)); D = _c["D"][k]; kk = np.maximum.accumulate(-D[:, 1]); ok[j] = Q[j, 0] <= np.interp(-Q[j, 1], kk, D[:, 0])
    return Q[np.argmax(ok)] if ok.any() else np.full(3, np.nan)
c = charge("LVYd_j"); print("LVYd_j")
L = {"baie hg": (745, 494), "baie hd": (792, 492), "baie bg": (742, 566), "baie bd": (791, 567), "plaque hg": (744.5, 467), "plaque hd": (797.5, 467), "plaque bd": (797, 486), "plaque bg": (744.5, 486), "vis": (809.5, 477.5), "vis b": (805, 566), "joint 500": (814, 500), "joint 575": (809, 575), "trappe bas g": (740, 655), "trappe bas d": (790, 655)}
for k, uv in L.items(): print("  %-12s x %6.2f y %6.2f a %7.2f" % (k, *sur_capot(c, uv)), " plan x=18: %s" % np.round(c.sur_plan(np.array(uv, float), 0, 18.)[0], 1))
print("joint a -73.15 vu par LVYd_j", np.round(c.proj(np.array([capot(69.3, y) for y in (-15, -17, -19, -21, -22.5)])), 1).tolist())
