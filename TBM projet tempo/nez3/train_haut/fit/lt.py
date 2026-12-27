import sys; sys.dont_write_bytecode = True
W = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; S = W + "/nez3/train_haut/src"; sys.path.insert(0, S)
import bpy, numpy as np
import pieces_train_soute as P
for n in ("A_F", "Y_F", "XI", "EP"): print("CST", n, getattr(P, n, None))
print("CST MAR", np.asarray(P.MAR).round(5).tolist())
print("CST sol", [(x, a, round(float(P.sol(x, a)), 2)) for a in (P.A_F + .12, P.A_F + .15, -90) for x in (0, 3, 4.4, 5, 5.5, 6, 7)])
q = lambda x, y: (np.asarray(P.MAR) @ np.array([x, P.var(y), .055, 1]))[:3].round(3).tolist()
print("CST pt", q(-4.38, -23.0), q(-4.38, -24.0), q(-4.38, -24.2), q(-6.62, -20.15))
