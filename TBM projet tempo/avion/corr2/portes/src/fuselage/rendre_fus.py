# -*- coding: utf-8 -*-
"""Images du fuselage avec ses textures finales, sur un parking, sans modifier les fichiers (Cycles, carte graphique si elle est disponible).
blender --background --python rendre_fus.py -- <dossier du projet> <dossier des images> [vues separees par des virgules ou -] [largeur] [echantillons] [avec=a.blend,b.blend] [blanc=1] [brut=1]

Ciel : « city » de Poly Haven (domaine public), livre avec Blender. avec= : ajoute les pieces d'autres fichiers maitres (nez, train avant). blanc=1 : livree blanche.
ciel=uni : pas de batiments dans les reflets. sans=PREFIXE,... : pieces cachees. centre=x,y,a dir=dx,dy,da large=.. nom=.. etat=cabine:1 : une vue libre."""
import sys, os, math, time
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
from mathutils import Vector, Matrix
import msfs, articulation_fus as AF
from exportation import vers_blender
from cotes import calage_blender

A = sys.argv[sys.argv.index("--") + 1:]; Q = dict(a.split("=", 1) for a in A if "=" in a); A = [a for a in A if "=" not in a]; PROJET, SORTIE = A[0], A[1]; CHOIX = A[2].split(",") if len(A) > 2 and A[2] != "-" else None; LARGEUR = int(A[3]) if len(A) > 3 else 1920; ECH = int(A[4]) if len(A) > 4 else 160
msfs.active(); bpy.ops.wm.open_mainfile(filepath=os.path.join(PROJET, "TBM960_FUSELAGE.blend")); SC = bpy.context.scene; IN = .0254; T0 = time.time(); os.makedirs(SORTIE, exist_ok=True)
VB = Matrix(((1, 0, 0), (0, 0, -1), (0, 1, 0)))                       # H (x gauche de l'avion, y haut, a vers le nez) -> axes Blender
for o in list(bpy.data.collections["PRESENTATION"].objects):
    if o.type == "LIGHT": bpy.data.objects.remove(o)
for f in [f for f in Q.get("avec", "").split(",") if f]:
    helice = "HELICE" in os.path.basename(f).upper()                                 # le modele de l'helice est droit dans son repere : il se pose sur l'axe incline de l'avion
    with bpy.data.libraries.load(f, link=not helice) as (src, dst): dst.objects = [n for n in src.objects]
    if helice:
        cal = bpy.data.objects.new("CALAGE_HELICE", None); SC.collection.objects.link(cal); cal.matrix_world = Matrix(calage_blender().tolist())
        for o in dst.objects:
            if o is not None and o.parent is None: o.parent = cal; o.matrix_parent_inverse = Matrix()
    for o in dst.objects:
        if o is not None and o.type in ("MESH", "EMPTY", "ARMATURE") and not o.name.startswith(tuple(Q.get("sans", "VIROLE_AR,VENTRE_ARRIERE,VENTRE_PANNEAU").split(","))): SC.collection.objects.link(o)
if Q.get("blanc"):
    for im in bpy.data.images:
        g = bpy.path.abspath(im.filepath); n = g.replace("texture\\", "texture.BLANC_NEUTRE\\").replace("texture/", "texture.BLANC_NEUTRE/")
        if n != g and os.path.exists(n): im.filepath = n; im.reload()

SC.render.engine = "CYCLES"; pr = bpy.context.preferences.addons["cycles"].preferences
for t in ("OPTIX", "CUDA", "HIP", "ONEAPI"):
    try:
        pr.compute_device_type = t; pr.get_devices()
        if any(d.type == t for d in pr.devices): break
    except Exception: pass
for d in pr.devices: d.use = d.type != "CPU"
SC.cycles.device = "GPU"; SC.cycles.samples = ECH; SC.cycles.use_denoising = True; SC.cycles.max_bounces = 12; SC.cycles.transparent_max_bounces = 24; SC.view_settings.view_transform = "AgX"; SC.view_settings.look = "AgX - High Contrast"; SC.render.image_settings.file_format = "PNG"

