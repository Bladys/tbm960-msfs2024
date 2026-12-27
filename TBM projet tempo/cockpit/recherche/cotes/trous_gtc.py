import json, numpy as np
from mire import *
from mire import centre
P = {}
def a(nom, n, p, r, s):
    q = centre(n, p, r, s); P.setdefault(nom, {})[n] = q.round(2).tolist()
    if np.hypot(*(q - np.array(p))) > .6 * r: print("deplace", nom, n, p, q.round(1))
a("G1_thg", "D", (2277.9, 2087.2), 6, -1); a("G1_thd", "D", (2659, 2087.7), 6, -1); a("G1_tbd", "D", (2657.4, 2315.9), 6, -1); a("G1_tbg", "D", (2264.6, 2315.9), 6, -1)
a("G2_thg", "D", (2705.6, 2087.2), 6, -1); a("G2_thd", "D", (3086.7, 2086.2), 6, -1); a("G2_tbg", "D", (2704.6, 2315.9), 6, -1)
a("G1_tbg", "E", (2988.5, 2609.6), 11, -1); a("G1_tbd", "E", (3410.8, 2595.4), 8, -1); a("G2_tbg", "E", (3453.4, 2595.2), 8, -1); a("G2_thd", "E", (3669.3, 2260.7), 7, -1)
# molettes : pied non visible ; touches
for g, L in (("G1", ((2641.5, 2176.5), (2641.5, 2207.5), (2641.5, 2238.5))), ): pass
json.dump(P, open("trous_gtc.json", "w"), indent=0); print(P)
planche([(n, np.array(q), k) for k, d in P.items() for n, q in d.items()], "z/ctl_g.png")
