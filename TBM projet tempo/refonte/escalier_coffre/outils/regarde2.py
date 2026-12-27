# -*- coding: utf-8 -*-
"""Rendu rapide d'un fichier maitre fini, vraies matieres et vraies textures.
bl regarde.py <fichier.blend> <image.png> centre=x,y,z dir=x,y,z large=30 [taille=1400x900] [passes=48] [cache=NOM,NOM] [seul=NOM,NOM] [avec=NOM*] [soleil=3]      (repere H en pouces : x gauche, y haut, z vers le nez ; large : largeur vue, en pouces)
etat=cabine:1,pilote:.6,soute:0,gpu:1,issue:.5,direction:20,capot:1      ouvrants et gouvernes dans n'importe quel etat (0 ferme, 1 ouvert) ; capot moteur : capot, ou capot_g, capot_d, bouchon
expo=1.5  lampes=0,30,-190,25;0,30,-240,25      pour l'interieur : exposition, lampes d'appoint au plafond (x,y,z en pouces, watts), tournees vers le bas
video=854,877,874,876,865d,865g,873,906,846,934      memes cameras que la video du vrai 960, capot ouvert (refonte/outils/video_moteur) : images r_v<seconde>.png, a mettre cote a cote avec cote.py ... v854
contexte=<autre fichier fini> remplace=porte_cabine,escalier      met autour le reste de l'avion, sans les modules (ou debuts de nom) remplaces
photos=ho_cabine,ho_pilote,hf_cabine,...      memes cameras que les photos calees (src/fuselage/photos_fus.json) : images r_<nom>.png dans le dossier de <image.png>, a mettre cote a cote avec refonte/outils/cote.py ; l'etat des ouvrants de la photo est pris tout seul
Plusieurs vues dans la meme commande : ajouter vue2=<image>;centre;dir;large etc. (meme ordre, separes par des points-virgules)."""
import sys, os, math
sys.dont_write_bytecode = True
import bpy
from mathutils import Vector, Matrix
A = sys.argv[sys.argv.index("--") + 1:]; F, S = (os.path.abspath(x) for x in A[:2]); O = dict(a.split("=", 1) for a in A[2:] if "=" in a); IN = .0254
bpy.ops.wm.open_mainfile(filepath=F); SC = bpy.context.scene; B = lambda p: Vector((p[0], -p[2], p[1])); v3 = lambda s: [float(x) for x in s.split(",")]
for o in bpy.data.objects:
    if o.type == "MESH":
        n = o.name
        if "seul" in O and not n.startswith(tuple(O["seul"].split(","))): o.hide_render = True
        if "cache" in O and n.startswith(tuple(O["cache"].split(","))): o.hide_render = True
    elif o.type == "LIGHT": o.hide_render = True
SF = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "avion", "src", "fuselage"); GROUPES = []
for p in (os.path.dirname(SF), SF):
    if p not in sys.path: sys.path.insert(0, p)
base = lambda n: n[:-4] if len(n) > 4 and n[-4] == "." and n[-3:].isdigit() else n


def groupe(objs):
    """noeuds animes d'un fichier fini : pour chaque commande, l'image ou son animation commence (meme calcul que finaliser_fus.py)."""
    import articulation_fus as AF
    la = {base(o.name)[4:] for o in objs if o.name.startswith("AXE_")}; ca = {base(o.name)[6:] for o in objs if o.name.startswith("CABLE_")}; t = 0; A = {}
    if la:
        for c, (nom, n) in AF.ANIMS.items():
            if not any(d["cle"] == c for m, d in AF.NOEUDS.items() if m in la) and not any(d["cle"] == c for d in AF.ETIRES.values()): continue
            A[c] = (t, n); t += (2 * n + 15) if c in AF.GOUV else (2 * n + 30)
        GROUPES.append(([(o, o.animation_data.action, o.animation_data.action_slot) for o in objs if o.animation_data and o.animation_data.action], A))