# ------------------------------------------------------------------ ciel, soleil, sol
w = bpy.data.worlds.new("PARKING"); SC.world = w; w.use_nodes = True; nt = w.node_tree; N, L = nt.nodes, nt.links; N.clear(); ciel = os.path.join(bpy.utils.system_resource("DATAFILES"), "studiolights", "world", "city.exr")
tc, mp, env, bg, out = (N.new(x) for x in ("ShaderNodeTexCoord", "ShaderNodeMapping", "ShaderNodeTexEnvironment", "ShaderNodeBackground", "ShaderNodeOutputWorld")); env.image = bpy.data.images.load(ciel); L.new(tc.outputs["Generated"], mp.inputs[0]); L.new(mp.outputs[0], env.inputs[0]); bg.inputs[1].default_value = .80
vm = N.new("ShaderNodeVectorMath"); vm.operation = "MINIMUM"; vm.inputs[1].default_value = (3.2, 3.2, 3.2); L.new(env.outputs[0], vm.inputs[0]); L.new(vm.outputs[0], bg.inputs[0])      # le soleil de la photo est efface : une seule ombre, celle de SOLEIL
# la camera voit un ciel simple, degrade et legerement brumeux a l'horizon ; reflets et lumiere viennent de la photo
lp, b2, mxs, sx, rp = (N.new(x) for x in ("ShaderNodeLightPath", "ShaderNodeBackground", "ShaderNodeMixShader", "ShaderNodeSeparateXYZ", "ShaderNodeValToRGB")); L.new(tc.outputs["Generated"], sx.inputs[0]); L.new(sx.outputs["Z"], rp.inputs[0]); L.new(rp.outputs[0], b2.inputs[0]); e = rp.color_ramp.elements; e[0].position, e[0].color = 0, (.60, .66, .72, 1); e[1].position, e[1].color = .55, (.10, .20, .40, 1); e.new(.10).color = (.40, .52, .68, 1); b2.inputs[1].default_value = 1.05
L.new(lp.outputs["Is Camera Ray"], mxs.inputs[0]); L.new(bg.outputs[0], mxs.inputs[1]); L.new(b2.outputs[0], mxs.inputs[2]); L.new(mxs.outputs[0], out.inputs[0])
if Q.get("ciel") == "uni": L.new(b2.outputs[0], out.inputs[0])                             # ciel=uni : le meme ciel degrade eclaire et se reflete aussi, sans immeubles dans les vitres et la peinture
Y_SOL = lambda a: -53.7 + (a + 46.0) * (-53.7 + 52.0) / (-46.0 + 160.8)                                                                                  # sol releve sur photos : sous la roue avant et sous les roues principales
sol = bpy.data.objects.new("SOL", bpy.data.meshes.new("SOL")); sol.data.from_pydata([tuple(VB @ Vector((x, Y_SOL(a), a)) * IN) for x, a in ((-2400, 2400), (2400, 2400), (2400, -2400), (-2400, -2400))], [], [(0, 1, 2, 3)]); SC.collection.objects.link(sol); m = bpy.data.materials.new("PARKING"); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; p = next(n for n in N if n.type == "BSDF_PRINCIPLED"); tc = N.new("ShaderNodeTexCoord")


def bruit(ech, det, dist=0.0):
    n = N.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = ech; n.inputs["Detail"].default_value = det; n.inputs["Distortion"].default_value = dist; L.new(tc.outputs["Object"], n.inputs["Vector"]); return n.outputs[0]


def rampe(x, *pts):
    r = N.new("ShaderNodeValToRGB"); e = r.color_ramp.elements; e[0].position, e[0].color = pts[0][0], (*pts[0][1], 1); e[1].position, e[1].color = pts[-1][0], (*pts[-1][1], 1)
    for a, c in pts[1:-1]: e.new(a).color = (*c, 1)
    L.new(x, r.inputs[0]); return r.outputs[0]


def melange(f, a, b, typ="MIX"):
    n = N.new("ShaderNodeMix"); n.data_type = "RGBA"; n.blend_type = typ; e = [s for s in n.inputs if s.type == "RGBA"]; k = [s for s in n.inputs if s.type == "VALUE"][0]
    for s, v in ((k, f), (e[0], a), (e[1], b)):
        if hasattr(v, "links"): L.new(v, s)
        else: s.default_value = v
    return [s for s in n.outputs if s.type == "RGBA"][0]


