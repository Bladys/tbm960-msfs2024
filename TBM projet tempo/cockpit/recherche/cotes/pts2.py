import json, numpy as np
from mire import *
P = {}
def a(nom, c, u, v, r, s):
    n, p = lu(c, u, v); q = centre(n, p, r, s); P.setdefault(nom, {})[n] = q.round(2).tolist()
    if np.hypot(*(q - p)) > .6 * r: print("deplace", nom, n, p.round(1), q.round(1))
for k, (u, v) in zip((1, 2, 3, 4, 5, 6, 7, 12), ((537, 992), (606, 993), (676, 995), (747, 996), (817, 996), (887, 997), (957, 998), (1309, 1002))): a("L_t%d" % k, "a1", u, v, 8, 1)
for k, (u, v) in enumerate(((227, 1115), (293, 1117), (359, 1117), (425, 1118), (490, 1119), (556, 1120), (622, 1121), (688, 1122), (754, 1123), (820, 1124), (887, 1125), (953, 1126))): a("M_t%d" % (k + 1), "a2", u, v, 9, 1)
for k, (u, v) in zip((1, 5, 6, 7, 8, 9, 10, 11, 12), ((196, 960), (459, 964), (524, 966), (590, 967), (656, 967), (722, 968), (789, 968), (855, 969), (921, 969))): a("R_t%d" % k, "a3", u, v, 9, 1)
for n, c, u, v in (("L_thg", "a1", 426, 352), ("L_thd", "a1", 1357, 361), ("L_tbg", "a1", 473, 1013), ("L_tbd", "a1", 1370, 1027), ("M_thg", "a2", 159, 519), ("M_thd", "a2", 1036, 526), ("M_tbg", "a2", 163, 1136), ("M_tbd", "a2", 1035, 1149), ("R_thg", "a3", 167, 370), ("R_thd", "a3", 1043, 376), ("R_tbg", "a3", 129, 980), ("R_tbd", "a3", 972, 989)): a(n, c, u, v, 9, -1)
for n, c, u, v in (("L_vhg", "a1", 398, 386), ("L_vbd", "a1", 1388, 993), ("M_vhg", "a2", 133, 550), ("M_vbd", "a2", 1027, 1115), ("R_vhg", "a3", 138, 402), ("R_vbd", "a3", 995, 960)): a(n, c, u, v, 11, 1)
for n, c, u, v in (("mdhg", "a1", 913, 119), ("mdhd", "a1", 1381, 123), ("mdbg", "a1", 923, 308), ("mdbd", "a1", 1385, 314)): a(n, c, u, v, 9, -1)
for n, c, u, v in (("G1_thg", "a2", 277, 1210), ("G1_thd", "a2", 797, 1218), ("G1_tbd", "a2", 787, 1523), ("G1_tbg", "a2", 261, 1515), ("G2_thg", "a2", 859, 1220), ("G2_tbg", "a2", 851, 1525), ("G2_tbd", "a3", 354, 1357)): a(n, c, u, v, 9, -1)
for k, u in enumerate((449, 488, 529, 568, 609, 649, 689, 730, 769, 809, 850, 890)): a("M_t%d" % (k + 1), "m2", u, 795 - 5 * k / 11, 6, 1)
json.dump(P, open("pts2.json", "w"), indent=0)
L = [(n, np.array(q), k) for k, d in P.items() for n, q in d.items()]; print(len(P), len(L)); planche([x for x in L if x[0] == "A"], "z/ctl_A.png", k=9, h=20, W=11)
planche([x for x in L if x[0] == "F"], "z/ctl_F.png", k=9, h=20, W=11)
