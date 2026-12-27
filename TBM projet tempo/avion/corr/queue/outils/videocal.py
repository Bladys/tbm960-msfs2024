# vues.py -- <projet> <sortie> <vues.json> [remplace=<module.blend>:NOM,NOM ...] : plusieurs vues libres de l'ensemble en une seule ouverture ; les pieces nommees sont remplacees par celles d'un module fraichement construit
import sys, os, json
sys.dont_write_bytecode = True
BASE = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion"; ICI = BASE + "/corr/queue/src/fuselage"; sys.path.insert(0, ICI)
ARG = sys.argv[sys.argv.index("--") + 1:]; VUES = json.load(open(ARG[2], encoding="utf-8")); REMP = [a.split("=", 1)[1] for a in ARG if a.startswith("remplace=")]; CACHE = sum([a.split("=", 1)[1].split(",") for a in ARG if a.startswith("cache=")], []); LARG = next((a.split("=")[1] for a in ARG if a.startswith("larg=")), "1100"); BR = [a for a in ARG if a.startswith("brut=")]
src = open(BASE + "/src/rendre_avion.py", encoding="utf-8").read(); src = src[:src.index("OUVERT = dict(PORTE_CABINE")]
sys.argv = ["blender", "--", ARG[0], ARG[1], "-", LARG, "40"]; exec(compile(src, "rendre_avion_debut", "exec"))
import numpy as np
from finitions import F as FINI
import atlas as AT
TEINTE = {"fuselage_ext": (.50, .515, .53), "ventre_ext": (.035, .035, .04)}      # teintes de la livree autour des pieces remplacees
def mat(n):
    k = "N_" + n; m = bpy.data.materials.get(k)
    if m is None:
        c, r, me = FINI[n][:3]; m = bpy.data.materials.new(k); m.use_nodes = True; b = next(x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED"); b.inputs["Base Color"].default_value = (*TEINTE.get(n, c), 1); b.inputs["Roughness"].default_value = r; b.inputs["Metallic"].default_value = me
        if n == "fuselage_ext": b.inputs["Base Color"].default_value = (.42, .44, .47, 1); b.inputs["Metallic"].default_value = .85; b.inputs["Roughness"].default_value = .24
    return m
for q in REMP:
    f, noms = q.rsplit(":", 1); noms = noms.split(",")
    with bpy.data.libraries.load(f, link=False) as (s_, d_): d_.objects = [n for n in s_.objects if any(n.startswith(x) for x in noms)]; charges = list(d_.objects)
    for n, o in zip(charges, d_.objects):
        SC.collection.objects.link(o); bpy.context.view_layer.update(); AT.normales_ponderees(o)
        for i, sl in enumerate(o.material_slots): b = sl.material.name; b = b[:-4] if b[-4:-3] == "." else b; o.data.materials[i] = mat(b)
        v = bpy.data.objects.get(n)
        if v is not None and v is not o: v.hide_render = True; v.hide_viewport = True
        print("REMPLACE", n, "->", o.name, len(o.data.polygons), "faces")
for n in CACHE:
    for o in bpy.data.objects:
        if o.name.startswith(n): o.hide_render = True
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



VIDEO = json.load(open("C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/compartiment/cams9.json")); etire(True)
for w in VUES: calee(w["nom"], VIDEO[w["cam"]], w.get("cadre"), w.get("k", 1.0), soleil=tuple(w.get("soleil", (.8, .45, .2))), avec_sol=False, PORTE_GAUCHE=100, PORTE_DROITE=w.get("droite", 0), ROTATION_HELICE=0)
