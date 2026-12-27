# -*- coding: utf-8 -*-
"""rendu.py : vues standard du poste (Cycles, carte graphique), plusieurs images par processus.

import rendu
rendu.prepare(lumiere="studio")                       # "studio", "jour", "nuit"
rendu.oeil("images/oeil.png")                          # oeil du pilote, champ du jeu
rendu.face(repere.PLANS["ecran"], 0, 0, 1000, "images/face.png")
rendu.vise((9.3, 19.4, -114), "images/gros.png", d=250, cap=25, site=20)
Les points sont dans H, en pouces ; les longueurs d et largeur en mm ; cap > 0 : la camera se decale vers la droite du pilote, site > 0 : vers le haut."""
import math, os, time
import bpy
import numpy as np
from mathutils import Matrix, Vector
import repere as R

TAILLE = (1280, 720); _L = {"genre": "studio"}


def gpu():
    pr = bpy.context.preferences.addons["cycles"].preferences
    for t in ("OPTIX", "CUDA"):
        try:
            pr.compute_device_type = t; pr.get_devices()
            if any(d.type == t for d in pr.devices): break
        except Exception: pass
    for d in pr.devices: d.use = d.type != "CPU"
    bpy.context.scene.cycles.device = "GPU" if any(d.type != "CPU" for d in pr.devices) else "CPU"


def prepare(lumiere="studio", ech=64, taille=TAILLE, haut=None):
    """haut=True : montre la forme haute et cache la basse ; False : l'inverse ; None : ne touche a rien."""
    S = bpy.context.scene; S.render.engine = "CYCLES"; gpu(); S.cycles.samples = ech; S.cycles.use_adaptive_sampling = True; S.cycles.adaptive_threshold = .06; S.cycles.adaptive_min_samples = 12; S.cycles.use_denoising = True
    try: S.cycles.denoiser = "OPENIMAGEDENOISE"; S.cycles.denoising_use_gpu = True
    except Exception: pass
    S.cycles.max_bounces = 4; S.cycles.diffuse_bounces = 2; S.cycles.glossy_bounces = 2; S.cycles.transparent_max_bounces = 12; S.cycles.caustics_reflective = S.cycles.caustics_refractive = False; S.render.resolution_x, S.render.resolution_y = taille; S.render.resolution_percentage = 100; S.render.use_persistent_data = True; S.render.image_settings.file_format = "PNG"; S.render.film_transparent = False
    for v in ("Khronos PBR Neutral", "Standard"):
        try: S.view_settings.view_transform = v; break
        except TypeError: pass
    if haut is not None: montre(haut)
    lumieres(lumiere)


def montre(haut=True):
    """Choisit la forme visible : haute ou basse. Un objet bas sans forme haute reste visible dans les deux cas."""
    H, B = bpy.data.collections.get("HAUT"), bpy.data.collections.get("BAS"); a = {o.name.split("__")[0] for o in H.objects} if H else set()
    for o in (H.objects if H else ()): o.hide_render = not haut
    for o in (B.objects if B else ()): o.hide_render = haut and o.name in a


def lumieres(genre="studio"):
    """studio : gris neutre et trois panneaux attaches a la camera ; jour : ciel clair et soleil ; nuit : presque rien, seules les pieces lumineuses comptent."""
    S = bpy.context.scene; _L["genre"] = genre; w = S.world or bpy.data.worlds.new("monde"); S.world = w
    if not w.node_tree: w.use_nodes = True
    n = w.node_tree; n.nodes.clear(); o = n.nodes.new("ShaderNodeOutputWorld"); b = n.nodes.new("ShaderNodeBackground"); n.links.new(b.outputs[0], o.inputs[0]); b.inputs[0].default_value = {"studio": (.62, .64, .66, 1), "jour": (.62, .74, .92, 1), "nuit": (.02, .025, .04, 1)}[genre]; b.inputs[1].default_value = {"studio": .85, "jour": 1.1, "nuit": .05}[genre]
    for l in [l for l in bpy.data.objects if l.type == "LIGHT" and l.name.startswith("rendu_")]: bpy.data.objects.remove(l)
    if genre == "jour": s = bpy.data.lights.new("rendu_soleil", "SUN"); s.energy = 2.6; s.angle = .01; s.color = (1, .95, .88); q = bpy.data.objects.new("rendu_soleil", s); S.collection.objects.link(q); q.rotation_euler = Vector((-.35, .55, -.9)).to_track_quat("-Z", "Y").to_euler(); S.cycles.diffuse_bounces = 3; _appoint(20.0)
    if genre == "nuit": _appoint(.02)


