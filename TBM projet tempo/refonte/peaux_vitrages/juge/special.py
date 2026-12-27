# ventre eclaire par dessous, zebre (reflets), envers (faces vues de dos en rouge), trous (panoramique depuis l'interieur) ; meme chargement que regarde.py + ailes et capot
import sys, os, bpy, math
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
J = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(os.path.dirname(os.path.dirname(J)), "outils", "regarde.py")
g = dict(__file__=R, __name__="regarde_bis"); src = open(R, encoding="utf8").read(); k = src.index('\ntoles()\nif "etat"'); k2 = src.index('if "photos" in O:'); exec(compile(src[:k], R, "exec"), g)
P_ = os.path.join(os.path.dirname(os.path.dirname(J)), "avion", "projet")
for nom in ("TBM960_AILES.blend", "TBM960_MOTEUR.blend"):
    with bpy.data.libraries.load(os.path.join(P_, nom), link=False) as (x, y): y.objects = x.objects
    N_ = [o for o in y.objects if o is not None and o.type not in ("LIGHT", "CAMERA")]
    for o in N_: g["SC"].collection.objects.link(o)
    g["groupe"](N_)
exec(compile(src[k:k2], R, "exec"), g)
SC = g["SC"]; O = g["O"]; B = g["B"]; vue = g["vue"]; IN = .0254; OUT = O["sortie"]; os.makedirs(OUT, exist_ok=True); base = g["base"]
bpy.context.view_layer.update()
bm = lambda o: next((m.name for m in o.data.materials if m), "")
# mesures : films d'immatriculation, pas des vis du pare-brise
def monde(o): M = o.matrix_world; return [M @ v.co for v in o.data.vertices]
V_, F_, k_ = [], [], 0
for o in SC.objects:
    if o.type == "MESH" and not o.hide_render and base(o.name).startswith(("PEAU_AR", "PEAU_MI", "PEAU_AV")) and "JOINT" not in o.name and "VIS" not in o.name:
        p = monde(o); o.data.calc_loop_triangles(); V_ += p; F_ += [[i + k_ for i in t.vertices] for t in o.data.loop_triangles]; k_ += len(p)
BV = BVHTree.FromPolygons(V_, F_)
for o in SC.objects:
    if o.type == "MESH" and base(o.name) in ("IMMAT_G", "IMMAT_D"):
        p = monde(o); o.data.calc_loop_triangles(); S = []
        for t in o.data.loop_triangles:
            a, b, c = (p[i] for i in t.vertices)
            for q in (a, b, c, (a + b) / 2, (b + c) / 2, (c + a) / 2, (a + b + c) / 3):
                loc, nor, _, _ = BV.find_nearest(q); S.append(((q - loc).dot(nor) / IN * 25.4, q))
        d = np.array([s[0] for s in S]); bad = [s for s in S if s[0] < .2]
        print("RESULTAT immat", base(o.name), "mm min %.2f med %.2f max %.2f ; sous .2 mm : %d/%d" % (d.min(), np.median(d), d.max(), len(bad), len(S)), [tuple(round(v, 1) for v in (s[1].x / IN, s[1].z / IN, -s[1].y / IN)) for s in sorted(bad, key=lambda s: s[0])[:4]])
for o in SC.objects:
    if o.type == "MESH" and base(o.name) in ("VITRE_PB_VIS", "VITRE_PILOTE_VIS", "VITRE_DROITE_VIS"):
        me = o.data; p = monde(o); par = list(range(len(p)))
        def f(i):
            while par[i] != i: par[i] = par[par[i]]; i = par[i]
            return i
        for e in me.edges: a, b = f(e.vertices[0]), f(e.vertices[1]); par[a] = b
        C = {}
        for i in range(len(p)): C.setdefault(f(i), []).append(p[i])
        c = [sum(v, Vector()) / len(v) for v in C.values()]; diam = [max((a - b).length for a in v for b in v) / IN * 25.4 for v in C.values()]
        nn = [min((a - b).length for j, b in enumerate(c) if j != i) / IN * 25.4 for i, a in enumerate(c)]
        print("RESULTAT vis", base(o.name), len(c), "diametre med %.1f mm ; plus proche voisine mm : p10 %.0f med %.0f p90 %.0f" % (np.median(diam), *np.percentile(nn, [10, 50, 90])))