def pose_etat(e):
    """met chaque ouvrant dans l'etat demande : lit les poses que finaliser_fus.py a ecrites dans le scenario du fichier."""
    for c in [o for o in bpy.data.objects if base(o.name) == "COMMANDES"]:       # capot moteur : portes et bouchon d'huile, de 0 a 1
        for k, v in dict(PORTE_GAUCHE=e.get("capot_g", e.get("capot", 0)), PORTE_DROITE=e.get("capot_d", e.get("capot", 0)), BOUCHON_HUILE=e.get("bouchon", 0)).items():
            if k in c.keys(): c[k] = 100.0 * float(v)
        c.update_tag()
    import articulation_fus as AF, cotes_fuselage as F
    for objs, A in GROUPES:
        P = []
        for o, a, sl in objs: o.animation_data.action = a; o.animation_data.action_slot = sl
        for c, (t, n) in A.items():
            v = float(e.get(c, 0)); i = t + n * v
            if c in AF.GOUV: lo, hi = F.GOUVERNES[c]; i = t if abs(v) < 1e-6 else t + n // 2 + (.5 - .5 * v / lo if v * lo > 0 else .5 + .5 * v / hi) * n
            SC.frame_set(int(i), subframe=i - int(i))
            for o, _, _ in objs:
                b = base(o.name)
                if b.startswith("AXE_") and AF.NOEUDS.get(b[4:], {}).get("cle") == c: P.append((o, o.location.copy(), o.rotation_quaternion.copy()))
                elif b.startswith("CABLE_") and AF.ETIRES.get(b[6:], {}).get("cle") == c: P.append((o, [(x.name, x.location.copy(), x.rotation_quaternion.copy()) for x in o.pose.bones], None))
                elif b.startswith("GPU_CABLE") and c == "gpu": P.append((o, o.hide_render, None))
        SC.frame_set(0)
        for o, x, q in P:
            o.animation_data.action = None
            if q is not None: o.location, o.rotation_quaternion = x, q
            elif isinstance(x, list):
                for b, l, r in x: o.pose.bones[b].location, o.pose.bones[b].rotation_quaternion = l, r
            else: o.hide_render = x or ("cache" in O and base(o.name).startswith(tuple(O["cache"].split(","))))      # copie privee : cache= vaut aussi pour les objets animes
    bpy.context.view_layer.update()



MIENS = {o.name for o in bpy.data.objects if o.type == "MESH"}                   # pieces du fichier essaye (le contexte n'est pas encore charge)


def rendu():
    """rendu ordinaire ; avec envers=1 (ou envers=NOM_,NOM_) : compte les pixels qui montrent l'envers d'une face de ces pieces (le jeu ne l'affiche pas) et nomme les pieces."""
    if "envers" not in O: bpy.ops.render.render(write_still=True); return
    import numpy as np, collections
    pre = () if O["envers"] == "1" else tuple(O["envers"].split(","))
    if "ENVERS" not in bpy.data.materials:
        for nom in ("ENVERS", "AUTOUR"):
            m = bpy.data.materials.new(nom); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); so = t.nodes.new("ShaderNodeOutputMaterial"); lw = t.nodes.new("ShaderNodeLayerWeight"); ma = t.nodes.new("ShaderNodeMath"); ma.operation = "MULTIPLY_ADD"; ma.inputs[1].default_value = -.6; ma.inputs[2].default_value = .8 if nom == "ENVERS" else .30
            e = t.nodes.new("ShaderNodeEmission"); e.inputs[0].default_value = (.75, .78, .72, 1) if nom == "ENVERS" else (.35, .45, .6, 1); t.links.new(lw.outputs["Facing"], ma.inputs[0]); t.links.new(ma.outputs[0], e.inputs[1])
            if nom == "ENVERS":
                g = t.nodes.new("ShaderNodeNewGeometry"); r = t.nodes.new("ShaderNodeEmission"); r.inputs[0].default_value = (1, 0, 1, 1); r.inputs[1].default_value = 1; x = t.nodes.new("ShaderNodeMixShader"); t.links.new(g.outputs["Backfacing"], x.inputs[0]); t.links.new(e.outputs[0], x.inputs[1]); t.links.new(r.outputs[0], x.inputs[2]); t.links.new(x.outputs[0], so.inputs[0])
            else: t.links.new(e.outputs[0], so.inputs[0])
        SC.view_settings.view_transform = "Standard"; SC.view_settings.exposure = 0; SC.cycles.use_denoising = False
        for o in SC.objects:
            if o.type != "MESH": continue
            m = bpy.data.materials["ENVERS" if o.name in MIENS and (not pre or o.name.startswith(pre)) else "AUTOUR"]
            if not o.material_slots: o.data.materials.append(m)
            for k in o.material_slots: k.link = "OBJECT"; k.material = m
    bpy.ops.render.render(write_still=True)
    I = bpy.data.images.load(SC.render.filepath, check_existing=False); w, h = I.size; P = np.array(I.pixels[:], np.float32).reshape(h, w, -1); bpy.data.images.remove(I)
    M = (P[..., 0] > .55) & (P[..., 2] > .55) & (P[..., 1] < .30); Y, X = np.nonzero(M); garde = {o: o.hide_viewport for o in SC.objects}
    for o in SC.objects: o.hide_viewport = o.hide_render
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); C = collections.defaultdict(list); V = cam.data.view_frame(scene=SC); hd, bd, bg_, hg = V; W3 = cam.matrix_world; R3 = W3.to_3x3()
    for i in (np.random.default_rng(1).choice(len(X), min(len(X), 400), replace=False) if len(X) else ()):
        p = bg_ + (bd - bg_) * ((X[i] + .5) / w) + (hg - bg_) * ((Y[i] + .5) / h); ok, q, n_, _, o, _ = SC.ray_cast(dg, W3.translation, (R3 @ p).normalized()); C[o.name if ok else "?"].append([round(float(v) / IN, 1) for v in (q.x, q.z, -q.y)] if ok else None)
    for o, v in garde.items(): o.hide_viewport = v
    print("ENVERS %s : %.3f %% de l'image, %d pixels ; %s" % (os.path.basename(SC.render.filepath), 100 * M.mean(), len(X), ", ".join("%s %d%% vers %s" % (k, round(100 * len(v) / max(1, min(len(X), 400))), v[0]) for k, v in sorted(C.items(), key=lambda t: -len(t[1]))[:8])), flush=True)


