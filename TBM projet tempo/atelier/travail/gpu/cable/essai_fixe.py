import sys, os; sys.dont_write_bytecode = True; W = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/"; sys.path[:0] = [W + "commun", W + "gpu"]; os.environ.setdefault("FAMILLE", "gpu")
import chemin, file_attente, numpy as np, pieces_gpu_cable as P
for a in np.arange(8.0, 10.1, .2): print("angle %.1f -> %d anneaux" % (a, len(P.anneaux(P.SOL, -1.6, P.S_J, a, 7.0))))
S = P.anneaux(P.SOL, -1.6, P.S_J, 8.4, 7.0); print(np.round(S, 1))
