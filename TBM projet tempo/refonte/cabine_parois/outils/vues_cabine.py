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
RAC = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); SF = os.path.join(RAC, "refonte", "avion", "src", "fuselage"); SF = SF if os.path.isdir(SF) else os.path.join(RAC, "avion", "src", "fuselage"); GROUPES = []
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
            else: o.hide_render = x
    bpy.context.view_layer.update()


groupe(list(bpy.data.objects)); MIENS = [o for o in bpy.data.objects if o.type == "MESH"]
if "contexte" in O:                                                             # le reste de l'avion autour du module essaye
    with bpy.data.libraries.load(O["contexte"], link=False) as (a, b): b.objects = a.objects
    N = [o for o in b.objects if o is not None and o.type not in ("LIGHT", "CAMERA")]; sauf = tuple(O.get("remplace", "").split(",")) if O.get("remplace") else ()
    for o in N:
        SC.collection.objects.link(o)
        if o.type == "MESH" and (o.get("module") in sauf or base(o.name).startswith(sauf or ("\0",))): o.hide_render = True
    groupe(N); print("contexte : %d objets" % len(N))
for k_ in ("voisin1", "voisin2", "voisin3", "voisin4"):                          # voisinN=<fichier fini>;module,module : modules neufs des voisins, pris dans leur propre essai
    if k_ not in O: continue
    f_, m_ = O[k_].split(";"); m_ = tuple(m_.split(","))
    if not os.path.exists(f_): print("voisin absent", f_); continue
    with bpy.data.libraries.load(f_, link=False) as (a, b): b.objects = a.objects
    N = [o for o in b.objects if o is not None and o.type not in ("LIGHT", "CAMERA")]
    for o in N:
        SC.collection.objects.link(o)
        if o.type == "MESH" and o.get("module") not in m_: o.hide_render = True
    groupe(N); print("voisin : %d objets de %s" % (sum(o.type == "MESH" and not o.hide_render for o in N), m_), flush=True)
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
    c = B(v3(c)) * IN; d = B(v3(d)).normalized(); cam.data.lens = focale; dist = float(l) * IN * focale / 36; p = c + d * dist; z = d; h = Vector((0, 0, 1)) if abs(z.z) < .98 else Vector((0, 1, 0)); x = h.cross(z).normalized(); y = z.cross(x); cam.matrix_world = Matrix.Translation(p) @ Matrix((x, y, z)).transposed().to_4x4(); SC.render.filepath = f; bpy.ops.render.render(write_still=True); print("image", f, flush=True)
def suit():
    """pieces d'un essai de forme (forme_moteur.py) : elles prennent la place, porte ouverte ou fermee, de la piece du contexte qu'elles remplacent."""
    for o in [o for o in SC.objects if o.type == "MESH" and o.get("essai_de_forme")]:
        j = next((x for x in SC.objects if x is not o and x.type == "MESH" and not x.get("essai_de_forme") and base(x.name) == base(o.name)), None)
        if j is not None: o.matrix_world = j.matrix_world.copy()
    bpy.context.view_layer.update()


PEINTES = ("TBM960_FUSELAGE_", "TBM960_EMPENNAGE", "TBM960_OUVRANTS", "TBM960_CAPOT", "TBM960_AILE", "TBM960_VOILURE")


