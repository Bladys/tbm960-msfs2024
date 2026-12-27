# ce qui arrive sous le caisson, au droit de mes deux presse-étoupes : blender --background --python gaines.py -- <blend> <CO> <FD>
import sys
sys.dont_write_bytecode = True; A = sys.argv[sys.argv.index("--") + 1:]; sys.path[:0] = [A[1], A[2]]
import chemin, file_attente, bpy, numpy as np
bpy.ops.wm.open_mainfile(filepath=A[0]); print("GAINES objets moteur :", " ".join(sorted(o.name for o in bpy.data.objects if o.name.startswith("MOT_"))))
for o in bpy.data.objects:
    if o.type != "MESH" or not o.name.startswith(("MOT_", "CAB_", "CAR_", "CHA_")): continue
    c = np.array([o.matrix_world @ v.co for v in o.data.vertices]); c = np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1) * 1000
    for x, a in ((-150, -120), (0, -60)):
        m = (np.hypot(c[:, 0] - x, c[:, 2] - a) < 22) & (c[:, 1] > 380) & (c[:, 1] < 445)
        if m.any(): q = c[m]; h = q[:, 1].max(); s = q[q[:, 1] > h - 3]; print("GAINES %-26s au droit de (%d, %d) : h %.1f à %.1f, rayon au bout %.1f, centre du bout (%.1f, %.1f)" % (o.name, x, a, q[:, 1].min(), h, np.hypot(s[:, 0] - x, s[:, 2] - a).max(), s[:, 0].mean(), s[:, 2].mean()))
