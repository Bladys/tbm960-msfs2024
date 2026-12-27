# place libre au-dessus des tubes des arceaux : blender --background --python place.py -- <blend> <CO> <FD>
import sys
sys.dont_write_bytecode = True; A = sys.argv[sys.argv.index("--") + 1:]; sys.path[:0] = [A[1], A[2]]
import chemin, file_attente, bpy, numpy as np
bpy.ops.wm.open_mainfile(filepath=A[0])
for o in sorted(bpy.data.objects, key=lambda o: o.name):
    if o.type != "MESH" or not o.name.startswith(("CAR_CHARN", "CHA_SEM", "CAR_VIS_CHARN", "CAR_CAPOT", "CAR_BAC", "CAB_", "CHA_ARCEAU")): continue
    c = np.array([o.matrix_world @ v.co for v in o.data.vertices]); c = np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1) * 1000
    for s, nom in ((1, "x>0"), (-1, "x<0")):
        q = c[(c[:, 0] * s > 0) & (np.abs(c[:, 0]) < 160)]
        for z, (a0, a1) in (("AV", (60, 100)), ("AR", (-290, -236))):
            k = q[(q[:, 2] > a0) & (q[:, 2] < a1) & (q[:, 1] > 590) & (q[:, 1] < 645)]
            if len(k): print("PLACE %s %s %-26s x %.0f..%.0f h %.0f..%.0f a %.0f..%.0f" % (z, nom, o.name, *np.ravel(np.stack([k.min(0), k.max(0)], 1))))
