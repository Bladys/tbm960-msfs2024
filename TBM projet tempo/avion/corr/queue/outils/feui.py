# construit la seule bande et l'ecrit en npz, pour les coupes
import sys; sys.dont_write_bytecode = True
sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/corr/queue/src/fuselage")
import bpy, numpy as np, pieces_fus_peau as Q
p = Q.feuillure(); T = [(f[0], f[i], f[i + 1]) for f in p.f for i in range(1, len(f) - 1)]; np.savez(sys.argv[-1], v=p.v, t=np.array(T)); print("sommets", len(p.v), "triangles", len(T), "x", p.v[:, 0].min(), p.v[:, 0].max(), "a", p.v[:, 2].min(), p.v[:, 2].max())