vo = N.new("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = 160; L.new(tc.outputs["Object"], vo.inputs["Vector"]); grain = rampe(vo.outputs["Color"], (0, (.070, .068, .064)), (.5, (.125, .121, .114)), (1, (.205, .198, .186)))
L.new(melange(1.0, melange(1.0, grain, rampe(bruit(.35, 6, .4), (.30, (.72, .72, .72)), (.70, (1.12, 1.11, 1.10))), "MULTIPLY"), rampe(bruit(4, 5), (.35, (.85, .85, .85)), (.65, (1.06, 1.06, 1.06))), "MULTIPLY"), p.inputs["Base Color"]); p.inputs["Roughness"].default_value = .80
b = N.new("ShaderNodeBump"); b.inputs["Strength"].default_value = .45; b.inputs["Distance"].default_value = .0014; L.new(vo.outputs["Distance"], b.inputs["Height"]); L.new(b.outputs["Normal"], p.inputs["Normal"]); sol.data.materials.append(m)
so = bpy.data.objects.new("SOLEIL", bpy.data.lights.new("SOLEIL", "SUN")); so.data.angle = .02; so.data.color = (1, .95, .87); SC.collection.objects.link(so)
# vitrages : en rendu, verre teinte mince (transparence et reflet, ce dernier sur la face exterieure seulement : par derriere, Fresnel donnerait une reflexion totale) ; le materiau du simulateur reste celui du fichier
V = bpy.data.materials.new("VITRE_RENDU"); V.use_nodes = True; nt = V.node_tree; N, L = nt.nodes, nt.links; N.clear(); o_, mx, tr, gl, fr = (N.new(x) for x in ("ShaderNodeOutputMaterial", "ShaderNodeMixShader", "ShaderNodeBsdfTransparent", "ShaderNodeBsdfGlossy", "ShaderNodeFresnel")); tr.inputs[0].default_value = (.62, .68, .67, 1); gl.inputs["Roughness"].default_value = .006; gl.inputs[0].default_value = (1, 1, 1, 1); fr.inputs[0].default_value = 1.62; ge, mu, un_ = N.new("ShaderNodeNewGeometry"), N.new("ShaderNodeMath"), N.new("ShaderNodeMath"); un_.operation = "SUBTRACT"; un_.inputs[0].default_value = 1.0; L.new(ge.outputs["Backfacing"], un_.inputs[1]); mu.operation = "MULTIPLY"; L.new(fr.outputs[0], mu.inputs[0]); L.new(un_.outputs[0], mu.inputs[1]); L.new(mu.outputs[0], mx.inputs[0]); L.new(tr.outputs[0], mx.inputs[1]); L.new(gl.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], o_.inputs[0])
for o in bpy.data.objects:
    if o.type == "MESH":
        for s in o.material_slots:
            if s.material and s.material.name.startswith(("TBM960_PARE_BRISE", "TBM960_HUBLOTS", "TBM960_GLACE")) and not o.library: s.link = "OBJECT"; s.material = V
cam = SC.camera; cam.data.clip_start = .02; cam.data.clip_end = 300; cam.data.sensor_width = 36
VIDES = {o.name[4:]: o for o in bpy.data.objects if o.name.startswith("AXE_") and o.name[4:] in AF.NOEUDS and not o.library}; SC.frame_set(0); bpy.context.view_layer.update(); REPOS = {n: h.matrix_world.copy() for n, h in VIDES.items()}
CLE_IMAGE = {}
for mk in SC.timeline_markers:
    for c, (nom, n) in AF.ANIMS.items():
        if nom == mk.name: CLE_IMAGE[c] = mk.frame


def pose(e):
    """etat quelconque : les noeuds sont places directement, les cables prennent la premiere commande demandee."""
    SC.frame_set(0)
    for c in e:
        if c in CLE_IMAGE and any(d["cle"] == c for d in AF.ETIRES.values()): SC.frame_set(int(CLE_IMAGE[c] + e[c] * AF.ANIMS[c][1]))
    M = AF.etat(**e)
    for o in SC.objects:
        if o.name.startswith("GPU_CABLE"): o.hide_render = e.get("gpu", 0) < .7          # cable du groupe de parc : branche seulement trappe ouverte
    for n in AF.NOEUDS:
        h = VIDES.get(n)
        if h is None: continue
        if h.animation_data: h.animation_data_clear()
        W = vers_blender(AF.monde(n, e)) if False else vers_blender(AF.monde(n, e) @ np.linalg.inv(AF.T_(AF.NOEUDS[n]["origine"]))) @ REPOS[n]; pa = h.parent; h.matrix_basis = (vers_blender(AF.monde(AF.NOEUDS[n]["parent"], e) @ np.linalg.inv(AF.T_(AF.NOEUDS[AF.NOEUDS[n]["parent"]]["origine"]))) @ REPOS[AF.NOEUDS[n]["parent"]]).inverted() @ W if pa else W
    bpy.context.view_layer.update()


