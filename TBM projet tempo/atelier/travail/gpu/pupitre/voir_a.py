# rendu sous l'angle approché de la planche A (camera calée dans refs/cale.py) : reprend voir.py sans le modifier
# blender --background --python voir_a.py -- <fichier.blend> <dossier> cam=<json> nom=.. [x0= y0= x1= y1=] [etat=..]
import sys, os, json
CO = os.environ.get("CO_VOIR") or r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun"
sys.path.insert(0, CO); __file__ = CO + "/voir.py"; exec(compile(open(__file__, encoding="utf-8").read(), __file__, "exec"), globals())
C = json.load(open(Q["cam"])); s, c = np.sin, np.cos; a, p, r = C["lacet"], C["tangage"], C["roulis"]
z = np.array([s(a) * c(p), s(p), c(a) * c(p)]); x = np.cross([0, 1, 0], z); x /= np.linalg.norm(x); y = np.cross(z, x); x, y = c(r) * x + s(r) * y, -s(r) * x + c(r) * y
x0, y0, x1, y1 = (float(Q.get(k, d)) for k, d in (("x0", 0), ("y0", 0), ("x1", C["w"]), ("y1", C["h"]))); w, h = x1 - x0, y1 - y0
M = Matrix([list(v) for v in np.stack([x, y, z], 1)]); Mw = (VB3 @ M).to_4x4(); pos = Vector(C["pos"]); Mw.translation = (VB3 @ pos) * IN; cam.matrix_world = Mw
cam.data.sensor_fit = "HORIZONTAL"; cam.data.sensor_width = 36; cam.data.type = "PERSP"; cam.data.lens = C["f"] / w * 36; cam.data.shift_x = .5 - (C["cx"] - x0) / w; cam.data.shift_y = ((C["cy"] - y0) - h / 2) / w
W = int(Q.get("taille", 1100)); ce = (0, 40, -4); lumiere(ce, tuple(z), 45); rend(os.path.join(OUT, Q.get("nom", "A") + ".png"), W, int(W * h / w))