if "brut" in O:                                                                  # fichier brut (fus1.blend, tout.blend) : pieces dans leur repere ferme, deplacees par mouvement_fus.etat ; rien n'est fini ni peint
    import numpy as np, mouvement_fus as K_; T4 = np.diag([IN, IN, IN, 1.0]) @ np.array([[1, 0, 0, 0], [0, 0, -1, 0], [0, 1, 0, 0], [0, 0, 0, 1.0]]); I4 = np.linalg.inv(T4); B0 = {o: o.matrix_world.copy() for o in bpy.data.objects if o.type == "MESH"}; CABLE = [o for o in B0 if o.name.startswith("GPU_CABLE")]

    def pose_etat(e):
        """ouvrants et gouvernes d'un fichier brut ; cable:1 montre la fiche du groupe de parc"""
        M_ = K_.etat(**{k: v for k, v in e.items() if k != "cable"})
        for o, b in B0.items():
            g = o.get("os")
            if g in M_: o.matrix_world = Matrix((T4 @ M_[g] @ I4).tolist()) @ b
        for o in CABLE: o.hide_render = not e.get("cable")
        bpy.context.view_layer.update()
else: groupe(list(bpy.data.objects))
if "contexte" in O:                                                             # le reste de l'avion autour du module essaye
    with bpy.data.libraries.load(O["contexte"], link=False) as (a, b): b.objects = a.objects
    N = [o for o in b.objects if o is not None and o.type not in ("LIGHT", "CAMERA")]; sauf = tuple(O.get("remplace", "").split(",")) if O.get("remplace") else ()
    for o in N:
        SC.collection.objects.link(o)
        if o.type == "MESH" and (o.get("module") in sauf or base(o.name).startswith(sauf or ("\0",))): o.hide_render = True
    groupe(N); print("contexte : %d objets" % len(N))
if "contexte2" in O:                                                            # autre fichier fini autour (le moteur et son capot) ; avec2=CAPOT,VIS_CAPOT : debuts de nom a garder
    with bpy.data.libraries.load(O["contexte2"], link=False) as (a, b): b.objects = a.objects
    N = [o for o in b.objects if o is not None and o.type not in ("LIGHT", "CAMERA")]; av = tuple(O.get("avec2", "").split(","))
    for o in N:
        SC.collection.objects.link(o)
        if o.type == "MESH" and not base(o.name).startswith(av): o.hide_render = True
    print("contexte2 : %d objets" % len(N))
