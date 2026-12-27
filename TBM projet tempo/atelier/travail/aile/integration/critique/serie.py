# -*- coding: utf-8 -*-
"""Images de controle d'une famille de pieces, dans n'importe quel etat, vues libres ou cameras calees sur des photos.
blender --background --python voir.py -- <fichier.blend> <dossier> [cle=valeur ...]
  vues=G,D,...                       vues types de famille.py (FA.VUES) ; plusieurs separees par des virgules
  photos=nom,nom                     cameras des photos (liste dans photos_<famille>.json, avec l'etat des commandes de la photo) ; image r_<nom>.png, a comparer avec superpose.py
  centre=x,y,a dir=dx,dy,da large=8 nom=detail   vue libre : centre dans H, direction de l'objet vers la camera, largeur du cadre en pouces
  ortho=1                            projection droite, sans perspective (a comparer avec un dessin) ; ratio=.8 : hauteur / largeur de l'image ; focale=85
  etat=cle:valeur,...                commandes (FA.CLES) ; les pieces de FA.CACHES disparaissent selon l'etat
  seul=NOM,NOM  cache=NOM,NOM        debuts de noms, groupes (os) ou modules a garder seuls / a cacher
  avec=<fichier.blend>[,<fichier>]   pieces de contexte ajoutees telles quelles (autre famille, avion)
  cote=g|d                           famille a deux cotes : montre les pieces communes et celles de ce cote (g par defaut) ; avec cote=d, l'image d'une vue nommee s'appelle <vue>_aile_droite.png
  taille=1100 ech=40 gris=1          largeur en pixels, echantillons, matiere grise uniforme (pour juger la forme)"""
import sys, os, math, json, time
sys.dont_write_bytecode = True
ICI = 'C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun'; sys.path.insert(0, ICI)
import chemin, famille as FA
import file_attente                                                             # quelques programmes a la fois, selon la memoire libre
import bpy, numpy as np
from mathutils import Matrix, Vector
import mouvement as K
A = sys.argv[sys.argv.index("--") + 1:]; BL, OUT = A[0], A[1]; Q = dict(a.split("=", 1) for a in A[2:]); IN = .0254; TR = os.path.dirname(ICI); os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=BL); SC = bpy.context.scene; VB3 = Matrix(((1, 0, 0), (0, 0, -1), (0, 1, 0))); VB = np.array(VB3); PIECES = [o for o in SC.objects if o.type == "MESH" and "os" in o]; REPOS = {o.name: o.matrix_world.copy() for o in PIECES}


for f in [f for f in Q.get("avec", "").split(",") if f]:                              # pieces de contexte
    with bpy.data.libraries.load(f, link=False) as (src, dst): dst.objects = [n for n in src.objects]
    for o in dst.objects:
        if o and o.type == "MESH" and not o.hide_render: SC.collection.objects.link(o)
SOUPLES = {}


def pose(etat):
    """Applique un etat (dict) a toutes les pieces."""
    M = K.etat(**etat); e = {**K.CLES, **etat}; cache = {g for g, f in FA.CACHES.items() if f(e)}
    for o in PIECES:
        if o["os"] in cache or o.name in cache: o.hide_render = True
        elif o.get("vu", 1): o.hide_render = False
        if o["os"] in K.CHAINES:                                                    # cable souple a plusieurs os
            c = SOUPLES.get(o.name)
            if c is None: c = np.zeros(3 * len(o.data.vertices)); o.data.vertices.foreach_get("co", c); c = SOUPLES[o.name] = c.reshape(-1, 3)
            H = K.deforme(o["os"], e[K.CHAINES[o["os"]]["cle"]], np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1) / IN, M); o.data.vertices.foreach_set("co", (np.stack([H[:, 0], -H[:, 2], H[:, 1]], 1) * IN).ravel()); o.data.update(); continue
        m = M[o["os"]]; B = np.eye(4); B[:3, :3] = VB @ m[:3, :3] @ VB.T; B[:3, 3] = VB @ m[:3, 3] * IN
        if np.abs(m[:3, :3] @ m[:3, :3].T - np.eye(3)).max() > 1e-6 or o.name in SOUPLES:      # piece qui s'allonge (cable) : ses sommets sont deplaces
            c = SOUPLES.get(o.name)
            if c is None: c = np.zeros(3 * len(o.data.vertices)); o.data.vertices.foreach_get("co", c); c = SOUPLES[o.name] = c.reshape(-1, 3)
            o.data.vertices.foreach_set("co", (c @ B[:3, :3].T + B[:3, 3]).ravel()); o.data.update(); continue
        o.matrix_world = Matrix(B.tolist()) @ REPOS[o.name]


def choisi(o, L): return any(o.name.startswith(n) or o["os"] == n or o.get("module", "") == n for n in L)
COTE = Q.get("cote", "g")                                                          # les pieces propres a l'autre cote occupent la meme place : elles sont cachees


ETAT = K.lit(Q.get("etat", ""))
for o in PIECES:
    o.hide_render = ("seul" in Q and not choisi(o, Q["seul"].split(","))) or ("cache" in Q and choisi(o, Q["cache"].split(","))) or o.get("cote", "") not in ("", COTE); o["vu"] = 0 if o.hide_render else 1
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
cam = bpy.data.objects.new("CAM_CTRL", bpy.data.cameras.new("CAM_CTRL")); SC.collection.objects.link(cam); SC.camera = cam; cam.data.clip_start = .005; cam.data.clip_end = 400
LU = [bpy.data.objects.new("L%d" % i, bpy.data.lights.new("L%d" % i, "AREA")) for i in range(3)]
for l in LU:
    SC.collection.objects.link(l)


