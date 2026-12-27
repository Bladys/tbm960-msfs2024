# -*- coding: utf-8 -*-
"""Images de l'avion complet, sans les ailes, sur un parking (Cycles, carte graphique si elle est disponible).
blender --background --python rendre_avion.py -- <dossier du projet> <dossier des images> [vues separees par des virgules ou -] [largeur] [echantillons] [livree=texture.BLANC_NEUTRE]
Vue libre : centre=x,y,a dir=dx,dy,da large=... nom=... etat=PORTE_CABINE:100,TRAIN:0 (reperes en pouces : x a gauche de l'avion, y en haut, a vers le nez).
Avec quoi=x:y,x:y,... (pixels de cette meme vue) : pas d'image, le nom, le materiau et la position de la piece vue a chaque point.

Avec cam=<fichier .json> : la vue est prise avec une camera calee sur une vraie photo, pour comparer.

Lit TBM960_ENSEMBLE.blend sans jamais l'enregistrer ; portes, train, capot et gouvernes sont places par l'objet COMMANDES, comme a la main dans Blender.
Ciel : « city » de Poly Haven (domaine public), livre avec Blender."""
import sys, os, math, time
sys.dont_write_bytecode = True
import bpy
from mathutils import Vector, Matrix

A = sys.argv[sys.argv.index("--") + 1:]; Q = dict(a.split("=", 1) for a in A if "=" in a); A = [a for a in A if "=" not in a]
PROJET, SORTIE = A[0], A[1]; CHOIX = A[2].split(",") if len(A) > 2 and A[2] != "-" else None; LARGEUR = int(A[3]) if len(A) > 3 else 1920; ECH = int(A[4]) if len(A) > 4 else 128
bpy.ops.wm.open_mainfile(filepath=os.path.join(PROJET, "TBM960_ENSEMBLE.blend")); SC = bpy.context.scene; CMD = bpy.data.objects["COMMANDES"]; IN = .0254; T0 = time.time(); os.makedirs(SORTIE, exist_ok=True)
VB = Matrix(((1, 0, 0), (0, 0, -1), (0, 1, 0)))                       # x gauche de l'avion, y haut, a vers le nez -> axes Blender
REPOS = {k: CMD[k] for k in CMD.keys() if not k.startswith("_") and isinstance(CMD[k], (int, float))}
for o in list(bpy.data.collections["PRESENTATION"].objects):
    if o.type == "LIGHT": bpy.data.objects.remove(o)
if Q.get("livree"):
    for im in bpy.data.images:
        n = os.path.join(PROJET, Q["livree"], os.path.basename(bpy.path.abspath(im.filepath).replace("\\", "/")))
        if im.filepath and os.path.exists(n): im.filepath = n; im.reload()

SC.render.engine = "CYCLES"; bpy.ops.preferences.addon_enable(module="cycles"); pr = bpy.context.preferences.addons["cycles"].preferences
for t in ("OPTIX", "CUDA", "HIP", "ONEAPI"):
    try:
        pr.compute_device_type = t; pr.get_devices()
        if any(d.type == t for d in pr.devices): break
    except Exception: pass
for d in pr.devices: d.use = d.type != "CPU"
SC.cycles.device = "GPU"; SC.cycles.samples = ECH; SC.cycles.use_denoising = True; SC.cycles.max_bounces = 12; SC.cycles.transparent_max_bounces = 24
SC.view_settings.view_transform = "AgX"; SC.view_settings.look = "AgX - High Contrast"; SC.render.image_settings.file_format = "PNG"; SC.render.resolution_percentage = 100; SC.render.film_transparent = False

