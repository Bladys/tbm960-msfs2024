from fen2 import *
for px in ((381, 198), (376, 199), (386, 200), (381, 194)):
    P = tape(px); r = REL(P[None])[:, 0]; print(px, np.round(P, 2), "w %.2f d %.2f e %.2f D %.2f" % (r[4], r[2], r[3], r[10]))