# bas des joints (bande H) contre le haut du karman, flanc
J_ = [p for o in SC.objects if o.type == "MESH" and base(o.name) in ("PEAU_JOINTS_AV", "PEAU_JOINTS_MI") for p in monde(o)]
K_ = [p for o in SC.objects if o.type == "MESH" and base(o.name).startswith("KARMAN_CARENAGE_A") for p in monde(o)]
for z in (-146.1, -170.5, -196.1):
    for c in (1, -1):
        j = [p.z / IN for p in J_ if abs(-p.y / IN - z) < .45 and c * p.x / IN > 20]; q = [p.z / IN for p in K_ if abs(-p.y / IN - z) < .8 and c * p.x / IN > 20]
        if j and q: print("RESULTAT joint z=%.1f cote %s : bas du joint y=%.2f, haut du karman y=%.2f, vide %.1f cm" % (z, "G" if c > 0 else "D", min(j), max(q), (min(j) - max(q)) * 2.54))
def rend(n, c, d, l, f=35, taille=(1400, 1000)):
    SC.render.resolution_x, SC.render.resolution_y = taille; vue(os.path.join(OUT, n + ".png"), c, d, l, f)
# 1) ventre et dessous eclaires par dessous
sun = SC.objects["SOLEIL_ESSAI"]; r0 = sun.rotation_euler.copy(); sun.rotation_euler = (-B((.5, -1, .35))).to_track_quat("-Z", "Y").to_euler()
for n, c, d, l in (("b_ventre", "0,-27,-171", ".35,-1,.25", "14"), ("b_ventre_av", "3,-27,-105", ".35,-1,.25", "40"), ("b_ventre_2m", "0,-26,-190", ".55,-1,.3", "90"), ("b_ventre_ar", "0,-18,-290", ".4,-1,-.2", "90"), ("b_karman_bas", "-22,-26,-165", "-.55,-1,.25", "50")):
    rend(n, c, d, l)
sun.rotation_euler = r0
Vz = [("flg", "26,4,-178", "1,.2,.1", "80"), ("fld", "-26,4,-178", "-1,.2,.1", "80"), ("avg", "20,8,-105", ".75,.2,.65", "90"), ("avd", "-20,8,-105", "-.75,.2,.65", "90"),
      ("kar_g", "26,-14,-165", "1,.5,.15", "70"), ("kar_d", "-26,-14,-165", "-1,.5,.15", "70"), ("karj_g", "28,-12,-165", "1,.45,.1", "16"), ("karnez_g", "25,-13,-130", ".7,.35,.68", "22"), ("karnez_d", "-25,-13,-130", "-.7,.35,.68", "22"),
      ("karar_g", "22,-16,-218", ".85,.35,-.45", "40"), ("karar_d", "-22,-16,-218", "-.85,.35,-.45", "40"), ("pbpied", "0,21,-97", ".3,.7,.65", "44"), ("toit", "0,32,-220", ".35,.9,.15", "190"), ("bas", "0,-26,-170", ".35,-1,.15", "150"),
      ("coffre", "24,8,-88", "1,.35,.3", "44"), ("porte", "25,24,-216", "1,.3,.05", "66"), ("ar", "12,6,-320", ".9,.25,-.3", "100"), ("ard", "-12,6,-320", "-.9,.25,-.3", "100")]
cache0 = {o.name: o.hide_render for o in SC.objects}
def restaure():
    for o in SC.objects:
        if o.name in cache0: o.hide_render = cache0[o.name]
# 2) envers : avec les matieres d'origine remplacees
def mat(nom, f):
    m = bpy.data.materials.new(nom); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); o = nt.nodes.new("ShaderNodeOutputMaterial"); f(nt, o); return m
def emis(nom, col):
    def f(nt, o):
        e = nt.nodes.new("ShaderNodeEmission"); e.inputs[0].default_value = (*col, 1); nt.links.new(e.outputs[0], o.inputs[0])
    return mat(nom, f)
meshes = [o for o in SC.objects if o.type == "MESH" and not o.hide_render]
verre = lambda o, n: ("PARE_BRISE" in n) or ("HUBLOTS" in n) or ("VERRE" in n) or ("VITRES" in n)
noms_mat = {o.name: bm(o) for o in meshes}
def tous(m, o):
    o.data.materials.clear(); o.data.materials.append(m)
    for p in o.data.polygons: p.material_index = 0
monde0 = SC.world
def fenv(nt, o):
    ge = nt.nodes.new("ShaderNodeNewGeometry"); a = nt.nodes.new("ShaderNodeBsdfDiffuse"); a.inputs[0].default_value = (.4, .4, .42, 1); e = nt.nodes.new("ShaderNodeEmission"); e.inputs[0].default_value = (1, 0, 0, 1); mx = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(ge.outputs["Backfacing"], mx.inputs[0]); nt.links.new(a.outputs[0], mx.inputs[1]); nt.links.new(e.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], o.inputs[0])