# ------------------------------------------------------------------ ciel, soleil, sol
w = bpy.data.worlds.new("PARKING"); SC.world = w; w.use_nodes = True; nt = w.node_tree; N, L = nt.nodes, nt.links; N.clear(); ciel = os.path.join(bpy.utils.system_resource("DATAFILES"), "studiolights", "world", "city.exr")
tc, mp, env, bg, out = (N.new(x) for x in ("ShaderNodeTexCoord", "ShaderNodeMapping", "ShaderNodeTexEnvironment", "ShaderNodeBackground", "ShaderNodeOutputWorld")); env.image = bpy.data.images.load(ciel)
L.new(tc.outputs["Generated"], mp.inputs[0]); L.new(mp.outputs[0], env.inputs[0]); bg.inputs[1].default_value = .80
vm = N.new("ShaderNodeVectorMath"); vm.operation = "MINIMUM"; vm.inputs[1].default_value = (3.2, 3.2, 3.2); L.new(env.outputs[0], vm.inputs[0]); L.new(vm.outputs[0], bg.inputs[0])      # le soleil de la photo est efface : une seule ombre, celle de SOLEIL
lp, b2, mxs, sx, rp = (N.new(x) for x in ("ShaderNodeLightPath", "ShaderNodeBackground", "ShaderNodeMixShader", "ShaderNodeSeparateXYZ", "ShaderNodeValToRGB"))
L.new(tc.outputs["Generated"], sx.inputs[0]); L.new(sx.outputs["Z"], rp.inputs[0]); L.new(rp.outputs[0], b2.inputs[0]); e = rp.color_ramp.elements
e[0].position, e[0].color = 0, (.60, .66, .72, 1); e[1].position, e[1].color = .55, (.10, .20, .40, 1); e.new(.10).color = (.40, .52, .68, 1); b2.inputs[1].default_value = 1.05
L.new(lp.outputs["Is Camera Ray"], mxs.inputs[0]); L.new(bg.outputs[0], mxs.inputs[1]); L.new(b2.outputs[0], mxs.inputs[2]); L.new(mxs.outputs[0], out.inputs[0])
if Q.get("ciel", "uni") == "uni": L.new(b2.outputs[0], out.inputs[0])      # le meme ciel degrade eclaire et se reflete aussi, sans immeubles dans les vitres et la peinture ; ciel=ville : reflets de la photo
Y_SOL = lambda a: -54.0 + (a + 46.3) * (-.005345)    # sol releve sur photos : sous la roue avant et sous les roues principales
R = 9000.0
sol = bpy.data.objects.new("SOL", bpy.data.meshes.new("SOL")); sol.data.from_pydata([tuple(VB @ Vector((x, Y_SOL(a), a)) * IN) for x, a in ((-R, R), (R, R), (R, -R), (-R, -R))], [], [(0, 1, 2, 3)]); SC.collection.objects.link(sol)
m = bpy.data.materials.new("PARKING"); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; p = next(n for n in N if n.type == "BSDF_PRINCIPLED"); tc = N.new("ShaderNodeTexCoord")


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
# vitrages : en rendu, verre mince (transparence et reflet sur la face exterieure seulement), teintes voisines de celles des fichiers : poste clair, hublots de cabine bleu fonce
def verre(nom, teinte):
    V = bpy.data.materials.new(nom); V.use_nodes = True; nt = V.node_tree; N, L = nt.nodes, nt.links; N.clear(); o_, mx, tr, gl, fr = (N.new(x) for x in ("ShaderNodeOutputMaterial", "ShaderNodeMixShader", "ShaderNodeBsdfTransparent", "ShaderNodeBsdfGlossy", "ShaderNodeFresnel")); tr.inputs[0].default_value = (*teinte, 1); gl.inputs["Roughness"].default_value = .006; gl.inputs[0].default_value = (1, 1, 1, 1); fr.inputs[0].default_value = 1.62; ge, mu, un_ = N.new("ShaderNodeNewGeometry"), N.new("ShaderNodeMath"), N.new("ShaderNodeMath"); un_.operation = "SUBTRACT"; un_.inputs[0].default_value = 1.0; L.new(ge.outputs["Backfacing"], un_.inputs[1]); mu.operation = "MULTIPLY"; L.new(fr.outputs[0], mu.inputs[0]); L.new(un_.outputs[0], mu.inputs[1]); L.new(mu.outputs[0], mx.inputs[0]); L.new(tr.outputs[0], mx.inputs[1]); L.new(gl.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], o_.inputs[0]); return V


CLAIR, FONCE = verre("VITRE_RENDU", (.93, .955, .95)), verre("HUBLOT_RENDU", (.66, .71, .80))
if "NOIR_INTEGRAL" in Q.get("livree", "") or "RAYSTUDIO" in Q.get("livree", ""): FONCE = CLAIR      # l'avion noir a des hublots clairs
for o in bpy.data.objects:
    if o.type == "MESH":
        for g in o.material_slots:
            if g.material and g.material.name.startswith(("TBM960_PARE_BRISE", "TBM960_HUBLOTS", "TBM960_GLACE")): v = FONCE if "HUBLOTS" in g.material.name else CLAIR; g.link = "OBJECT"; g.material = v
cam = SC.camera; cam.data.clip_start = .02; cam.data.clip_end = 600; cam.data.sensor_width = 36


def pose(e):
    for k, v in REPOS.items(): CMD[k] = type(v)(e.get(k, POSE.get(k, v)))
    CMD.update_tag(); f = 90 - e.get("pas", 19.5); SC.frame_set(int(math.floor(f)), subframe=f - math.floor(f)); bpy.context.view_layer.update()      # le pas des pales suit les images : image = 90 - angle


