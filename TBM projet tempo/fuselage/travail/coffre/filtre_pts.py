import sys; sys.path.insert(0, "."); sys.path.insert(0, "../../src"); sys.dont_write_bytecode = True
from camera import *
cam = charge("LVYd_j")
def ventre(uv):
    d = cam.rayon([uv])[0]; s = np.linspace(90, 150, 4000); Q = cam.pos + s[:, None] * d; th = np.radians(np.linspace(110, 180, 281)); prev = None
    for i in range(0, len(Q), 8):
        x, y, a = Q[i]; P = S.point(th, np.full(len(th), a)); 
        if x > 26 or x < 3: continue
        yy = np.interp(x, P[::-1, 0], P[::-1, 1])
        if y > yy: return np.array([x, yy, a])
    return None
P = dict(m_bg=(979.5, 605), m_g=(983.5, 597), m_hg=(992, 591.5), m_apex=(996.5, 588.5), m_hd=(1001, 592), m_d=(1007, 598), m_bd=(1002.5, 606.5), pap_h=(996, 590), pap_b=(997.5, 598), pap_hg=(992, 590), pap_hd=(1000, 590), pap_bg=(993.5, 597.5), pap_bd=(1001.5, 597.5), anneau_g=(976, 610.5), anneau_d=(992, 610.5), anneau_b=(984, 612.5), pouss=(1031, 588), tache=(1011, 615.5), tache2=(977, 615), v1=(947, 566), v2=(972, 566.5), v3=(997, 568), v4=(1020, 573.5), v5=(1022.5, 587), coin=(1026, 580), bord_b=(1015, 607), bord_h=(1000, 563.5), bord_h2=(950, 563))
for n, uv in P.items(): r = ventre(uv); print("%-9s" % n, None if r is None else np.round(r, 2).tolist())
