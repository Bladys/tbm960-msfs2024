# -*- coding: utf-8 -*-
"""Images de controle du train avant, dans n'importe quel etat, vues libres ou cameras calees sur les photos.
blender --background --python voir_train.py -- <fichier.blend> <dossier> [cle=valeur ...]
  vues=AVG,AVD,G,D,AV,AR,DESSOUS,PUITS      vues types ; plusieurs separees par des virgules
  photos=gar_haut,28kemb,...                 cameras des photos (compression et braquage de la photo appliques) ; fait aussi la planche photo | contour | rendu : s_<vue>.jpg
  centre=x,y,a dir=dx,dy,da large=8 nom=detail   vue libre : centre dans H, direction de l'objet vers la camera, largeur du cadre en pouces (ajouter T=1 pour donner centre et dir dans le repere de la jambe)
  etat=sortie,compression,braquage,roue      ex. etat=1,0,0,0 (statique) ; compression "air" = amortisseur detendu
  seul=NOM,NOM  cache=NOM,NOM                debuts de noms, groupes (os) ou modules a garder seuls / a cacher
  taille=1100 ech=40 gris=1                  largeur en pixels, echantillons, matiere grise uniforme (pour juger la forme)"""
import sys, os, math, json, time
sys.dont_write_bytecode = True
ICI = r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/src"; sys.path.insert(0, ICI)
import bpy, numpy as np
from mathutils import Matrix, Vector
import cotes_train as K
A = sys.argv[sys.argv.index("--") + 1:]; BL, OUT = A[0], A[1]; Q = dict(a.split("=", 1) for a in A[2:]); IN = .0254; TR = os.path.dirname(ICI); os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=BL); SC = bpy.context.scene; VB3 = Matrix(((1, 0, 0), (0, 0, -1), (0, 1, 0))); VB = np.array(VB3); PIECES = [o for o in SC.objects if o.type == "MESH" and "os" in o]; REPOS = {o.name: o.matrix_world.copy() for o in PIECES}


def pose(etat):
    """Applique l'etat (sortie, compression, braquage, roue) a toutes les pieces."""
    M = K.etat(*etat)
    for o in PIECES:
        m = M[o["os"]]; B = np.eye(4); B[:3, :3] = VB @ m[:3, :3] @ VB.T; B[:3, 3] = VB @ m[:3, 3] * IN; o.matrix_world = Matrix(B.tolist()) @ REPOS[o.name]


def choisi(o, L): return any(o.name.startswith(n) or o["os"] == n or o.get("module", "") == n for n in L)


E = Q.get("etat", "1,0,0,0").split(","); ETAT = (float(E[0]), None if E[1] == "air" else float(E[1]), float(E[2]) if len(E) > 2 else 0., float(E[3]) if len(E) > 3 else 0.)
for o in PIECES:
    o.hide_render = ("seul" in Q and not choisi(o, Q["seul"].split(","))) or ("cache" in Q and choisi(o, Q["cache"].split(",")))
if Q.get("gris"):
    g = bpy.data.materials.new("GRIS"); g.use_nodes = True; b = next(n for n in g.node_tree.nodes if n.type == "BSDF_PRINCIPLED"); b.inputs["Base Color"].default_value = (.42, .42, .42, 1); b.inputs["Roughness"].default_value = .38
    for o in PIECES:
        for s in o.material_slots:
            s.material = g
SC.render.engine = "CYCLES"
try:
    pr = bpy.context.preferences.addons["cycles"].preferences; pr.compute_device_type = "OPTIX"; pr.get_devices()
    for d in pr.devices:
        d.use = d.type != "CPU"
    SC.cycles.device = "GPU"
except Exception as e:
    print(e)
SC.cycles.samples = int(Q.get("ech", 40)); SC.cycles.use_denoising = True; SC.cycles.max_bounces = 6; SC.render.image_settings.file_format = "PNG"; SC.view_settings.view_transform = "AgX"; SC.view_settings.look = "AgX - Medium High Contrast"
w = bpy.data.worlds.new("CTRL"); SC.world = w; w.use_nodes = True; nt = w.node_tree; nt.nodes.clear(); tc = nt.nodes.new("ShaderNodeTexCoord"); sx = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Generated"], sx.inputs[0]); mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = -1; nt.links.new(sx.outputs["Z"], mr.inputs[0])
rp = nt.nodes.new("ShaderNodeValToRGB"); e = rp.color_ramp.elements; e[0].position, e[0].color = 0, (.17, .165, .16, 1); e[1].position, e[1].color = 1, (1.1, 1.14, 1.2, 1); q = e.new(.47); q.color = (.24, .23, .22, 1); q = e.new(.54); q.color = (.52, .55, .58, 1); nt.links.new(mr.outputs[0], rp.inputs[0]); bg = nt.nodes.new("ShaderNodeBackground"); ow = nt.nodes.new("ShaderNodeOutputWorld"); nt.links.new(rp.outputs[0], bg.inputs[0]); nt.links.new(bg.outputs[0], ow.inputs[0]); bg.inputs[1].default_value = .8
if Q.get("ciel"):                                                              # lumiere de ciel seule : le clair vient d'en haut, comme sur la photo de face
    for x in list(e)[1:-1]: e.remove(x)
    e[0].position, e[0].color = .30, (.10, .10, .10, 1); e[1].position, e[1].color = 1.0, (1.6, 1.6, 1.65, 1); x = e.new(.50); x.color = (.30, .30, .31, 1); x = e.new(.66); x.color = (.95, .95, .98, 1); bg.inputs[1].default_value = 1.0