def toles():
    """relief des toles peintes (matiere TBM960_TOLE, sans couleur propre) : comme dans le jeu, la decalcomanie prend la couleur et le brillant de la peau juste dessous."""
    import numpy as np
    from mathutils.bvhtree import BVHTree
    mat = lambda o: next((m for m in o.data.materials if m), None); vis = [o for o in SC.objects if o.type == "MESH" and not o.hide_render and mat(o)]; H = [o for o in vis if base(mat(o).name) == "TBM960_TOLE"]
    if not H: return
    bpy.context.view_layer.update(); P = lambda o: np.array([o.matrix_world @ v.co for v in o.data.vertices]); PH = {o.name: P(o) for o in H}; T = np.concatenate(list(PH.values())); lo, hi = T.min(0) - .05, T.max(0) + .05; V, F, I, k = [], [], [], 0
    for o in vis:
        if not mat(o).name.startswith(PEINTES) or "ETIQUETTES" in mat(o).name: continue
        B_ = np.array([o.matrix_world @ Vector(c) for c in o.bound_box])
        if (B_.max(0) < lo).any() or (B_.min(0) > hi).any(): continue
        p = P(o); me = o.data; me.calc_loop_triangles(); uv = np.empty(2 * len(me.loops), np.float32); me.uv_layers["UVMap"].data.foreach_get("uv", uv); uv = uv.reshape(-1, 2); t = np.empty(3 * len(me.loop_triangles), np.int32); me.loop_triangles.foreach_get("loops", t); t = t.reshape(-1, 3); vi = np.empty(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", vi); w = vi[t]
        c = p[w].mean(1); g = ((c > lo - .2) & (c < hi + .2)).all(1); V.append(p); F.append(w[g] + k); I += [(mat(o), a_, uv[b_]) for a_, b_ in zip(p[w[g]], t[g])]; k += len(p)
    if not F: print("toles : aucune peau dessous"); return
    A_ = BVHTree.FromPolygons(np.concatenate(V).tolist(), np.concatenate(F).tolist()); MAT = {}; n_ = 0

    def matiere(m):
        if m.name in MAT: return MAT[m.name]
        q = m.copy(); q.name = "TOLE_SUR_" + m.name; nt = q.node_tree; pr = next(x for x in nt.nodes if x.type == "BSDF_PRINCIPLED"); u = nt.nodes.new("ShaderNodeUVMap"); u.uv_map = "PEAU"; u2 = nt.nodes.new("ShaderNodeUVMap"); u2.uv_map = "UVMap"; R_ = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); X = next(x for x in (os.path.join(R_, "commun", "tole"), os.path.join(R_, "avion", "projet", "texture")) if os.path.exists(os.path.join(x, "TBM960_TOLE_NORM.png")))
        for x in [x for x in nt.nodes if x.type == "TEX_IMAGE" and x.image]: nt.links.new(u.outputs[0], x.inputs[0])

        def im(suf, srgb):
            t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(os.path.join(X, "TBM960_TOLE_%s.png" % suf), check_existing=True); t.image.colorspace_settings.name = "sRGB" if srgb else "Non-Color"; nt.links.new(u2.outputs[0], t.inputs[0]); return t
        no, al, co = im("NORM", 0), im("ALBD", 1), im("COMP", 0); sp = nt.nodes.new("ShaderNodeSeparateColor"); nt.links.new(no.outputs[0], sp.inputs[0]); iv = nt.nodes.new("ShaderNodeMath"); iv.operation = "SUBTRACT"; iv.inputs[0].default_value = 1; nt.links.new(sp.outputs[1], iv.inputs[1]); cb = nt.nodes.new("ShaderNodeCombineColor"); nt.links.new(sp.outputs[0], cb.inputs[0]); nt.links.new(iv.outputs[0], cb.inputs[1]); nt.links.new(sp.outputs[2], cb.inputs[2])
        nm = nt.nodes.new("ShaderNodeNormalMap"); nm.uv_map = "UVMap"; nt.links.new(cb.outputs[0], nm.inputs["Color"]); nt.links.new(nm.outputs[0], pr.inputs["Normal"]); sc = nt.nodes.new("ShaderNodeSeparateColor"); nt.links.new(co.outputs[0], sc.inputs[0]); bc = pr.inputs["Base Color"]
        if bc.links:
            mu = nt.nodes.new("ShaderNodeMix"); mu.data_type = "RGBA"; mu.blend_type = "MULTIPLY"; mu.inputs[0].default_value = 1; e = [x for x in mu.inputs if x.type == "RGBA"]; nt.links.new(bc.links[0].from_socket, e[0]); nt.links.new(sc.outputs[0], e[1]); nt.links.new(next(x for x in mu.outputs if x.type == "RGBA"), bc)
        nt.links.new(al.outputs[1], pr.inputs["Alpha"]); MAT[m.name] = q; return q
    for o in H:
        me = o.data; p = PH[o.name]; L = me.uv_layers.new(name="PEAU"); me.uv_layers.active = me.uv_layers["UVMap"]; me.materials.clear(); idx = {}
        if not me.color_attributes: k_ = me.color_attributes.new("Color", "BYTE_COLOR", "CORNER"); k_.data.foreach_set("color", [1.0] * (4 * len(me.loops))); me.color_attributes.active_color = k_      # la matiere du jeu multiplie la couleur par celle des sommets
        for f in me.polygons:
            c = p[list(f.vertices)].mean(0); _, _, i, d = A_.find_nearest(Vector(c))
            if i is None: continue
            m, tri, uv = I[i]; e1, e2 = tri[1] - tri[0], tri[2] - tri[0]; a11, a12, a22 = e1 @ e1, e1 @ e2, e2 @ e2; det = max(a11 * a22 - a12 * a12, 1e-18); q = matiere(m)
            if q.name not in idx: idx[q.name] = len(me.materials); me.materials.append(q)
            f.material_index = idx[q.name]
            for l in f.loop_indices: r = p[me.loops[l].vertex_index] - tri[0]; b1, b2 = r @ e1, r @ e2; s_, t_ = (a22 * b1 - a12 * b2) / det, (a11 * b2 - a12 * b1) / det; L.data[l].uv = uv[0] + s_ * (uv[1] - uv[0]) + t_ * (uv[2] - uv[0])
            n_ += 1
    print("toles : %d faces en relief posees sur %s" % (n_, ", ".join(MAT)))


