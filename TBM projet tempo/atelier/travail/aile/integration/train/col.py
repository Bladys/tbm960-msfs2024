import sys; W = r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/"; sys.dont_write_bytecode = True; sys.path[:0] = [W + "commun", W + "aile"]
import chemin, file_attente, bpy, numpy as np, cotes_aile as G, pieces_aile_puits as PP
np.set_printoptions(suppress=True, precision=3, linewidth=200)
O = np.array(G.OUVERTURE_TRAIN, float); m = (O[:, 0] > 46) & (O[:, 0] < 52.5); print("ouverture pres du col"); print(np.c_[np.nonzero(m)[0], O[m]])
B = np.array(PP.contour_basse(), float); m = B[:, 0] > 46; print("porte basse pres du col"); print(np.c_[np.nonzero(m)[0], B[m]])
J = np.array(PP.contour_jambe(), float); m = J[:, 0] < 52; print("porte de jambe pres du col"); print(np.c_[np.nonzero(m)[0], J[m]]); print("XH", getattr(PP, "XH", None))
