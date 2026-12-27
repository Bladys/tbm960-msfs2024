# plus grand écart à l'axe du presse-étoupe, tranche par tranche : blender --background --python gaine_rayon.py -- <blend> <CO> <FD>
import sys
sys.dont_write_bytecode = True; A = sys.argv[sys.argv.index("--") + 1:]; sys.path[:0] = [A[1], A[2]]
import chemin, file_attente, bpy, numpy as np
bpy.ops.wm.open_mainfile(filepath=A[0])
for n, (x, a) in (("MOT_GAINE_ALTERNATIF", (-150, -120)), ("MOT_GAINE_COMMANDE", (0, -60))):
    o = bpy.data.objects.get(n)
    if o is None: print("RAYON", n, "absent"); continue
    c = np.array([o.matrix_world @ v.co for v in o.data.vertices]); c = np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1) * 1000; r = np.hypot(c[:, 0] - x, c[:, 2] - a)
    for h0, h1 in ((400, 412), (412, 416), (416, 420), (420, 424), (424, 430), (430, 440)):
        m = (c[:, 1] >= h0) & (c[:, 1] < h1) & (r < 40)
        if m.any(): q = c[m]; print("RAYON %s h %d..%d : écart max à l'axe %.1f mm, centre (%.1f, %.1f)" % (n, h0, h1, r[m].max(), (q[:, 0].min() + q[:, 0].max()) / 2, (q[:, 2].min() + q[:, 2].max()) / 2))