if O.get("terre"):                                                               # forme en gris : une seule matiere mate pour mes pieces, sauf lumieres, vitres et etiquettes ; terre=.30 : clarte
    g_ = float(O["terre"]); g_ = .32 if g_ == 1 else g_; mt = bpy.data.materials.new("TERRE"); mt.use_nodes = True; p_ = next(n for n in mt.node_tree.nodes if n.type == "BSDF_PRINCIPLED"); p_.inputs["Base Color"].default_value = (g_, g_, g_, 1); p_.inputs["Roughness"].default_value = .55
    for o in MIENS:
        for sl in o.material_slots:
            if sl.material and not any(k in sl.material.name.lower() for k in ("vitre", "verre", "glace", "eclairage", "lampe", "etiquette", "teint", "coutures", "bande", "joint_noir", "doublure", "ecran", "noir", "lumi")): sl.link = "OBJECT"; sl.material = mt
toles()
if "etat" in O: pose_etat(lit(O["etat"]))
suit()
if "photos" in O:
    import json; PH = json.load(open(os.path.join(SF, "photos_fus.json"), encoding="utf8"))
    for v in O["photos"].split(","):
        q = PH["vues"][v]; c = PH["cameras"][q["photo"]]; pose_etat(lit(O.get("etat", q.get("etat", "")))); W1 = int(O.get("large_photo", 1200)); H1 = int(W1 * q["h"] / q["w"]); cx, cy = c["w"] / 2, c["h"] / 2; k = q["w"] / W1; VB3 = Matrix(((1, 0, 0), (0, 0, -1), (0, 1, 0)))
        M = (VB3 @ Matrix(c["R"]).transposed() @ Matrix(((1, 0, 0), (0, -1, 0), (0, 0, -1)))).to_4x4(); M.translation = (VB3 @ Vector(c["pos"])) * IN; cam.matrix_world = M; cam.data.sensor_fit = "HORIZONTAL"; cam.data.sensor_width = 36; cam.data.lens = c["f"] / q["w"] * 36; cam.data.shift_x = .5 - (cx - q["x0"]) / q["w"]; cam.data.shift_y = ((cy - q["y0"]) - H1 * k / 2) / q["w"]; SC.render.resolution_x, SC.render.resolution_y = W1, H1; SC.render.filepath = os.path.join(os.path.dirname(S), "r_%s.png" % v); bpy.ops.render.render(write_still=True); print("image", SC.render.filepath, flush=True)
    cam.data.shift_x = cam.data.shift_y = 0; SC.render.resolution_x, SC.render.resolution_y = W, H
if "video" in O:                                                                 # memes cameras que la video du vrai 960 (moteur ouvert) : on etire l'avion comme lors du calage, on rend en projection simple, puis on applique la deformation de l'objectif
    import json, numpy as np; VD = os.path.join(os.path.dirname(os.path.abspath(__file__)), "video_moteur"); Q = json.load(open(os.path.join(VD, "cameras.json"), encoding="utf8")); VB3 = Matrix(((1, 0, 0), (0, 0, -1), (0, 1, 0)))
    E = bpy.data.objects.new("ETIRE_VIDEO", None); SC.collection.objects.link(E); E.scale = (1, 1 / .967, 1); E.location = (0, (31.53 + 3.85 - (31.6 + 3.85) / .967) * IN, 0)
    for o in [o for o in SC.objects if o.parent is None and o not in (E, cam, so_)]: o.parent = E; o.matrix_parent_inverse = Matrix()
    for n in O["video"].split(","):
        v = Q["vues"][n]; c = Q["cameras"][v["cam"]]; W1 = int(O.get("large_photo", 1200)); H1 = int(round(W1 * v["taille"][1] / v["taille"][0])); X, Y = np.meshgrid((np.arange(W1) + .5) / W1 * v["taille"][0] / v["k"] + v["x0"], (np.arange(H1) + .5) / H1 * v["taille"][1] / v["k"] + v["y0"]); a, b = (X - c["cx"]) / c["f"], (Y - c["cy"]) / c["f"]; q = 1 - c["k1"] * (a * a + b * b); a, b = a * q, b * q
        m = .004; a0, a1, b0, b1 = a.min() - m, a.max() + m, b.min() - m, b.max() + m; W2 = int(W1 * 1.15); H2 = int(W2 * (b1 - b0) / (a1 - a0)); M = (VB3 @ Matrix(c["R"]).transposed() @ Matrix(((1, 0, 0), (0, -1, 0), (0, 0, -1)))).to_4x4(); M.translation = (VB3 @ Vector((c["C"][0], c["C"][1], c["C"][2]))) * IN; cam.matrix_world = M
        cam.data.sensor_fit = "HORIZONTAL"; cam.data.sensor_width = 36; cam.data.lens = 36 / (a1 - a0); cam.data.shift_x = (a0 + a1) / 2 / (a1 - a0); cam.data.shift_y = -(b0 + b1) / 2 / (a1 - a0); SC.render.resolution_x, SC.render.resolution_y = W2, H2; g = os.path.join(os.path.dirname(S), "r_v%s.png" % n); SC.render.filepath = g; bpy.ops.render.render(write_still=True)
        I = bpy.data.images.load(g, check_existing=False); I.colorspace_settings.name = "Non-Color"; P = np.array(I.pixels[:], np.float32).reshape(H2, W2, -1)[::-1]; u = np.clip((a - a0) / (a1 - a0) * W2 - .5, 0, W2 - 1.001); w = np.clip((b - b0) / (b1 - b0) * H2 - .5, 0, H2 - 1.001); i, j = w.astype(int), u.astype(int); fi, fj = (w - i)[..., None], (u - j)[..., None]
        P = (P[i, j] * (1 - fi) + P[i + 1, j] * fi) * (1 - fj) + (P[i, j + 1] * (1 - fi) + P[i + 1, j + 1] * fi) * fj; J = bpy.data.images.new("v" + n, W1, H1); J.colorspace_settings.name = "Non-Color"; P[..., 3] = 1; J.pixels = P[::-1].ravel(); J.filepath_raw = g; J.file_format = "PNG"; J.save(); print("image", g, flush=True)
    cam.data.shift_x = cam.data.shift_y = 0; SC.render.resolution_x, SC.render.resolution_y = W, H