def vue(nom, centre, d, large, focale=70, ratio=.62, tourne=0.0, soleil=(.55, .75, .5), force=1.0, ouvert=0.0, avec_sol=True, **e):
    """centre et d (de l'objet vers la camera) dans H ; large : largeur du cadre au centre, en pouces ; e : etat des ouvrants et gouvernes."""
    if CHOIX and nom not in CHOIX and nom.split("_")[0] not in CHOIX: return
    pose(e); sol.hide_render = not avec_sol; c = VB @ Vector(centre) * IN; z = (VB @ Vector(d)).normalized(); x = Vector((0, 0, 1)).cross(z); x = x.normalized() if x.length > 1e-3 else Vector((1, 0, 0)); y = z.cross(x)
    cam.data.lens = focale; cam.data.shift_x = cam.data.shift_y = 0; cam.matrix_world = Matrix.Translation(c + z * large * IN * focale / 36) @ Matrix((x, y, z)).transposed().to_4x4(); cam.data.dof.use_dof = ouvert > 0
    if ouvert: cam.data.dof.focus_distance = large * IN * focale / 36; cam.data.dof.aperture_fstop = ouvert
    mp.inputs["Rotation"].default_value = (0, 0, math.radians(tourne)); s = VB @ Vector(soleil); so.rotation_euler = (-s).to_track_quat("-Z", "Y").to_euler(); so.data.energy = 4.2 * force
    SC.render.resolution_x, SC.render.resolution_y = LARGEUR, int(LARGEUR * ratio); SC.render.filepath = os.path.join(SORTIE, nom + ".png"); bpy.ops.render.render(write_still=True); print("RENDU", nom, "%.0f s" % (time.time() - T0), flush=True)


if "centre" in Q:                                                              # vue libre : centre=x,y,a dir=dx,dy,da large=.. nom=.. etat=cabine:1,pilote:.5
    n_ = lambda k, d: [float(v) for v in Q.get(k, d).split(",")]; CHOIX = None; vue(Q.get("nom", "libre"), n_("centre", ""), n_("dir", "1,.1,.2"), float(Q.get("large", 40)), focale=float(Q.get("focale", 70)), ratio=float(Q.get("ratio", .7)), soleil=n_("soleil", ".75,.60,.45"), tourne=float(Q.get("tourne", 120)), ouvert=0.0, avec_sol=Q.get("sol", "1") == "1", **{k: float(v) for k, v in (x.split(":") for x in Q.get("etat", "").split(",") if x)}); raise SystemExit(0)
vue("f01_gauche", (0, 12, -190), (1, .06, .10), 470, ratio=.42, tourne=120, soleil=(.75, .60, .35))
vue("f02_droite", (0, 12, -190), (-1, .06, .10), 470, ratio=.42, tourne=-60, soleil=(-.75, .60, .35))
vue("f03_avant_gauche", (0, 6, -160), (.72, .16, .70), 380, ratio=.60, tourne=120, soleil=(.75, .60, .45))
vue("f04_arriere_gauche", (0, 16, -230), (.80, .22, -.58), 380, ratio=.60, tourne=100, soleil=(.75, .60, -.25))
vue("f05_dessus", (0, 0, -190), (.10, 1, .02), 470, ratio=.42, tourne=90, soleil=(.4, .9, .2))
vue("f06_ouvert", (10, 0, -165), (.86, .16, .48), 300, ratio=.60, tourne=120, soleil=(.75, .60, .45), cabine=1, pilote=1, soute=1, gpu=1)
vue("f07_porte_cabine", (24, -4, -218), (.92, .14, .36), 112, ratio=.80, tourne=120, soleil=(.75, .60, .45), cabine=1)
vue("f08_porte_pilote", (24, -2, -128), (.90, .10, .42), 90, ratio=.80, tourne=120, soleil=(.75, .60, .45), pilote=1)
vue("f09_coffre", (22, -8, -84), (.94, .20, .10), 62, ratio=.75, tourne=120, soleil=(.75, .60, .45), soute=1, gpu=1)
vue("f10_pare_brise", (0, 24, -118), (.62, .34, .70), 96, ratio=.70, tourne=60, soleil=(.6, .7, .7))
vue("f11_queue", (0, 48, -385), (.80, .16, -.40), 190, ratio=.75, tourne=100, soleil=(.75, .60, -.25), direction=12, profondeur=8)
vue("f12_antennes", (0, 34, -230), (.70, .42, .50), 190, ratio=.55, tourne=120, soleil=(.6, .8, .3))
vue("f13_ventre", (0, -20, -170), (.55, -.62, .40), 330, ratio=.60, tourne=120, soleil=(.6, .1, .5), avec_sol=False)
vue("f14_hublots", (24, 14, -180), (.96, .10, .20), 90, ratio=.60, tourne=120, soleil=(.75, .60, .45))
vue("f15_karman", (24, -14, -170), (.90, .22, .40), 130, ratio=.62, tourne=120, soleil=(.75, .60, .45))