if "contexte3" in O:                                                            # autre fichier fini autour (le moteur et son capot) ; avec3=CAPOT,VIS_CAPOT : debuts de nom a garder
    with bpy.data.libraries.load(O["contexte3"], link=False) as (a, b): b.objects = a.objects
    N = [o for o in b.objects if o is not None and o.type not in ("LIGHT", "CAMERA")]; av = tuple(O.get("avec3", "").split(","))
    for o in N:
        SC.collection.objects.link(o)
        if o.type == "MESH" and not base(o.name).startswith(av): o.hide_render = True
    print("contexte3 : %d objets" % len(N))
lit = lambda t: {k: float(v) for k, v in (x.split(":") for x in t.split(",") if x)}
W, H = (int(x) for x in O.get("taille", "1400x900").split("x")); SC.render.engine = "CYCLES"; SC.cycles.samples = int(O.get("passes", 48)); SC.cycles.use_denoising = True; SC.cycles.use_adaptive_sampling = True; SC.render.resolution_x, SC.render.resolution_y = W, H; SC.render.resolution_percentage = 100; SC.view_settings.view_transform = "AgX"; SC.view_settings.look = "AgX - Medium High Contrast"
try:
    P = bpy.context.preferences.addons["cycles"].preferences; P.compute_device_type = "OPTIX"; P.get_devices()
    for d in P.devices: d.use = d.type == "OPTIX"
    SC.cycles.device = "GPU"
