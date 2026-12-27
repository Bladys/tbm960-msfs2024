# -*- coding: utf-8 -*-
"""Copie de avion/vignettes_avion.py pour la livree Raystudio N530VX : memes cadrages et meme eclairage pour les vignettes, plus les vues de la planche de comparaison.
blender --background --factory-startup --python vignettes_rs.py -- <dossier du projet, lu seulement> <dossier de sortie> <facteur> <echantillons> <vues> <dossiers de textures separes par ;>"""
import sys, os, math, time
sys.dont_write_bytecode = True
import bpy
from mathutils import Vector, Matrix

A = sys.argv[sys.argv.index("--") + 1:]
PROJET, SORTIE, FACTEUR, ECH = A[0], A[1], float(A[2]), int(A[3])
CHOIX = A[4].split(",")
TEXTURES = A[5].split(";") + [os.path.join(PROJET, "texture")]
os.makedirs(SORTIE, exist_ok=True)
EMPREINTE = os.stat(os.path.join(PROJET, "TBM960_ENSEMBLE.blend")).st_mtime_ns
bpy.ops.wm.open_mainfile(filepath=os.path.join(PROJET, "TBM960_ENSEMBLE.blend"))
SC = bpy.context.scene
CMD = bpy.data.objects["COMMANDES"]
IN, T0 = .0254, time.time()
VB = Matrix(((1, 0, 0), (0, 0, -1), (0, 1, 0)))          # x gauche de l'avion, y haut, z vers le nez -> axes Blender

SC.render.engine = "CYCLES"
bpy.ops.preferences.addon_enable(module="cycles")
pr = bpy.context.preferences.addons["cycles"].preferences
CPU = os.environ.get("RS_CPU") == "1"                     # simulateur ouvert : processeur seul, jamais la carte graphique
for t in (() if CPU else ("OPTIX", "CUDA")):
    try:
        pr.compute_device_type = t
        pr.get_devices()
        if any(d.type == t for d in pr.devices):
            break
    except Exception:
        pass
if CPU:
    pr.compute_device_type = "NONE"
    SC.cycles.device = "CPU"
    SC.cycles.denoising_use_gpu = False
    SC.render.threads_mode, SC.render.threads = "FIXED", 4
    SC.render.use_simplify = True
    SC.cycles.texture_limit_render = "1024"                # memoire : textures reduites, assez fines pour des vignettes (7 texels par pouce contre 3 pixels)
    print("PROCESSEUR SEUL", SC.cycles.device, pr.compute_device_type, SC.render.threads, SC.cycles.texture_limit_render, flush=True)
else:
    for d in pr.devices:
        d.use = d.type != "CPU"
    SC.cycles.device = "GPU"
SC.cycles.samples = ECH
SC.cycles.use_denoising = True
SC.cycles.max_bounces = 10
SC.view_settings.view_transform = "AgX"
SC.view_settings.look = "AgX - Medium High Contrast"
SC.render.image_settings.file_format = "PNG"
SC.render.image_settings.color_mode = "RGBA"

for o in list(bpy.data.collections["PRESENTATION"].objects):
    if o.type == "LIGHT":
        bpy.data.objects.remove(o)
w = bpy.data.worlds.new("STUDIO")
SC.world = w
w.use_nodes = True
nt = w.node_tree
N, L = nt.nodes, nt.links
N.clear()


def rampe(source, *pts):
    r = N.new("ShaderNodeValToRGB")
    e = r.color_ramp.elements
    e[0].position, e[0].color = pts[0][0], (*pts[0][1], 1)
    e[1].position, e[1].color = pts[-1][0], (*pts[-1][1], 1)
    for p, c in pts[1:-1]:
        e.new(p).color = (*c, 1)
    r.color_ramp.interpolation = "EASE"
    L.new(source, r.inputs[0])
    return r.outputs[0]


