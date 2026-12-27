# -*- coding: utf-8 -*-
"""rendu du modele par la camera calculee d'une photo (npz : c = centre, vecteur de rotation, ln f, point principal, k1 ; taille w, h)
blender --background --python vue_calee.py -- <fichier.blend> <dossier> cam=<npz> w=3488 h=2128 boites=nom:x0:y0:x1:y1:largeur;... [etat= avec= cache= ech=]"""
import sys, os
ATE = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun/voir.py"
_a = sys.argv[sys.argv.index("--") + 1:]; _q = dict(x.split("=", 1) for x in _a[2:]); __file__ = ATE
exec(compile(open(ATE, encoding="utf-8").read(), ATE, "exec"), globals())
c = np.load(_q["cam"])["c"]; w0, h0 = float(_q["w"]), float(_q["h"]); th = float(np.linalg.norm(c[3:6])); k = c[3:6] / th; Kx = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]]); R = np.eye(3) + math.sin(th) * Kx + (1 - math.cos(th)) * Kx @ Kx; f = math.exp(c[6]); cx, cy = w0 / 2 + c[7], h0 / 2 + c[8]; print("k1", c[9], "f", f)
pos = Vector([float(x) for x in c[:3]]); M = (VB3 @ Matrix(R.tolist()).transposed() @ Matrix(((1, 0, 0), (0, -1, 0), (0, 0, -1)))).to_4x4(); M.translation = (VB3 @ pos) * IN
for b in _q["boites"].split(";"):
    n, x0, y0, x1, y1, W = b.split(":"); x0, y0, x1, y1 = (float(v) for v in (x0, y0, x1, y1)); W = int(W); q = x1 - x0; H = int(round(W * (y1 - y0) / q)); cam.matrix_world = M; cam.data.type = "PERSP"; cam.data.sensor_fit = "HORIZONTAL"; cam.data.sensor_width = 36; cam.data.lens = f / q * 36
    if W >= H: cam.data.shift_x = .5 - (cx - x0) / q; cam.data.shift_y = ((cy - y0) - (y1 - y0) / 2) / q
    else: cam.data.shift_x = .5 - (cx - x0) / q; cam.data.shift_y = ((cy - y0) - (y1 - y0) / 2) / q
    u, v = ((x0 + x1) / 2 - cx) / f, ((y0 + y1) / 2 - cy) / f; d = np.array([u, v, 1.0]) @ R; ce = Vector([float(z) for z in np.array(c[:3]) + d * float(_q.get("dist", 330))]); lumiere(ce, (pos - ce).normalized(), float(_q.get("large", 60))); rend(os.path.join(OUT, n + ".png"), W, H)