except Exception as e: print("carte graphique indisponible :", e)
if SC.world is None: SC.world = bpy.data.worlds.new("MONDE")
SC.world.use_nodes = True; nt = SC.world.node_tree; nt.nodes.clear(); bg = nt.nodes.new("ShaderNodeBackground"); so = nt.nodes.new("ShaderNodeOutputWorld"); nt.links.new(bg.outputs[0], so.inputs[0]); r = nt.nodes.new("ShaderNodeValToRGB"); tc = nt.nodes.new("ShaderNodeTexCoord"); sx = nt.nodes.new("ShaderNodeSeparateXYZ"); mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs[1].default_value = -1; nt.links.new(tc.outputs["Generated"], sx.inputs[0]); nt.links.new(sx.outputs["Z"], mr.inputs[0]); nt.links.new(mr.outputs[0], r.inputs[0]); nt.links.new(r.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = float(O.get("ciel", .8)); e = r.color_ramp.elements; e[0].color = (.16, .15, .14, 1); e[1].color = (.36, .52, .80, 1); k = e.new(.49); k.color = (.24, .23, .21, 1); k = e.new(.53); k.color = (.86, .90, .95, 1)
s = bpy.data.lights.new("SOLEIL_ESSAI", "SUN"); s.energy = float(O.get("soleil", 3.2)); s.angle = math.radians(1.2); so_ = bpy.data.objects.new("SOLEIL_ESSAI", s); SC.collection.objects.link(so_); so_.rotation_euler = (-B(v3(O.get("sdir", "1.2,1.6,.7")))).to_track_quat("-Z", "Y").to_euler()
cam = bpy.data.objects.new("CAM_ESSAI", bpy.data.cameras.new("CAM_ESSAI")); SC.collection.objects.link(cam); SC.camera = cam; cam.data.clip_start = .004; cam.data.clip_end = 200
SC.view_settings.exposure = float(O.get("expo", 0))
for n_, q_ in enumerate(x for x in O.get("lampes", "").split(";") if x):          # lampes d'appoint pour l'interieur : x,y,z(pouces, repere du modele),puissance(W)[,taille(pouces)]
    x_ = [float(v) for v in q_.split(",")]; l_ = bpy.data.lights.new("APPOINT%d" % n_, "AREA"); l_.energy = x_[3]; l_.size = (x_[4] if len(x_) > 4 else 16) * IN; l_.color = (1, .96, .90); m_ = bpy.data.objects.new("APPOINT%d" % n_, l_); m_.location = B(v3(",".join(str(v) for v in x_[:3]))) * IN; SC.collection.objects.link(m_)
def vue(f, c, d, l, focale=70):
    c = B(v3(c)) * IN; d = B(v3(d)).normalized(); cam.data.lens = focale; dist = float(l) * IN * focale / 36; p = c + d * dist; z = d; h = Vector((0, 0, 1)) if abs(z.z) < .98 else Vector((0, 1, 0)); x = h.cross(z).normalized(); y = z.cross(x); cam.matrix_world = Matrix.Translation(p) @ Matrix((x, y, z)).transposed().to_4x4(); SC.render.filepath = f; rendu(); print("image", f, flush=True)
def suit():
    """pieces d'un essai de forme (forme_moteur.py) : elles prennent la place, porte ouverte ou fermee, de la piece du contexte qu'elles remplacent."""
    for o in [o for o in SC.objects if o.type == "MESH" and o.get("essai_de_forme")]:
        j = next((x for x in SC.objects if x is not o and x.type == "MESH" and not x.get("essai_de_forme") and base(x.name) == base(o.name)), None)
        if j is not None: o.matrix_world = j.matrix_world.copy()
    bpy.context.view_layer.update()


if "etat" in O: pose_etat(lit(O["etat"]))
suit()
if "photos" in O:
    import json; PH = json.load(open(os.path.join(SF, "photos_fus.json"), encoding="utf8"))
    for v in O["photos"].split(","):
        q = PH["vues"][v]; c = PH["cameras"][q["photo"]]; pose_etat(lit(O.get("etat", q.get("etat", "")))); W1 = int(O.get("large_photo", 1200)); H1 = int(W1 * q["h"] / q["w"]); cx, cy = c["w"] / 2, c["h"] / 2; k = q["w"] / W1; VB3 = Matrix(((1, 0, 0), (0, 0, -1), (0, 1, 0)))
        M = (VB3 @ Matrix(c["R"]).transposed() @ Matrix(((1, 0, 0), (0, -1, 0), (0, 0, -1)))).to_4x4(); M.translation = (VB3 @ Vector(c["pos"])) * IN; cam.matrix_world = M; cam.data.sensor_fit = "HORIZONTAL"; cam.data.sensor_width = 36; cam.data.lens = c["f"] / q["w"] * 36; cam.data.shift_x = .5 - (cx - q["x0"]) / q["w"]; cam.data.shift_y = ((cy - q["y0"]) - H1 * k / 2) / q["w"]; SC.render.resolution_x, SC.render.resolution_y = W1, H1; SC.render.filepath = os.path.join(os.path.dirname(S), "r_%s.png" % v); rendu(); print("image", SC.render.filepath, flush=True)
    cam.data.shift_x = cam.data.shift_y = 0; SC.render.resolution_x, SC.render.resolution_y = W, H
if "video" in O:                                                                 # memes cameras que la video du vrai 960 (moteur ouvert) : on etire l'avion comme lors du calage, on rend en projection simple, puis on applique la deformation de l'objectif
    import json, numpy as np; VD = os.path.join(os.path.dirname(os.path.abspath(__file__)), "video_moteur"); Q = json.load(open(os.path.join(VD, "cameras.json"), encoding="utf8")); VB3 = Matrix(((1, 0, 0), (0, 0, -1), (0, 1, 0)))
    E = bpy.data.objects.new("ETIRE_VIDEO", None); SC.collection.objects.link(E); E.scale = (1, 1 / .967, 1); E.location = (0, (31.53 - 31.6 / .967) * IN, 0)
    for o in [o for o in SC.objects if o.parent is None and o not in (E, cam, so_)]: o.parent = E; o.matrix_parent_inverse = Matrix()
    for n in O["video"].split(","):
        v = Q["vues"][n]; c = Q["cameras"][v["cam"]]; W1 = int(O.get("large_photo", 1200)); H1 = int(round(W1 * v["taille"][1] / v["taille"][0])); X, Y = np.meshgrid((np.arange(W1) + .5) / W1 * v["taille"][0] / v["k"] + v["x0"], (np.arange(H1) + .5) / H1 * v["taille"][1] / v["k"] + v["y0"]); a, b = (X - c["cx"]) / c["f"], (Y - c["cy"]) / c["f"]; q = 1 - c["k1"] * (a * a + b * b); a, b = a * q, b * q
        m = .004; a0, a1, b0, b1 = a.min() - m, a.max() + m, b.min() - m, b.max() + m; W2 = int(W1 * 1.15); H2 = int(W2 * (b1 - b0) / (a1 - a0)); M = (VB3 @ Matrix(c["R"]).transposed() @ Matrix(((1, 0, 0), (0, -1, 0), (0, 0, -1)))).to_4x4(); M.translation = (VB3 @ Vector((c["C"][0], c["C"][1], c["C"][2] + 3.85))) * IN; cam.matrix_world = M
        cam.data.sensor_fit = "HORIZONTAL"; cam.data.sensor_width = 36; cam.data.lens = 36 / (a1 - a0); cam.data.shift_x = (a0 + a1) / 2 / (a1 - a0); cam.data.shift_y = -(b0 + b1) / 2 / (a1 - a0); SC.render.resolution_x, SC.render.resolution_y = W2, H2; g = os.path.join(os.path.dirname(S), "r_v%s.png" % n); SC.render.filepath = g; rendu()
        I = bpy.data.images.load(g, check_existing=False); I.colorspace_settings.name = "Non-Color"; P = np.array(I.pixels[:], np.float32).reshape(H2, W2, -1)[::-1]; u = np.clip((a - a0) / (a1 - a0) * W2 - .5, 0, W2 - 1.001); w = np.clip((b - b0) / (b1 - b0) * H2 - .5, 0, H2 - 1.001); i, j = w.astype(int), u.astype(int); fi, fj = (w - i)[..., None], (u - j)[..., None]
        P = (P[i, j] * (1 - fi) + P[i + 1, j] * fi) * (1 - fj) + (P[i, j + 1] * (1 - fi) + P[i + 1, j + 1] * fi) * fj; J = bpy.data.images.new("v" + n, W1, H1); J.colorspace_settings.name = "Non-Color"; P[..., 3] = 1; J.pixels = P[::-1].ravel(); J.filepath_raw = g; J.file_format = "PNG"; J.save(); print("image", g, flush=True)
    cam.data.shift_x = cam.data.shift_y = 0; SC.render.resolution_x, SC.render.resolution_y = W, H
if "centre" in O or not ("photos" in O or "video" in O or "liste" in O): vue(S, O.get("centre", "0,0,-200"), O.get("dir", "1,.6,.4"), O.get("large", 40), float(O.get("focale", 70)))
for k in sorted(k for k in O if k.startswith("vue")): f, c, d, l = O[k].split(";"); vue(f, c, d, l)
if "liste" in O:                                                                 # liste=<fichier> : une vue par ligne, image;centre;dir;large;etat[;focale[;options]] ; options separees par des | : sdir= soleil= expo= lampes=x,y,z,W,taille+x,y,z,W cache= seul=
    H0 = {o: o.hide_render for o in SC.objects}; defaut = {k: O.get(k) for k in ("sdir", "soleil", "expo", "lampes", "cache", "seul")}
    for t_ in open(O["liste"], encoding="utf-8").read().split("\n"):
        q_ = [x.strip() for x in t_.split(";")]
        if len(q_) < 5 or q_[0].startswith("#"): continue
        P_ = {k: v for k, v in defaut.items() if v is not None}; P_.update(dict(x.split("=", 1) for x in q_[6].split("|") if x) if len(q_) > 6 else {})
        for o, h in H0.items(): o.hide_render = h
        O.pop("cache", None); O.update({"cache": P_["cache"]} if "cache" in P_ else {}); pose_etat(lit(q_[4])); suit()
        for o in SC.objects:
            if o.type == "MESH" and ("seul" in P_ and not base(o.name).startswith(tuple(P_["seul"].split(","))) or "cache" in P_ and base(o.name).startswith(tuple(P_["cache"].split(",")))): o.hide_render = True
        s.energy = float(P_.get("soleil", 3.2)); so_.rotation_euler = (-B(v3(P_.get("sdir", "1.2,1.6,.7")))).to_track_quat("-Z", "Y").to_euler(); SC.view_settings.exposure = float(P_.get("expo", 0))
        for o in [o for o in SC.objects if o.type == "LIGHT" and o.name.startswith("APPOINT")]: bpy.data.objects.remove(o)
        for n_, z_ in enumerate(x for x in P_.get("lampes", "").replace("+", ";").split(";") if x):
            x_ = [float(v) for v in z_.split(",")]; l_ = bpy.data.lights.new("APPOINT%d" % n_, "AREA"); l_.energy = x_[3]; l_.size = (x_[4] if len(x_) > 4 else 16) * IN; l_.color = (1, .96, .90); m_ = bpy.data.objects.new("APPOINT%d" % n_, l_); m_.location = B(v3(",".join(str(v) for v in x_[:3]))) * IN; SC.collection.objects.link(m_)
        vue(*q_[:4], float(q_[5]) if len(q_) > 5 and q_[5] else 70)
