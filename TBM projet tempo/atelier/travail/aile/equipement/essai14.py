from trc import *
np.set_printoptions(precision=2, suppress=True, linewidth=190)
CJ = json.load(open(ICI + "/cams.json"))["n850b"]
c = cam("n850b"); L = np.array([(965,440),(985,500),(1050,560),(1100,600),(1150,640),(1200,680),(1270,740),(1320,795),(1370,850),(1410,905),(1440,955),(1440,975)], float)
for da, dy in ((CJ["da"], CJ["dy"]), (0, 0)):
    c2 = dict(c); c2["pos"] = c["pos"] - np.array([0, dy, da]); P = coupe(c2, L, dans_aile, 350, 800, 20000); print("da dy", da, dy); print(np.c_[P[:, 0] - 178, P[:, 1:]])
Q = np.array([(1010,487),(950,400),(960,440),(980,470)], float); P = coupe(c, Q, dans_aile, 350, 800, 20000); print("bout du boudin", P)