POSE = dict(TRAIN=100.0, AMORTISSEUR=68.0, ROTATION_HELICE=18.0)
CACHES = [o for o in bpy.data.objects if o.hide_render]


def designe(W_, H_):
    """nomme les pieces vues aux pixels de quoi=, dans la camera du moment."""
    dg = bpy.context.evaluated_depsgraph_get()
    for px, py in (map(float, q.split(":")) for q in Q["quoi"].split(",")):
        v = Vector(((px + .5) / W_ - .5 + cam.data.shift_x, (.5 * H_ - py - .5) / W_ + cam.data.shift_y, -cam.data.lens / 36)); r = (cam.matrix_world.to_3x3() @ v).normalized(); o0 = cam.matrix_world.translation.copy(); vus = []
        for _ in range(4):                                                 # la premiere piece touchee, puis celles qui sont derriere
            ok, q, no, i, ob, mw = SC.ray_cast(dg, o0, r)
            if not ok: break
            m_ = ob.evaluated_get(dg).data; mt = ob.material_slots[m_.polygons[i].material_index].material if ob.material_slots else None; h = VB.transposed() @ q / IN; vus.append("%s [%s] x %.2f y %.2f a %.2f%s" % (ob.name, mt.name if mt else "-", h.x, h.y, h.z, " (dos)" if no.dot(r) > 0 else "")); o0 = q + r * 1e-5
        print("QUOI %d,%d : %s" % (px, py, " | ".join(vus) or "rien"), flush=True)


def vue(nom, centre, d, large, focale=70, ratio=.62, soleil=(.75, .60, .45), force=1.0, ouvert=0.0, avec_sol=True, **e):
    """centre et d (de l'objet vers la camera) : pouces, reperes ci-dessus ; large : largeur du cadre au centre, en pouces ; e : commandes de l'objet COMMANDES, et pas (angle des pales)."""
    if CHOIX and nom not in CHOIX and nom.split("_")[0] not in CHOIX: return
    pose(e); sol.hide_render = not avec_sol; c = VB @ Vector(centre) * IN; z = (VB @ Vector(d)).normalized(); x = Vector((0, 0, 1)).cross(z); x = x.normalized() if x.length > 1e-3 else Vector((1, 0, 0)); y = z.cross(x)
    cam.data.lens = focale; cam.data.shift_x = cam.data.shift_y = 0; cam.matrix_world = Matrix.Translation(c + z * large * IN * focale / 36) @ Matrix((x, y, z)).transposed().to_4x4(); cam.data.dof.use_dof = ouvert > 0
    if ouvert: cam.data.dof.focus_distance = large * IN * focale / 36; cam.data.dof.aperture_fstop = ouvert
    if "quoi" in Q: designe(LARGEUR, int(LARGEUR * ratio)); return
    s = VB @ Vector(soleil); so.rotation_euler = (-s).to_track_quat("-Z", "Y").to_euler(); so.data.energy = 4.2 * force
    SC.render.resolution_x, SC.render.resolution_y = LARGEUR, int(LARGEUR * ratio); SC.render.filepath = os.path.join(SORTIE, nom + ".png"); bpy.ops.render.render(write_still=True); print("RENDU", nom, "%.0f s" % (time.time() - T0), flush=True)


OUVERT = dict(PORTE_CABINE=100, PORTE_PILOTE=100, COFFRE_AVANT=100, PRISE_DE_PARC=100)
if "cam" in Q:                                                              # camera calee sur une photo : fichier .json {p: vecteur de rotation, position H en pouces, log de la focale en pixels ; w, h : taille de la photo}
    import json
    import numpy as np
    K = json.load(open(Q["cam"], encoding="utf8")); p_ = np.array(K["p"][:7], float); t_ = float(np.linalg.norm(p_[:3])); k_ = p_[:3] / t_; X_ = np.array([[0, -k_[2], k_[1]], [k_[2], 0, -k_[0]], [-k_[1], k_[0], 0]]); M_ = np.eye(3) + math.sin(t_) * X_ + (1 - math.cos(t_)) * X_ @ X_      # lignes : droite, bas, avant
    pose({k: float(v) for k, v in (x.split(":") for x in Q.get("etat", "").split(",") if x)}); sol.hide_render = Q.get("sol", "0") == "0"; d_, b_, v_ = (VB @ Vector(M_[i]) for i in range(3)); cam.matrix_world = Matrix.Translation(VB @ Vector(p_[3:6]) * IN) @ Matrix((d_, -b_, -v_)).transposed().to_4x4()
    cam.data.lens = float(np.exp(p_[6])) * 36 / K["w"]; cam.data.shift_x, cam.data.shift_y = -K.get("dx", 0) / K["w"], K.get("dy", 0) / K["w"]; cam.data.clip_end = 2000; cam.data.dof.use_dof = False; s = VB @ Vector([float(v) for v in Q.get("soleil", "-.85,.35,-.30").split(",")]); so.rotation_euler = (-s).to_track_quat("-Z", "Y").to_euler(); so.data.energy = 4.2 * float(Q.get("force", 1))
    SC.render.resolution_x, SC.render.resolution_y = LARGEUR, int(round(LARGEUR * K["h"] / K["w"]))
    if "quoi" in Q: bpy.context.view_layer.update(); designe(LARGEUR, SC.render.resolution_y); sys.exit(0)
    SC.render.filepath = os.path.join(SORTIE, Q.get("nom", "photo") + ".png"); bpy.ops.render.render(write_still=True); print("RENDU", Q.get("nom", "photo"), "%.0f s" % (time.time() - T0), flush=True); sys.exit(0)