tc = N.new("ShaderNodeTexCoord")
s = N.new("ShaderNodeSeparateXYZ")
L.new(tc.outputs["Generated"], s.inputs[0])
m = N.new("ShaderNodeMapRange")
m.inputs["From Min"].default_value = -1
L.new(s.outputs["Z"], m.inputs[0])
ciel = rampe(m.outputs[0], (0, (.27, .26, .25)), (.47, (.36, .35, .33)), (.53, (.62, .64, .66)), (.75, (.95, .98, 1.02)), (1, (1.25, 1.28, 1.32)))
d = N.new("ShaderNodeVectorMath")
d.operation = "DISTANCE"
L.new(tc.outputs["Window"], d.inputs[0])
d.inputs[1].default_value = (.5, .52, 0)
fond = rampe(d.outputs["Value"], (0, (.60, .585, .555)), (.45, (.40, .39, .37)), (.8, (.20, .195, .185)))
lp, mix = N.new("ShaderNodeLightPath"), N.new("ShaderNodeMixShader")
b1, b2, out = N.new("ShaderNodeBackground"), N.new("ShaderNodeBackground"), N.new("ShaderNodeOutputWorld")
b1.inputs[1].default_value = .62
L.new(ciel, b1.inputs[0])
L.new(fond, b2.inputs[0])
L.new(lp.outputs["Is Camera Ray"], mix.inputs[0])
L.new(b1.outputs[0], mix.inputs[1])
L.new(b2.outputs[0], mix.inputs[2])
L.new(mix.outputs[0], out.inputs[0])
LUM = []
for p, e, tx, ty in (((2.6, 2.6, 3.0), 210, 3.4, .9), ((-3.2, 1.6, 1.2), 120, 1.2, 3.0), ((.5, 3.4, -4.4), 170, 3.2, 1.2)):
    l = bpy.data.lights.new("PANNEAU", "AREA")
    l.shape = "RECTANGLE"
    l.size, l.size_y, l.energy = tx, ty, e
    o = bpy.data.objects.new("PANNEAU", l)
    SC.collection.objects.link(o)
    LUM.append((o, Vector(p), e, tx, ty))
cam = SC.camera
cam.data.clip_start, cam.data.clip_end = .01, 200


def variante():
    n = 0
    for im in bpy.data.images:
        nom = os.path.basename(bpy.path.abspath(im.filepath).replace("\\", "/"))
        if nom.startswith("TBM960_"):
            v = next((os.path.join(d, nom) for d in TEXTURES if os.path.exists(os.path.join(d, nom))), None)
            if v and os.path.normcase(os.path.normpath(bpy.path.abspath(im.filepath))) != os.path.normcase(os.path.normpath(v)):
                im.filepath = v
                im.reload()
                n += os.path.normcase(os.path.dirname(v)) == os.path.normcase(os.path.normpath(TEXTURES[0]))
    print("TEXTURES de la livree branchees :", n, flush=True)


def vue(nom, px, centre, direction, largeur, transparent, portes=0, tour=18, focale=85, pas=19.5, ortho=False, miroir=(1, 1), haut=(0, 0, 1), k_lum=1.0, contre=1.0):
    """px : taille finale ; centre en pouces ; direction de l'objet vers la camera ; largeur du cadre au centre, en pouces."""
    if CHOIX and nom not in CHOIX:
        return
    for o in bpy.data.objects:
        if o.type == "MESH":
            o.hide_render = False
    for c in bpy.data.collections:
        c.hide_render = False
    for c_ in ("PORTE_GAUCHE", "PORTE_DROITE", "BOUCHON_HUILE", "ISSUE_SECOURS", "PORTE_OXYGENE"):
        CMD[c_] = 0.0
    for c_ in ("PORTE_CABINE", "PORTE_PILOTE", "COFFRE_AVANT"):
        CMD[c_] = float(portes)
    CMD["PRISE_DE_PARC"] = 0.0
    CMD["ROTATION_HELICE"], CMD["TRAIN"], CMD["AMORTISSEUR"], CMD["BRAQUAGE"] = float(tour), 100.0, 68.0, 0.0
    CMD.update_tag()
    f = 90 - pas
    SC.frame_set(int(math.floor(f)), subframe=f - math.floor(f))
    v = (VB @ Vector(direction)).normalized()
    c = VB @ Vector(centre) * IN
    x = Vector(haut).cross(v).normalized()
    y = v.cross(x)
    cam.data.lens = focale
    cam.data.type = 'ORTHO' if ortho else 'PERSP'
    cam.data.ortho_scale = largeur * IN
    cam.matrix_world = Matrix.Translation(c + v * largeur * IN * focale / 36) @ Matrix((x, y, v)).transposed().to_4x4()
    k = largeur / 140
    for o, p, e, tx, ty in LUM:
        q = VB @ Vector((p[0] * miroir[0], p[1], p[2] * miroir[1])) * k
        o.location = c + q
        o.rotation_euler = (-q).to_track_quat("-Z", "Y").to_euler()
        o.data.energy = e * k * k * k_lum * (contre if o is LUM[2][0] else 1)
        o.data.size, o.data.size_y = tx * k, ty * k
    SC.render.film_transparent = transparent
    SC.render.resolution_percentage = 100
    SC.render.resolution_x, SC.render.resolution_y = int(round(px[0] * FACTEUR)), int(round(px[1] * FACTEUR))
    SC.render.filepath = os.path.join(SORTIE, nom + ".png")
    bpy.ops.render.render(write_still=True)
    print("RENDU", nom, SC.render.resolution_x, SC.render.resolution_y, "%.0f s" % (time.time() - T0), flush=True)