cam = bpy.data.objects.new("CAM_CTRL", bpy.data.cameras.new("CAM_CTRL")); SC.collection.objects.link(cam); SC.camera = cam; cam.data.clip_start = .005; cam.data.clip_end = 200
LU = [bpy.data.objects.new("L%d" % i, bpy.data.lights.new("L%d" % i, "AREA")) for i in range(3)]
for l in LU:
    SC.collection.objects.link(l)


def lumiere(centre, d, large):
    """Trois panneaux : un haut a gauche de la camera, un bas a droite, un contre-jour."""
    c = VB3 @ Vector(centre) * IN; z = (VB3 @ Vector(d)).normalized(); x = Vector((0, 0, 1)).cross(z); x = x.normalized() if x.length > 1e-3 else Vector((1, 0, 0)); y = z.cross(x); R = max(large, 6) * IN * 2.0
    for l, (px, py, pz, en, t) in zip(LU, ((-.9, 1.0, 1.1, 1.0, .9), (1.2, -.35, .9, .35, .7), (.3, 1.1, -1.0, .8, .8))):
        v = x * px + y * py + z * pz; l.location = c + v * R; l.rotation_euler = (-v).to_track_quat("-Z", "Y").to_euler(); l.data.size = t * R; l.data.energy = 0.0 if Q.get("ciel") else 26 * en * R * R


def rend(f, W, H):
    SC.render.resolution_x, SC.render.resolution_y = W, H; SC.render.resolution_percentage = 100; SC.render.filepath = f; verrou = None; t0 = time.time()
    while verrou is None:                                                       # deux rendus a la fois au plus sur la carte graphique, tous agents confondus
        for i in range(2):
            v = os.path.join(TR, "travail", ".rendu%d" % i)
            try:
                if os.path.exists(v) and time.time() - os.path.getmtime(v) > 240: os.remove(v)
                os.close(os.open(v, os.O_CREAT | os.O_EXCL)); verrou = v; break
            except OSError:
                pass
        else:
            time.sleep(1.5)
            if time.time() - t0 > 400: break
    try:
        bpy.ops.render.render(write_still=True)
    except RuntimeError as e:
        print("carte graphique indisponible, rendu par le processeur :", str(e)[:120]); SC.cycles.device = "CPU"; bpy.ops.render.render(write_still=True)
    finally:
        if verrou and os.path.exists(verrou): os.remove(verrou)
    print("RENDU", f, flush=True)


def vue(nom, centre, d, large, focale=85, ratio=.8):
    W = int(Q.get("taille", 1100)); c = VB3 @ Vector(centre) * IN; z = (VB3 @ Vector(d)).normalized(); up = Vector((0, 0, 1)); x = up.cross(z); x = x.normalized() if x.length > 1e-3 else Vector((1, 0, 0)); y = z.cross(x)
    cam.data.sensor_fit = "HORIZONTAL"; cam.data.sensor_width = 36; cam.data.lens = focale; cam.data.shift_x = cam.data.shift_y = 0; cam.matrix_world = Matrix.Translation(c + z * large * IN * focale / 36) @ Matrix((x, y, z)).transposed().to_4x4(); lumiere(centre, d, large); rend(os.path.join(OUT, nom + ".png"), W, int(W * ratio))


pose(ETAT)
TYPES = dict(AVG=((0, -37, -48), (.75, -.08, 1), 38), AVD=((0, -37, -48), (-.75, -.08, 1), 38), G=((0, -37, -52), (1, -.05, .02), 42), D=((0, -37, -52), (-1, -.05, .02), 42), AV=((0, -37, -48), (.02, -.06, 1), 36), AR=((0, -36, -55), (.12, -.12, -1), 36), DESSOUS=((0, -28, -66), (.02, -1, .16), 56), PUITS=((0, -20, -66), (-.32, -.62, -1), 44))
for v in Q.get("vues", "").split(","):
    if v:
        vue(v, *TYPES[v])
if "centre" in Q:
    c, d = ([float(x) for x in Q[k].split(",")] for k in ("centre", "dir")); c, d = (K.t(*c), K.dt(*d)) if Q.get("T") else (c, d); vue(Q.get("nom", "detail"), c, d, float(Q.get("large", 8)))
if "photos" in Q:
    cams, vues = (json.load(open(os.path.join(TR, "travail", "bas", f))) for f in ("cameras_bas.json", "vues_bas.json"))
    for v in Q["photos"].split(","):
        q = vues[v]; c = cams[q["photo"]]; pose((ETAT[0], c.get("compression", 0.), c.get("braquage", 0.), 0.) if "etat" not in Q else ETAT); W, H = 1172, 938; k = q["w"] / W; f = c["f"]; cx, cy = c["c"]
        R = Matrix(c["R"]); t = Vector(c["t"]); pos = -(R.transposed() @ t); M = (VB3 @ R.transposed() @ Matrix(((1, 0, 0), (0, -1, 0), (0, 0, -1)))).to_4x4(); M.translation = (VB3 @ pos) * IN; cam.matrix_world = M
        cam.data.sensor_fit = "HORIZONTAL"; cam.data.sensor_width = 36; cam.data.lens = f / q["w"] * 36; cam.data.shift_x = .5 - (cx - q["x0"]) / q["w"]; cam.data.shift_y = ((cy - q["y0"]) - H * k / 2) / q["w"]; ce = Vector((0, -34, -50)); lumiere(ce, (pos - ce).normalized(), 34); rend(os.path.join(OUT, "r_%s.png" % v), W, H)
