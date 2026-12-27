# -*- coding: utf-8 -*-
"""rendu depuis une camera calee sur une photo : vuecam.py -- fichier.blend dossier cams=nom:x0:y0:x1:y1:taille[:etat],... [cote=1|-1] [options de voir.py]
reutilise voir.py tel quel (rien d'ecrit dans le dossier commun)"""
import sys, json, os
CO = r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun"; TRV = r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/puits"
sys.path.insert(0, CO); g = globals(); g["__file__"] = CO + "/voir.py"; exec(compile(open(CO + "/voir.py", encoding="utf8").read(), CO + "/voir.py", "exec"), g)
CJ = json.load(open(TRV + "/ref/cam.json"))
def affine(cote):
    """repere Blender (m) -> repere du dessin des cameras (bras, y, z en m)"""
    A = np.array([[0, 1.0, 0, 43.25 * .0254], [-cote, 0, 0, 0], [0, .9306 / 39.8203, 1 / (.0254 * 39.8203), (58.68 + .9306 * 43.25 * .0254) / 39.8203], [0, 0, 0, 1]]); return A
ORIG = {o.name: o.data for o in SC.objects if o.type == "MESH"}
for spec in Q["cams"].split(","):
    k = spec.split(":"); n = k[0]; x0, y0, x1, y1 = map(float, k[1:5]); W = int(k[5]); c = CJ[n]; et = k[6].replace("=", ":").replace("+", ",") if len(k) > 6 else ""
    for o in SC.objects:
        if o.type == "MESH" and o.name in ORIG: o.data = ORIG[o.name]
    for o in PIECES: o.matrix_world = REPOS[o.name]
    pose(K.lit(et)); w, h = x1 - x0, y1 - y0; HH = int(round(W * h / w)); R_, U_, F_ = (np.array(q, float) for q in c["axes"]); p = np.array(c["pos"], float)
    if c["dessin"]:
        cote = int(Q.get("miroir", 1)); A4 = affine(cote)
        bpy.context.view_layer.update()
        for o in SC.objects:                                                    # la transformation du dessin cisaille : elle passe par les sommets, une matrice d'objet la perdrait
            if o.type == "MESH" and not o.hide_render: me = o.data.copy(); me.transform(Matrix(A4.tolist()) @ o.matrix_world); o.data = me; o.matrix_world = Matrix.Identity(4)
    else: R_, U_, F_, p = (VB @ q for q in (R_, U_, F_, p)); p = p * IN
    for q in (R_, U_, F_): q /= np.linalg.norm(q)
    m = np.eye(4); m[:3, 0], m[:3, 1], m[:3, 2], m[:3, 3] = R_, U_, -F_, p; cam.matrix_world = Matrix(m.tolist()); cam.data.type = "PERSP"; cam.data.sensor_fit = "HORIZONTAL"; cam.data.sensor_width = 36; cam.data.lens = c["f"] / w * 36
    cam.data.shift_x = .5 - (c["W"] / 2 - x0) / w; cam.data.shift_y = ((c["H"] / 2 - y0) - h / 2) / w; cam.data.clip_start = .05; cam.data.clip_end = 2000
    B = np.array([(A4 @ np.r_[np.array(o.matrix_world.translation) * 0, 1])[:3] for o in PIECES[:1]]) if False else None; ce = np.array([70, -25, -157.0]); cb = VB @ ce * IN
    if c["dessin"]: cb = (A4 @ np.r_[cb, 1])[:3]
    for l, (dx, dy, dz, en, t) in zip(LU, ((-.9, 1.0, 1.1, 1.0, .9), (1.2, -.35, .9, .35, .7), (.3, 1.1, -1.0, .8, .8))):
        z = Vector((-F_).tolist()); x = Vector(R_.tolist()); y = Vector(U_.tolist()); v = x * dx + y * dy + z * dz; Rr = 60 * IN * 1.6; l.location = Vector(cb.tolist()) + v * Rr; l.rotation_euler = (-v).to_track_quat("-Z", "Y").to_euler(); l.data.size = t * Rr; l.data.energy = 26 * en * Rr * Rr
    if "monde" in Q: bg.inputs[1].default_value = float(Q["monde"])
    rend(os.path.join(OUT, "r_%s.png" % (Q.get("nom", "") + n)), W, HH)