variante()
TROIS_QUARTS, PROFIL = (.70, .17, .69), (.985, .06, .16)
C0 = (0, 14, -185)                                   # milieu de l'avion : du cone (a = 26) au bout de la queue (a = -399)
vue("thumbnail_rs", (720, 344), C0, TROIS_QUARTS, 450, False)
vue("button_rs", (830, 260), (0, 23, -185), TROIS_QUARTS, 720, True)
vue("side_rs", (930, 340), (0, 22, -187), PROFIL, 500, True)
# planche : les cinq vues de l'utilisateur, orthographiques, puis trois quarts et gros plans
vue("p_gauche", (1900, 700), (0, 22, -188), (1, 0, 0), 462, True, ortho=True, miroir=(1, 1))
vue("p_droite", (1900, 700), (0, 22, -188), (-1, 0, 0), 462, True, ortho=True, miroir=(-1, 1))
vue("p_avant", (1900, 700), (0, 14, 0), (0, 0, 1), 520, True, ortho=True)
vue("p_arriere", (1900, 700), (0, 14, 0), (0, 0, -1), 520, True, ortho=True, miroir=(-1, -1), contre=0.0)   # sans contre-jour : son reflet rasant blanchissait les ailes noires
vue("p_dessus", (1900, 1640), (0, 0, -188), (0, 1, 0), 520, True, ortho=True, haut=(0, -1, 0))
vue("p_dessous", (1900, 1640), (0, 0, -188), (0, -1, 0), 520, True, ortho=True, haut=(0, -1, 0), k_lum=1.0)
vue("p_tq_gauche", (1900, 1000), (0, 14, -172), (.72, .17, .74), 470, True)
vue("p_tq_droite", (1900, 1000), (0, 14, -172), (-.72, .17, .74), 470, True, miroir=(-1, 1))
vue("p_tq_arriere", (1900, 1000), (0, 20, -205), (.74, .22, -.68), 500, True, miroir=(1, -1))
vue("p_tq_arriere_d", (1900, 1000), (0, 20, -205), (-.74, .22, -.68), 500, True, miroir=(-1, -1))
vue("g_capot", (1500, 850), (22, -4, -58), (.93, .06, .36), 135, True)
vue("g_capot_d", (1500, 850), (-22, -4, -58), (-.93, .06, .36), 135, True, miroir=(-1, 1))
vue("g_derive", (1200, 1000), (0, 58, -352), (.95, .10, -.10), 128, True, miroir=(1, -1))
vue("g_derive_d", (1200, 1000), (0, 58, -352), (-.95, .10, -.10), 128, True, miroir=(-1, -1))
vue("g_helice", (1000, 1000), (0, 0, 0), (.20, .06, .97), 104, True)
vue("g_ailette", (1200, 800), (246, 10, -158), (.70, .20, .62), 46, True)
assert os.stat(os.path.join(PROJET, "TBM960_ENSEMBLE.blend")).st_mtime_ns == EMPREINTE, "le fichier source a change"
print("FINI, source intacte")
