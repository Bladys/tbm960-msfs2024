# -*- coding: utf-8 -*-
"""Plusieurs vues de l'avion en une seule ouverture : reprend rendre_avion.py (lecture seule) jusqu'a la definition de vue(), puis execute un fichier de vues."""
import sys, os, json
sys.dont_write_bytecode = True
RACINE = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/"
SRC = RACINE + "avion/src/rendre_avion.py"
t = open(SRC, encoding="utf-8").read().replace("TBM960_ENSEMBLE.blend", "TBM960_MOTEUR.blend"); i = t.index('OUVERT = dict(PORTE_CABINE')
exec(compile(t[:i], SRC, "exec"), globals())
F = Q["vues"]


def quoi(points, *a, **k):
    Q["quoi"] = points
    try: vue(*a, **k)
    finally: Q.pop("quoi", None)


def livree(nom):
    for im in bpy.data.images:
        if not im.filepath: continue
        g = bpy.path.abspath(im.filepath).replace("\\", "/"); b = os.path.basename(g); d = os.path.basename(os.path.dirname(g))
        if not d.startswith("texture"): continue
        n = os.path.join(PROJET, nom, b)
        if not os.path.exists(n): n = os.path.join(PROJET, "texture", b)
        if os.path.exists(n) and os.path.normcase(os.path.abspath(n)) != os.path.normcase(os.path.abspath(g)): im.filepath = n; im.reload()


def calee(nom, c, cadre=None, k=1.0, soleil=(.75, .60, .45), force=1.0, avec_sol=True, **e):
    """camera calee (photo : f, R, pos, w, h ; video : f, R, C, cx, cy, taille) ; cadre x0,y0,x1,y1 en pixels de l'image ; k : agrandissement."""
    pose(e); sol.hide_render = not avec_sol
    W, H = c["taille"] if "taille" in c else (c["w"], c["h"]); cx, cy = c.get("cx", W / 2), c.get("cy", H / 2); R_ = Matrix(c["R"]); ctr = VB @ Vector(c.get("C", c.get("pos"))) * IN
    x0, y0, x1, y1 = cadre or (0, 0, W, H); w_, h_ = x1 - x0, y1 - y0; X, Y, Z = (VB @ Vector(R_[i]) for i in range(3)); cam.matrix_world = Matrix.Translation(ctr) @ Matrix((X, -Y, -Z)).transposed().to_4x4()
    cam.data.sensor_fit = "HORIZONTAL"; cam.data.dof.use_dof = False; cam.data.lens = c["f"] * 36 / w_; cam.data.shift_x = ((x0 + w_ / 2) - cx) / w_; cam.data.shift_y = -((y0 + h_ / 2) - cy) / w_
    s = VB @ Vector(soleil); so.rotation_euler = (-s).to_track_quat("-Z", "Y").to_euler(); so.data.energy = 4.2 * force
    SC.render.resolution_x, SC.render.resolution_y = int(w_ * k), int(h_ * k); SC.render.filepath = os.path.join(SORTIE, nom + ".png"); bpy.ops.render.render(write_still=True); print("RENDU", nom, "%.0f s" % (time.time() - T0), flush=True)


ETIRE = None
def etire(oui):
    """les cameras de la video sont dans une echelle axiale plus longue de 3,4 % (compartiment/rendre9.py)"""
    global ETIRE
    if oui and ETIRE is None:
        ETIRE = bpy.data.objects.new("ETIRE", None); SC.collection.objects.link(ETIRE)
        for q in list(bpy.data.objects):
            if q.parent is None and q is not ETIRE and q.type not in ("CAMERA", "LIGHT") and q.name != "SOL": q.parent = ETIRE; q.matrix_parent_inverse = Matrix()
    if ETIRE: ETIRE.scale = (1, 1.03413, 1) if oui else (1, 1, 1); ETIRE.location = (0, -1.280 * IN, 0) if oui else (0, 0, 0); bpy.context.view_layer.update()


PHOTOS = json.load(open(RACINE + "avion/src/fuselage/photos_fus.json"))["cameras"]; VIDEO = json.load(open(RACINE + "compartiment/cams9.json")); EXT = json.load(open(RACINE + "compartiment/cams_ext.json")); CAPOT = json.load(open(RACINE + "compartiment/photos_capot.json"))["cameras"]
exec(compile(open(F, encoding="utf-8").read(), F, "exec"), globals())
print("LOT FINI", F, flush=True)
