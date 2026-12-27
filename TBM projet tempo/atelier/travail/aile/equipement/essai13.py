from lignes import *
c = cam("n850"); L = np.array([(955,425),(985,500),(1050,560),(1100,600),(1150,640),(1200,680),(1270,740),(1320,795),(1370,850),(1410,905),(1440,955),(1440,975),(1414,990),(1335,1000),(1300,998)], float); P = coupe(c, L, dans_aile, 60, 260); print("mastic N850BN  s, y, a\n", np.c_[L, P[:, 0] - 178, P[:, 1:]])
d = OR - c["pos"]; d /= np.linalg.norm(d); print("vue X %.2f Y %.2f Z %.2f, echelle %.1f px/in" % (d @ EX, d @ EY, d @ UR, c["f"] / ((OR - c["pos"]) @ c["R"][2])))
print("vis de la fente", coupe(c, np.array([(1266, 783), (1144, 944)], float), dans_aile, 60, 260)); print("fente", coupe(c, np.array([(1270,740),(1075,963)], float), dans_aile, 60, 260))
n = np.array([pt(p, z, r) for z, r in [(5, 5.93), (0, 5.93), (-.5, 5.93), (16.1, 0)] for p in range(0, 360, 30)]); q = proj(c, n); print("nez du modele projete", q[-1].round(0)); print("anneau", q[24:36].round(0).tolist())