if "centre" in Q:
    n_ = lambda k, d: [float(v) for v in Q.get(k, d).split(",")]; CHOIX = None; et = {k: float(v) for k, v in (x.split(":") for x in Q.get("etat", "").split(",") if x)}
    vue(Q.get("nom", "libre"), n_("centre", ""), n_("dir", "1,.1,.2"), float(Q.get("large", 40)), focale=float(Q.get("focale", 70)), ratio=float(Q.get("ratio", .7)), soleil=n_("soleil", ".75,.60,.45"), force=float(Q.get("force", 1)), avec_sol=Q.get("sol", "1") == "1", **et); sys.exit(0)

AILES = "VOLETS" in REPOS; ou = lambda sans, avec: avec if AILES else sans      # l'avion complet demande des cadres plus larges
vue("a01_avion", ou((0, 2, -172), (6, 4, -178)), ou((.72, .13, .70), (.72, .17, .74)), ou(400, 500), ratio=.56)
vue("a02_profil_gauche", (0, 12, -188), (1, .045, .06), 470, ratio=.40, soleil=(.75, .60, .35))
vue("a03_profil_droit", (0, 12, -188), (-1, .045, .06), 470, ratio=.40, soleil=(-.75, .60, .35))
vue("a04_arriere", ou((0, 14, -225), (10, 10, -205)), ou((.80, .20, -.60), (.74, .20, -.68)), ou(390, 510), ratio=.58, soleil=(.75, .60, -.25))
vue("a05_dessus", ou((-9, 0, -192), (0, 0, -190)), (.10, 1, .02), ou(486, 560), ratio=ou(.66, .95), soleil=(.4, .9, .2))
vue("a06_tout_ouvert", ou((4, 4, -172), (24, 2, -160)), ou((.86, .14, .48), (.80, .24, .74)), ou(425, 500), ratio=.56, PORTE_GAUCHE=100, PORTE_DROITE=ou(0, 100), **OUVERT)
vue("a07_porte_cabine", (26, -8, -218), (.92, .12, .37), 122, ratio=.82, PORTE_CABINE=100)
vue("a08_porte_pilote", (26, -6, -126), (.90, .10, .43), 100, ratio=.82, PORTE_PILOTE=100)
vue("a09_coffre_prise_de_parc", (22, -10, -82), (.94, .18, .16), 70, ratio=.75, COFFRE_AVANT=100, PRISE_DE_PARC=100)
vue("a10_pare_brise", (0, 24, -118), (.62, .34, .70), 96, ratio=.70, soleil=(.6, .7, .7))
vue("a11_empennage", (0, 46, -375), (.80, .16, -.42), 200, ratio=.78, soleil=(.75, .60, -.25), DIRECTION=12, PROFONDEUR=8)
vue("a12_antennes", (0, 34, -230), (.70, .42, .50), 190, ratio=.55, soleil=(.6, .8, .3))
vue("a13_ventre_train_sorti", ou((0, -14, -152), (22, -8, -176)), (.55, -.62, .45), ou(392, 590), ratio=.66, soleil=(.6, .1, .5), avec_sol=False)
vue("a14_ventre_train_rentre", ou((0, -14, -152), (22, -8, -176)), (.55, -.62, .45), ou(392, 590), ratio=.66, soleil=(.6, .1, .5), avec_sol=False, TRAIN=0, AMORTISSEUR=0)
vue("a15_hublots", (24, 14, -180), (.96, .10, .20), 90, ratio=.60)
vue("a16_carenage_aile", (24, -14, -170), (.90, .22, .40), 130, ratio=.62)
vue("a17_train_avant", (4, -30, -56), (.80, .02, .60), 78, ratio=.86)
vue("a18_moteur", (12, 2, -42), (.86, .18, .48), 118, ratio=.70, PORTE_GAUCHE=100, PORTE_DROITE=100)
vue("a19_issue_de_secours", (-24, 8, -184), (-.92, .14, .36), 110, ratio=.70, soleil=(-.75, .60, .45), ISSUE_SECOURS=100)
vue("a20_porte_oxygene", (-20, -16, -215), (-.92, .14, -.30), 70, ratio=.70, soleil=(-.75, .60, .10), PORTE_OXYGENE=100)
vue("a21_nez", (4, -8, -30), (.66, .10, .75), 190, ratio=.62)
vue("a22_en_vol", (0, 10, -188), (.80, -.10, .60), ou(470, 540), ratio=.46, soleil=(.7, .5, .5), avec_sol=False, TRAIN=0, AMORTISSEUR=0)
if "GROUPE_DE_PARC" in REPOS:
    BRANCHE = dict(GROUPE_DE_PARC=100, PARC_CABLE=100, PRISE_DE_PARC=100, PARC_SELECTEUR=100)
    vue("a26_groupe_de_parc", (54, 6, -70), (.62, .22, 1), 340, ratio=.62, CALES_DE_ROUE=100, **BRANCHE)
    vue("a27_pupitre_du_groupe", (150, -9, -23), (.16, .34, 1), 40, ratio=.72, **BRANCHE)
    vue("a28_interieur_du_groupe", (152, -23, -58), (.92, .26, .52), 104, ratio=.72, PARC_PORTE=100, **BRANCHE)
    vue("a29_prise_branchee", (24, -24, -69), (.95, -.02, .62), 44, ratio=.72, **BRANCHE)
