import json, numpy as np
from mire import *
P = json.load(open("pts2.json"))
cor = dict(L_tbg=(.4, 4.0), L_tbd=(-3.6, 7.6), M_tbg=(-2.7, 6.7), M_tbd=(-22, -4.9), R_tbg=(-.9, 4.9), R_tbd=(-.4, 2.2), mdhg=(-4, 8.9), mdhd=(4.4, -.9), mdbg=(9.8, -1.3), mdbd=(5.3, -4.4), G1_thg=(-2.2, 0), G1_tbd=(-1.8, 0), G1_tbg=(-4, .4), G2_thg=(-3.5, -.9), G2_tbg=(-2, 0))
for k, (dx, dy) in cor.items(): P[k]["A"] = [round(P[k]["A"][0] + dx, 2), round(P[k]["A"][1] + dy, 2)]
json.dump(P, open("pts2.json", "w"), indent=0)
planche([("A", np.array(P[k]["A"]), k) for k in cor], "z/ctl_A2.png", k=9, h=14, W=8)
