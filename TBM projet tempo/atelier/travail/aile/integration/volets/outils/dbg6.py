# -*- coding: utf-8 -*-
import sys, math; W = r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier"; sys.dont_write_bytecode = True; sys.path[:0] = [W + "/commun", W + "/aile"]
import numpy as np, cotes_aile as G
for k in "ICE":
    for t in (-44, -38, 0, 43, 50):
        s = 300.0
        for _ in range(12): q = G.RAILS[k].pt(s, 325, t); s += (float(q[2]) - float(G.BF(float(q[0])))) * 25.4
        print(k, "t", t, "bord de fuite s %.1f h %.1f" % (s, G.RAILS[k].sht(np.array([[q[0], G.y_bas(q[0], G.BF(q[0])), G.BF(q[0])]]))[0][1]))