if "CALES_DE_ROUE" in REPOS: vue("a30_cales_de_roue", (4, -47.5, -46), (.80, .34, .74), 46, ratio=.70, CALES_DE_ROUE=100)
if AILES:
    # a23, a24, a25 et a40 : a lancer avec livree=texture.NOIR_INTEGRAL
    vue("a23_livree_noire", (8, 6, -182), (.72, .115, .74), 510, ratio=.56, force=1.15)
    vue("a24_livree_noire_arriere", (14, 14, -202), (.72, .22, -.66), 560, ratio=.58, soleil=(.75, .60, -.25), force=1.15)
    vue("a25_livree_noire_derive", (0, 60, -366), (.96, .06, -.18), 132, ratio=.62, soleil=(.75, .60, -.10), force=1.15)
    vue("a31_aile_dessus", (138, 0, -160), (.30, .82, .55), 250, ratio=.62, soleil=(.5, .8, .3))
    vue("a32_aile_dessous", (132, -8, -162), (.42, -.78, .40), 262, ratio=.62, soleil=(.5, -.2, .8), avec_sol=False, force=.9)
    vue("a33_volets_sortis", (112, -8, -184), (.42, .22, -1), 215, ratio=.56, soleil=(.55, .55, -.50), VOLETS=34)
    vue("a34_mecanisme_volet", (194, -5, -174), (.52, -.42, -.80), 46, ratio=.68, soleil=(.55, .10, -.70), avec_sol=False, VOLETS=34)
    vue("a35_train_principal", (75, -36, -159), (.34, .02, 1), 62, ratio=1.1, soleil=(.45, .35, .80))
    vue("a36_logement_du_train", (58, -20, -159), (-.30, -.92, .42), 84, ratio=.62, soleil=(-.2, -.6, .8), avec_sol=False, force=.8)
    vue("a37_aileron_deporteur", (192, 4, -172), (.22, .62, -.80), 116, ratio=.60, soleil=(.6, .6, -.25), AILERONS=-100)
    vue("a38_bout_aile", (240, 6, -154), (.62, .22, .78), 66, ratio=.66)
    vue("a39_radar_bord_attaque", (172, -4, -134), (.42, .20, 1), 92, ratio=.60)
    vue("a40_tout_ouvert_noir", (47, -10, -164), (.80, .21, .75), 490, focale=55, ratio=.5625, force=1.15, VOLETS=34, PORTE_CABINE=100, PORTE_PILOTE=100, COFFRE_AVANT=100, PORTE_GAUCHE=100, PORTE_DROITE=100, ISSUE_SECOURS=100, PORTE_OXYGENE=100, CALES_DE_ROUE=100, **BRANCHE)
