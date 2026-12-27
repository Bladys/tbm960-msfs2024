import sys; sys.path.insert(0, "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/zones/plafond/travail/mesures"); sys.argv = ["x"]
from bande07b import PT0, TT, sur, np, math, R, PL, W, q, rod, proj
F1 = np.array(PL.p(0, 114.5, 0)); F2 = np.array([-23.46, -.64, 0]); d = np.array([F2[0] - F1[0], F2[1] - F1[1], 0]); L = np.linalg.norm(d) * 25.4; d /= np.linalg.norm(d); BN = R.Plan("bande2", np.array([(F1[0] + F2[0]) / 2, (F1[1] + F2[1]) / 2, -119.4]), d, (d[1], -d[0], 0.0))
if __name__ == "__main__":
    print("pli bas", F1.round(3), "longueur %.1f" % L, "angle %.1f" % math.degrees(math.atan2(-d[0], d[1])))
    for f in ("cam07ab", "cam07_f3500"):
        p = np.load(W + f + ".npy"); cb = p[7:14]; h = p[14]; print(f, "camera uvn bande", np.round(BN.uv(cb[:3]), 0))
        for k, z in PT0.items(): print("   %-16s %s" % (k, np.round(sur(cb, q(*z), BN), 1)))
        for k, z in TT.items(): print("   tete %-8s" % k, np.round(sur(cb, q(*z), BN, h), 1))
        # ecrous vus sur l'image contrastee (zoom 7, origine 430, 300) : coins droits et bas
        z7 = lambda x, y: np.array([430 + x / 7, 300 + y / 7])
        for k, z in dict(MASTER_ecrou_bas=(1190, 270), MASTER_ecrou_droite=(1290, 180), LDG_ecrou_bas=(590, 125), LDG_ecrou_droite=(700, 50), plaque_haut=(700, 580), plaque_coin=(1340, 830), bande_bas=(700, 440), arrondi_g=(1265, 728)).items(): print("   %-20s bande n0 %s  n3 %s | plaque %s" % (k, np.round(sur(cb, z7(*z), BN), 1), np.round(sur(cb, z7(*z), BN, 3), 1), np.round(sur(cb, z7(*z), PL), 1)))