def _appoint(w):
    """Lumiere douce derriere la tete du pilote, a l'interieur de la cabine : elle remplace la lumiere ambiante du jeu quand la coque ferme le poste. Invisible, meme dans les reflets."""
    a = bpy.data.lights.new("rendu_appoint", "AREA"); a.size = .6; a.energy = w; a.color = (1, .98, .95); o = bpy.data.objects.new("rendu_appoint", a); bpy.context.scene.collection.objects.link(o); p, v = (Vector(R.h_vers_blender(x).tolist()) for x in ((0, 29, -158), (0, 6, -114))); o.matrix_world = Matrix.Translation(p) @ (v - p).to_track_quat("-Z", "Y").to_matrix().to_4x4(); o.visible_camera = o.visible_glossy = False


def fond(couleur=None):
    """Couleur vue par la camera derriere tout le reste (l'eclairage ne change pas) : un magenta vif montre les trous entre les pieces. None : retire."""
    n = bpy.context.scene.world.node_tree; o = next(x for x in n.nodes if x.type == "OUTPUT_WORLD"); b = next(x for x in n.nodes if x.type == "BACKGROUND" and x.name != "fond")
    for x in [x for x in n.nodes if x.name in ("fond", "fond_m", "fond_l")]: n.nodes.remove(x)
    if couleur is None: n.links.new(b.outputs[0], o.inputs[0]); return
    f = n.nodes.new("ShaderNodeBackground"); f.name = "fond"; f.inputs[0].default_value = (*couleur, 1); m = n.nodes.new("ShaderNodeMixShader"); m.name = "fond_m"; l = n.nodes.new("ShaderNodeLightPath"); l.name = "fond_l"; n.links.new(l.outputs["Is Camera Ray"], m.inputs[0]); n.links.new(b.outputs[0], m.inputs[1]); n.links.new(f.outputs[0], m.inputs[2]); n.links.new(m.outputs[0], o.inputs[0])


def _panneaux(M, d):
    """Trois panneaux lumineux dans le repere de la camera, a l'echelle de la distance d (m) au sujet."""
    S = bpy.context.scene
    for l in [l for l in bpy.data.objects if l.type == "LIGHT" and l.name.startswith("rendu_p")]: bpy.data.objects.remove(l)
    if _L["genre"] != "studio": return
    for i, (p, t, e, c) in enumerate((((-.75, .85, .10), .80, 22.0, (1, .97, .93)), ((.95, .25, .15), .80, 8.0, (.92, .96, 1)), ((.10, 1.10, -.75), .60, 9.0, (1, 1, 1)))):
        a = bpy.data.lights.new("rendu_p%d" % i, "AREA"); a.size = t * d; a.energy = e * d * d; a.color = c; o = bpy.data.objects.new("rendu_p%d" % i, a); S.collection.objects.link(o); q = M @ Vector((p[0] * d, p[1] * d, p[2] * d)); v = M @ Vector((0, 0, -d)); o.matrix_world = Matrix.Translation(q) @ (v - q).to_track_quat("-Z", "Y").to_matrix().to_4x4()
        o.visible_camera = False