if "centre" in O or not ("photos" in O or "video" in O or "cams" in O or any(k.startswith("oeil") for k in O)): vue(S, O.get("centre", "0,0,-200"), O.get("dir", "1,.6,.4"), O.get("large", 40), float(O.get("focale", 70)))
DOS = os.path.dirname(S); PRE = os.path.basename(S).rsplit(".", 1)[0]
def yeux(f, o, v, fo=20.0):
    """camera a l'oeil o, qui regarde le point v"""
    o, v = Vector(v3(o)), Vector(v3(v)); d = o - v; l = 36.0 / fo * d.length; vue(f, ",".join("%.4f" % x for x in v), ",".join("%.5f" % x for x in d), l, fo)
for k in sorted(k for k in O if k.startswith("oeil")): q = O[k].split(";"); yeux(os.path.join(DOS, PRE + "_" + q[0] + ".png"), q[1], q[2], float(q[3]) if len(q) > 3 else 20.0)
if "cams" in O:                                                                 # memes cameras que les photos calees de la cabine
    import json, numpy as np; PC = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/cabine/travail/"; CF, CM = json.load(open(PC + "cabine_cam.json")), json.load(open(PC + "mr_cam.json")); PHO = {"02": (CF["EB237652"], 6720, 4480), "01": (CF["EB237653"], 4480, 6720), "03": (CF["EB237654"], 4480, 6720), "04": (CM["M1"], 1000, 667), "05": (CM["M2"], 1000, 667), "06": (CM["M3"], 1000, 667), "07": (CM["M4"], 1000, 667)}
    for n in O["cams"].split(","):
        c, w, h = PHO[n]; W1 = int(O.get("large_photo", 1200)) if w > h else int(int(O.get("large_photo", 1200)) * .75); H1 = round(W1 * h / w); rv = np.array(c[3:6]); t = np.linalg.norm(rv); u = rv / t; K = np.array([[0, -u[2], u[1]], [u[2], 0, -u[0]], [-u[1], u[0], 0]]); R_ = (np.eye(3) + np.sin(t) * K + (1 - np.cos(t)) * K @ K) @ np.diag([-1., -1., 1.])
        M = Matrix([[*B(v)] for v in (R_[0], -R_[1], -R_[2])]).transposed().to_4x4(); M.translation = B(c[:3]) * IN; cam.matrix_world = M; cam.data.sensor_fit = "HORIZONTAL"; cam.data.sensor_width = 36; cam.data.lens = c[6] / w * 36; cam.data.shift_x = .5 - c[7] / w; cam.data.shift_y = (c[8] - h / 2) / w; SC.render.resolution_x, SC.render.resolution_y = W1, H1; SC.render.filepath = os.path.join(DOS, PRE + "_photo%s.png" % n); bpy.ops.render.render(write_still=True); print("image", SC.render.filepath, flush=True)
    cam.data.shift_x = cam.data.shift_y = 0; SC.render.resolution_x, SC.render.resolution_y = W, H
