import sys, numpy as np
sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/bas/"); import t31 as T
V = T.Vue("6prd11_f"); g = "COMPAS_HAUT"; L = T.LOC[g]
def px(P, w): P = np.asarray(P, float); return V.proj(g, np.column_stack([P, np.full(len(P), w)]), L)
H = [(-1.21, .50), (-1.17, .76), (-1.05, .965), (-.85, 1.09), (-.50, 1.215), (-.20, 1.315), (.04, 1.34), (.28, 1.315), (.60, 1.185), (.88, 1.067), (1.08, .925), (1.17, .77), (1.21, .50)]
for w in (-.27, -.30): print("arche superieure (x forge = -X) a w %.2f en px" % w, np.round(px([(-x, s) for x, s in H], w), 1).tolist())
print("face interieure du pied", np.round(px([(-1.21, 0), (-1.21, .3), (-1.21, .5), (1.21, 0), (1.21, .3), (1.21, .5)], -.30), 1).tolist(), "pastille dessus w -.568", np.round(px([(-1.9, .13), (-1.21, .13)], -.568), 1).tolist())