def _camera(oeil, vise, champ=None, ortho=None, haut=(0, 1, 0), d_lum=None):
    S = bpy.context.scene; o = bpy.data.objects.get("rendu_camera")
    if o is None: o = bpy.data.objects.new("rendu_camera", bpy.data.cameras.new("rendu_camera")); S.collection.objects.link(o)
    a, b = Vector(R.h_vers_blender(oeil).tolist()), Vector(R.h_vers_blender(vise).tolist()); z = (a - b).normalized(); h = Vector(R.dir_blender(np.asarray(haut, float)).tolist()); x = h.cross(z)
    if x.length < 1e-3: x = Vector((-1, 0, 0))
    x.normalize(); y = z.cross(x); M = Matrix((x, y, z)).transposed().to_4x4(); M.translation = a; o.matrix_world = M; c = o.data; c.clip_start = .005; c.clip_end = 50; S.camera = o; d = (a - b).length
    if ortho: c.type = "ORTHO"; c.ortho_scale = ortho * .001 * (1 if TAILLE[0] >= TAILLE[1] else TAILLE[0] / TAILLE[1])
    else: c.type = "PERSP"; c.sensor_fit = "HORIZONTAL"; c.angle = math.radians(champ or 40)
    _panneaux(M, d_lum or d); return o


def fait(f):
    S = bpy.context.scene; f = os.path.abspath(f).replace("\\", "/"); os.makedirs(os.path.dirname(f), exist_ok=True); t = time.time(); S.render.filepath = f; bpy.ops.render.render(write_still=True); print("image %s en %.0f s" % (f, time.time() - t), flush=True); return f


def dir_h(cap=0.0, site=0.0):
    """Direction de regard dans H : cap > 0 vers la droite du pilote, site > 0 vers le haut, en degres."""
    l, t = math.radians(cap), math.radians(site); return np.array([-math.sin(l) * math.cos(t), math.sin(t), math.cos(l) * math.cos(t)])


def oeil(f, cap=0.0, site=-17.0, champ=78.0, place=None):
    """Oeil du pilote de la consigne, champ horizontal du jeu (78 degres). place : autre oeil (pouces H)."""
    o = np.asarray(place if place is not None else R.OEIL, float); _camera(o, o + dir_h(cap, site) * 24, champ, d_lum=.7); return fait(f)


def jeu(f, champ=78.0):
    """Vue de depart reglee dans le jeu."""
    _camera(R.OEIL_JEU, R.OEIL_JEU + dir_h(R.CAP_JEU, R.SITE_JEU) * 28, champ, d_lum=.8); return fait(f)


def face(plan, u, v, largeur, f, recul=600):
    """Vue de face sans perspective d'une tole, centree en (u, v) mm, large de largeur mm."""
    _camera(plan.p(u, v, recul), plan.p(u, v), ortho=largeur, haut=plan.v, d_lum=max(largeur, 150) * .0012); return fait(f)


def vise(point, f, d=250.0, cap=20.0, site=20.0, champ=30.0, plan=None):
    """Gros plan ou trois quarts : camera a d mm du point, decalee de cap et site degres par rapport a la normale de la tole (ou a l'axe de l'avion)."""
    p = np.asarray(point, float); n, h = (plan.axes(*plan.uv(p)[:2])[2], plan.v) if plan is not None else (np.array([0, 0, -1.0]), np.array([0, 1.0, 0])); u = np.cross(h, n); c, s = math.radians(cap), math.radians(site); q = n * math.cos(c) * math.cos(s) + u * math.sin(c) * math.cos(s) + h * math.sin(s); _camera(p + q * d / 25.4, p, champ, haut=h); return fait(f)


def planche_contact(images, f, colonnes=3, largeur=520, titres=None):
    """Assemble plusieurs images en une (hors Blender ou dedans, avec numpy seul si Pillow manque)."""
    try: from PIL import Image, ImageDraw
    except ImportError: print("Pillow absent : lancez planche_contact avec le Python de l'atelier"); return None
    I = [Image.open(i).convert("RGB") for i in images]; I = [i.resize((largeur, round(i.height * largeur / i.width)), Image.LANCZOS) for i in I]; h = max(i.height for i in I); n = math.ceil(len(I) / colonnes); W = Image.new("RGB", (largeur * colonnes, h * n), (40, 40, 40))
    for k, i in enumerate(I): W.paste(i, ((k % colonnes) * largeur, k // colonnes * h))
    W.save(f); return f
