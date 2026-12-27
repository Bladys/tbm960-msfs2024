# rendu depuis la caméra calée d'une photo : blender --background --python photo.py -- <blend> <dossier> cams=hegm:x0:y0:w:h:larg,... [avec= gris= ...]
import sys, os, json
CO = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun"
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, CO)
import voir
from mathutils import Matrix, Vector
voir.SC.render.film_transparent = bool(voir.Q.get('alpha')); voir.SC.render.image_settings.color_mode = 'RGBA' if voir.Q.get('alpha') else 'RGB'
C = json.load(open(os.path.join(ICI, "cams.json"))); Q = voir.Q
DECALE = {"hegm": (0, .02, -.47), "eb554": (0, .21, -.45), "n694": (0, .21, -.45), "a980": (0, .21, -.45), "n850b": (0, 0, 0)}      # le radar a bougé depuis le calage des caméras : on les déplace d'autant
for t in Q["cams"].split(","):
    n, x0, y0, w, h, larg = t.split(":")[:6]; nom = (t.split(":") + [n])[6]; c = C[n]; x0, y0, w, h, larg = float(x0), float(y0), float(w), float(h), int(larg); R = Matrix(c["R"]); pos = Vector(c["pos"]) + (Vector(DECALE.get(n, (0, 0, 0))) if not Q.get("sans_decale") else Vector((0, 0, 0))); cx, cy, f = c["cx"], c["cy"], c["f"]
    M = (voir.VB3 @ R.transposed() @ Matrix(((1, 0, 0), (0, -1, 0), (0, 0, -1)))).to_4x4(); M.translation = (voir.VB3 @ pos) * .0254; cam = voir.cam; cam.matrix_world = M; d = cam.data; d.type = "PERSP"; d.sensor_fit = "HORIZONTAL"; d.sensor_width = 36; d.lens = f / w * 36; d.shift_x = .5 - (cx - x0) / w; d.shift_y = ((cy - y0) - h / 2) / w
    ce = Vector([float(q) for q in Q.get("vers", "178,-4,-135").split(",")]); voir.lumiere(ce, (pos - ce).normalized(), float(Q.get("champ", 40))); voir.rend(os.path.join(voir.OUT, "cam_%s.png" % nom), larg, int(round(larg * h / w)))