def lumiere(centre, d, large):
    """Trois panneaux : un haut a gauche de la camera, un bas a droite, un contre-jour."""
    c = VB3 @ Vector(centre) * IN; z = (VB3 @ Vector(d)).normalized(); x = Vector((0, 0, 1)).cross(z); x = x.normalized() if x.length > 1e-3 else Vector((1, 0, 0)); y = z.cross(x); R = max(large, 6) * IN * 2.0
    for l, (px, py, pz, en, t) in zip(LU, ((-.9, 1.0, 1.1, 1.0, .9), (1.2, -.35, .9, .35, .7), (.3, 1.1, -1.0, .8, .8))):
        v = x * px + y * py + z * pz; l.location = c + v * R; l.rotation_euler = (-v).to_track_quat("-Z", "Y").to_euler(); l.data.size = t * R; l.data.energy = 26 * en * R * R


def rend(f, W, H):
    SC.render.resolution_x, SC.render.resolution_y = W, H; SC.render.resolution_percentage = 100; SC.render.filepath = f; verrou = None; t0 = time.time()
    while verrou is None:                                                       # deux rendus a la fois au plus sur la carte graphique, tous agents confondus
        for i in range(2):
            v = os.path.join(chemin.ATELIER, "places", ".rendu%d" % i)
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


def vue(nom, centre, d, large, focale=None, ratio=None):
    focale = focale or float(Q.get("focale", 85)); ratio = ratio or float(Q.get("ratio", .8)); W = int(Q.get("taille", 1100)); c = VB3 @ Vector(centre) * IN; z = (VB3 @ Vector(d)).normalized(); up = Vector((0, 0, 1)); x = up.cross(z); x = x.normalized() if x.length > 1e-3 else Vector((1, 0, 0)); y = z.cross(x)
    cam.data.sensor_fit = "HORIZONTAL"; cam.data.sensor_width = 36; cam.data.lens = focale; cam.data.shift_x = cam.data.shift_y = 0; cam.data.type = "ORTHO" if Q.get("ortho") else "PERSP"; cam.data.ortho_scale = large * IN; cam.matrix_world = Matrix.Translation(c + z * large * IN * focale / 36) @ Matrix((x, y, z)).transposed().to_4x4(); lumiere(centre, d, large); rend(os.path.join(OUT, nom + ".png"), W, int(W * ratio))


# ---- serie : fichier JSON [{nom, centre, dir, large, etat, cote, ratio, focale, cache, seul, ortho, oeil, vise, ...}]
import json as _j
def visibles(q):
    c = q.get("cote", "g"); se = q.get("seul"); ca = q.get("cache")
    for o in PIECES:
        o.hide_render = bool((se and not choisi(o, se.split(","))) or (ca and choisi(o, ca.split(","))) or o.get("cote", "") not in ("", c)); o["vu"] = 0 if o.hide_render else 1
    for o in SC.objects:
        if o.type == "MESH" and "os" not in o: o.hide_render = bool(q.get("sans_avion"))
prev = None; CAMS = _j.load(open(Q["cams"], encoding="utf8")) if "cams" in Q else {}
for q in _j.load(open(Q["serie"], encoding="utf8")):
    if Q.get("noms") and q["nom"] not in Q["noms"].split(","): continue
    visibles(q); pose(K.lit(q.get("etat", ""))); Q["ortho"] = "1" if q.get("ortho") else ""
    if not q.get("ortho"): Q.pop("ortho", None)
    Q["taille"] = str(q.get("taille", Q.get("taille", 1400)))
    if "cam" in q:
        c = CAMS[q["cam"]]; R = np.array(c["R"], float); pos = np.array(c["pos"], float); cx, cy = c["cx"], c["cy"]; x0, y0, x1, y1 = q["rect"]
        if q.get("miroir"): S = np.diag([-1., 1., 1.]); R = R @ S; R[0] *= -1; pos = S @ pos; cx = c["w"] - cx; x0, x1 = c["w"] - x1, c["w"] - x0
        W = int(q.get("taille", 1400)); w = x1 - x0; H = int(round(W * (y1 - y0) / w)); k = w / W; M = (VB3 @ Matrix(R.tolist()).transposed() @ Matrix(((1, 0, 0), (0, -1, 0), (0, 0, -1)))).to_4x4(); M.translation = (VB3 @ Vector(pos.tolist())) * IN; cam.matrix_world = M
        cam.data.type = "PERSP"; cam.data.sensor_fit = "HORIZONTAL"; cam.data.sensor_width = 36; cam.data.lens = c["f"] / w * 36; cam.data.shift_x = .5 - (cx - x0) / w; cam.data.shift_y = ((cy - y0) - H * k / 2) / w; cam.data.clip_end = 4000
        ce = Vector(q["centre"]); lumiere(ce, (Vector(pos.tolist()) - ce).normalized(), q["large"]); rend(os.path.join(OUT, q["nom"] + ".png"), W, H); continue
    if "vue" in q: ce, di, la = FA.VUES[q["vue"]]
    else: ce, di, la = q["centre"], q["dir"], q["large"]
    if "oeil" in q:
        d = np.array(q["oeil"], float) - np.array(ce, float); D = float(np.linalg.norm(d)); di = d / D; q["focale"] = 36 * D / la
    vue(q["nom"], ce, di, la, q.get("focale"), q.get("ratio"))