M = mat("ENVERS", fenv); Vb = emis("VV", (0, .05, .2))
for o in meshes:
    n = noms_mat[o.name]
    if any(x in n for x in ("TOLE", "COUTURES", "BANDES", "ETIQ", "Registration")): o.hide_render = True
    elif verre(o, n): tous(Vb, o)
    else: tous(M, o)
SC.view_settings.view_transform = "Standard"; SC.view_settings.look = "None"; SC.cycles.samples = 12
for n, c, d, l in Vz:
    if n in ("flg", "fld", "avg", "avd", "kar_g", "kar_d", "toit", "bas", "ar", "ard"): rend("e_" + n, c, d, l)
# 3) zebre
def fz(nt, o):
    p = nt.nodes.new("ShaderNodeBsdfPrincipled"); p.inputs["Metallic"].default_value = 1; p.inputs["Roughness"].default_value = .02; p.inputs["Base Color"].default_value = (.8, .8, .8, 1); nt.links.new(p.outputs[0], o.inputs[0])
Mz = mat("MIROIR", fz)
for o in meshes:
    if not o.hide_render and not verre(o, noms_mat[o.name]): tous(Mz, o)
w = bpy.data.worlds.new("Z"); SC.world = w; w.use_nodes = True; nt = w.node_tree; nt.nodes.clear(); tc = nt.nodes.new("ShaderNodeTexCoord"); sx = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Generated"], sx.inputs[0])
a = nt.nodes.new("ShaderNodeMath"); a.operation = "MULTIPLY"; a.inputs[1].default_value = 36; nt.links.new(sx.outputs[2], a.inputs[0]); s = nt.nodes.new("ShaderNodeMath"); s.operation = "SINE"; nt.links.new(a.outputs[0], s.inputs[0])
c_ = nt.nodes.new("ShaderNodeMath"); c_.operation = "GREATER_THAN"; c_.inputs[1].default_value = 0; nt.links.new(s.outputs[0], c_.inputs[0]); bg = nt.nodes.new("ShaderNodeBackground"); so = nt.nodes.new("ShaderNodeOutputWorld"); nt.links.new(c_.outputs[0], bg.inputs[0]); nt.links.new(bg.outputs[0], so.inputs[0])
for o in SC.objects:
    if o.type == "LIGHT": o.hide_render = True
for n, c, d, l in Vz: rend("z_" + n, c, d, l)
# 4) trous : panoramiques depuis l'interieur, fond blanc, tout noir, verres magenta
restaure()
N0 = emis("NOIR", (0, 0, 0)); Vm = emis("MAG", (.2, 0, .2))
for o in meshes:
    n = noms_mat[o.name]
    if any(x in n for x in ("TOLE", "COUTURES", "ETIQ")): o.hide_render = True
    elif verre(o, n): o.hide_render = False; tous(Vm, o)
    else: tous(N0, o)
bg_ = bpy.data.worlds.new("BLANC"); SC.world = bg_; bg_.use_nodes = True; nt = bg_.node_tree; nt.nodes.clear(); bg = nt.nodes.new("ShaderNodeBackground"); so = nt.nodes.new("ShaderNodeOutputWorld"); bg.inputs[0].default_value = (1, 1, 1, 1); nt.links.new(bg.outputs[0], so.inputs[0])
SC.cycles.samples = 4; SC.cycles.use_denoising = False; SC.cycles.use_adaptive_sampling = False
cam = SC.camera; cam.data.type = "PANO"; cam.data.panorama_type = "EQUIRECTANGULAR"; SC.render.resolution_x, SC.render.resolution_y = 2000, 1000
pts = dict(poste="0,20,-125", cabine="0,14,-195", arriere="0,14,-250", cone="0,14,-305", soute="0,2,-84", sous_plancher="0,-20,-150")
for etat, suf in (({}, "ferme"), ({"cabine": 1, "pilote": 1}, "ouvert")):
    g["pose_etat"](etat)
    for n, c in pts.items():
        p = B([float(x) for x in c.split(",")]) * IN; cam.matrix_world = Matrix.Translation(p) @ Matrix.Rotation(math.pi / 2, 4, "X"); SC.render.filepath = os.path.join(OUT, "t_%s_%s.png" % (n, suf)); bpy.ops.render.render(write_still=True); print("image", n, suf, flush=True)
