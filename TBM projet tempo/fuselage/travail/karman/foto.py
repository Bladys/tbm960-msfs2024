# recadrages libres dans les cameras des photos : -- <blend> <dossier> [options voir_fus] P nom:photo:x,y,a:large:ratio[:etat[:cache[:porte]]] ...   (porte=1 : le centre est donne porte fermee et suit la porte de cabine)
import sys, os, json
A = sys.argv[sys.argv.index("--") + 1:]; i = A.index("P"); VUES = A[i + 1:]; f = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/src/voir_fus.py"; sys.argv = sys.argv[:sys.argv.index("--") + 1] + A[:i]; __file__ = f
exec(compile(open(f, encoding="utf-8").read(), f, "exec"))
import cotes_fuselage as F, numpy as np
PH = json.load(open(os.path.join(ICI, "photos_fus.json"), encoding="utf8"))
for v in VUES:
    q = (v.split(":") + ["", "", ""])[:8]; c = PH["cameras"][q[1]]; ce = np.array([float(x) for x in q[2].split(",")]); large, ratio = float(q[3]), float(q[4]); et = q[5].replace("=", ":"); st = K.lit(et); pose(st)
    if q[7] == "1": ce = F.applique(F.etat(cabine=st.get("cabine", 0))["PORTE_CABINE"], ce[None])[0]
    ca = q[6].split(",") if q[6] else []
    for o in PIECES: o.hide_render = bool(ca and choisi(o, ca))
    R_ = np.array(c["R"]); pos_ = np.array(c["pos"]); Xc = R_ @ (ce - pos_); fo = c["f"]; w = large * fo / Xc[2]; u0, v0 = c["w"] / 2 + fo * Xc[0] / Xc[2], c["h"] / 2 + fo * Xc[1] / Xc[2]; x0, y0 = u0 - w / 2, v0 - w * ratio / 2
    W = int(Q.get("taille", 1200)); H = int(W * ratio); k = w / W; R = Matrix(c["R"]); pos = Vector(c["pos"]); M = (VB3 @ R.transposed() @ Matrix(((1, 0, 0), (0, -1, 0), (0, 0, -1)))).to_4x4(); M.translation = (VB3 @ pos) * IN; cam.matrix_world = M
    cam.data.sensor_fit = "HORIZONTAL"; cam.data.sensor_width = 36; cam.data.lens = fo / w * 36; cam.data.shift_x = .5 - (c["w"] / 2 - x0) / w; cam.data.shift_y = ((c["h"] / 2 - y0) - H * k / 2) / w; cv = Vector([float(x) for x in ce]); lumiere(cv, (pos - cv).normalized(), large); rend(os.path.join(OUT, "p_%s.png" % q[0]), W, H)
