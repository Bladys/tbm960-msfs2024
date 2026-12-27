import sys; W = r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/"; sys.dont_write_bytecode = True; sys.path[:0] = [W + "commun", W + "aile"]
import chemin, file_attente, bpy, numpy as np
R = []
for f in sys.argv[sys.argv.index("--") + 1:]:
    bpy.ops.wm.open_mainfile(filepath=f); o = bpy.data.objects["AILE_BORD_TRAIN"]; V = np.array([v.co[:] for v in o.data.vertices]); R.append(V); print("BORD", len(V), V.min(0).round(4), V.max(0).round(4))
print("IDENTIQUES" if R[0].shape == R[1].shape and np.abs(R[0] - R[1]).max() < 1e-5 else "DIFFERENTS")
