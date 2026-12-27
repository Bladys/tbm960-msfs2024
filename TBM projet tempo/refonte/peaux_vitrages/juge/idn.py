# qui est sous tel pixel (nom, point, normale), films qui flottent, gros plans texturés du bas des joints, puis zebre AVANT (anciennes pieces)
import sys, os, bpy, math
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
J = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(os.path.dirname(os.path.dirname(J)), "outils", "regarde.py")
g = dict(__file__=R, __name__="regarde_bis"); src = open(R, encoding="utf8").read(); k0 = src.index('\nif "contexte" in O:'); k = src.index('\ntoles()\nif "etat"'); k2 = src.index('if "photos" in O:')
exec(compile(src[:k0], R, "exec"), g); MAIN = set(o.name for o in g["SC"].objects); exec(compile(src[k0:k], R, "exec"), g)
P_ = os.path.join(os.path.dirname(os.path.dirname(J)), "avion", "projet")
for nom in ("TBM960_AILES.blend", "TBM960_MOTEUR.blend"):
    with bpy.data.libraries.load(os.path.join(P_, nom), link=False) as (x, y): y.objects = x.objects
    N_ = [o for o in y.objects if o is not None and o.type not in ("LIGHT", "CAMERA")]
    for o in N_: g["SC"].collection.objects.link(o)
    g["groupe"](N_); MAIN_X = None
exec(compile(src[k:k2], R, "exec"), g)
SC = g["SC"]; O = g["O"]; B = g["B"]; vue = g["vue"]; base = g["base"]; IN = .0254; OUT = O["sortie"]; os.makedirs(OUT, exist_ok=True)
v3 = lambda s: [float(x) for x in s.split(",")]; J_ = lambda p: tuple(round(v, 2) for v in (p.x / IN, p.z / IN, -p.y / IN))
bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
def arbre(objs):
    V, F, qui, k_ = [], [], [], 0
    for o in objs:
        M = o.matrix_world; o.data.calc_loop_triangles(); p = [M @ v.co for v in o.data.vertices]; V += p; F += [[i + k_ for i in t.vertices] for t in o.data.loop_triangles]; qui += [o] * len(o.data.loop_triangles); k_ += len(p)
    return BVHTree.FromPolygons(V, F), qui
vis = [o for o in SC.objects if o.type == "MESH" and not o.hide_render]
BV, QUI = arbre(vis)
def rayon(p, d, n=4):
    R_ = []
    for _ in range(n):
        h, nor, i, _ = BV.ray_cast(p, d)
        if h is None: break
        o = QUI[i]; R_.append("%s%s %s n=(%.2f,%.2f,%.2f)" % (o.name, "" if o.name in MAIN else "(contexte)", J_(h), nor.x, nor.z, -nor.y)); p = h + d * 1e-5
    return R_
def pix(vn, c, d, l, f, W, H, px, py):
    c_ = B(v3(c)) * IN; d_ = B(v3(d)).normalized(); dist = float(l) * IN * f / 36; p = c_ + d_ * dist; z = d_; h = Vector((0, 0, 1)) if abs(z.z) < .98 else Vector((0, 1, 0)); x = h.cross(z).normalized(); y = z.cross(x)
    s = 36 / f / max(W, H); r = (x * ((px - W / 2) * s) + y * ((H / 2 - py) * s) - z).normalized(); print("RESULTAT", vn, (px, py), " | ".join(rayon(p, r, 3)) or "RIEN", flush=True)
V_ = dict(karj=("28,-12,-165", "1,.45,.1", 16, [(600, 462), (660, 500), (715, 520), (760, 560), (932, 690), (1000, 705), (400, 640)]),
          pbpied=("0,21,-97", ".3,.7,.65", 44, [(440, 530), (480, 560), (545, 545), (560, 595), (640, 610), (408, 637), (850, 690), (900, 692)]),
          coffre=("24,8,-88", "1,.35,.3", 44, [(200, 600), (270, 600), (340, 600), (375, 600), (450, 600), (330, 310), (290, 770), (900, 195), (860, 180), (940, 210), (1000, 260), (1075, 325), (1110, 350), (600, 522), (740, 560)]),
          flg=("26,4,-178", "1,.2,.1", 80, [(560, 390), (600, 372)]),
          e_ar=("12,6,-320", ".9,.25,-.3", 100, [(700, 160), (900, 178)]),
          m_cone=("8,8,-350", ".9,.3,-.3", 26, [(795, 217), (760, 225), (835, 210), (810, 180)]))
for n, (c, d, l, P) in V_.items():
    for px, py in P: pix(n, c, d, l, 35, 1400, 1000, px, py)
for et, pt, dirs in (("trou_plancher", "0,-20,-150", [(x, y, 1.0) for x in (-.04, -.02, 0, .02, .04) for y in (-.05, -.07, -.09)]),):
    for dd in dirs:
        r = rayon(B(v3(pt)) * IN, B(dd).normalized(), 3); print("RESULTAT", et, dd, " | ".join(r) or "RIEN")
# films d'immatriculation : points loin de TOUTE surface
tous = [o for o in vis if base(o.name) not in ("IMMAT_G", "IMMAT_D")]; BT, QT = arbre(tous)
for o in vis:
    if base(o.name) in ("IMMAT_G", "IMMAT_D"):
        L = []
        for v in o.data.vertices:
            q = o.matrix_world @ v.co; loc, nor, i, dist = BT.find_nearest(q); L.append((dist / IN * 25.4, (q - loc).dot(nor) / IN * 25.4, J_(q), QT[i].name))
        L.sort(reverse=True); print("RESULTAT film", o.name, "sommets", len(L), "distance mm max %.2f p99 %.2f med %.2f min %.2f" % (L[0][0], np.percentile([a[0] for a in L], 99), np.median([a[0] for a in L]), L[-1][0]), "les plus loin", L[:3])
def rend(n, c, d, l, f=35, taille=(1400, 1000)):
    SC.render.resolution_x, SC.render.resolution_y = taille; vue(os.path.join(OUT, n + ".png"), c, d, str(l), f)
for n, c, d, l in (("h_joint1705_bas", "25.5,-7.5,-170.5", "1,.12,.12", 16), ("h_joint1961_bas_d", "-25.5,-8,-196.1", "-1,.12,-.12", 16), ("h_cone_plaque", "8,8,-350", ".9,.3,-.3", 12)): rend(n, c, d, l)
# zebre AVANT : les anciennes pieces reprennent leur place
sauf = tuple(O["remplace"].split(",")); n_old = n_new = 0
for o in SC.objects:
    if o.type == "MESH" and (o.get("module") in sauf or base(o.name).startswith(sauf)):
        if o.name in MAIN: o.hide_render = True; n_new += 1
        else: o.hide_render = False; n_old += 1
print("RESULTAT avant : anciennes", n_old, "nouvelles cachees", n_new)
def emis(nom, col):
    m = bpy.data.materials.new(nom); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); o = nt.nodes.new("ShaderNodeOutputMaterial"); e = nt.nodes.new("ShaderNodeEmission"); e.inputs[0].default_value = (*col, 1); nt.links.new(e.outputs[0], o.inputs[0]); return m
Vb = emis("VV", (0, .05, .2)); Mz = bpy.data.materials.new("MIROIR"); Mz.use_nodes = True; nt = Mz.node_tree; nt.nodes.clear(); ou = nt.nodes.new("ShaderNodeOutputMaterial"); p = nt.nodes.new("ShaderNodeBsdfPrincipled"); p.inputs["Metallic"].default_value = 1; p.inputs["Roughness"].default_value = .02; p.inputs["Base Color"].default_value = (.8, .8, .8, 1); nt.links.new(p.outputs[0], ou.inputs[0])
for o in [o for o in SC.objects if o.type == "MESH" and not o.hide_render]:
    nm = next((m.name for m in o.data.materials if m), "")
    if any(x in nm for x in ("TOLE", "COUTURES", "BANDES", "ETIQ", "Registration")): o.hide_render = True; continue
    m = Vb if any(x in nm for x in ("PARE_BRISE", "HUBLOTS", "VERRE", "VITRES")) else Mz
    o.data.materials.clear(); o.data.materials.append(m)
    for pl in o.data.polygons: pl.material_index = 0
SC.view_settings.view_transform = "Standard"; SC.view_settings.look = "None"; SC.cycles.samples = 12
w = bpy.data.worlds.new("Z"); SC.world = w; w.use_nodes = True; nt = w.node_tree; nt.nodes.clear(); tc = nt.nodes.new("ShaderNodeTexCoord"); sx = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(tc.outputs["Generated"], sx.inputs[0])
a = nt.nodes.new("ShaderNodeMath"); a.operation = "MULTIPLY"; a.inputs[1].default_value = 36; nt.links.new(sx.outputs[2], a.inputs[0]); s = nt.nodes.new("ShaderNodeMath"); s.operation = "SINE"; nt.links.new(a.outputs[0], s.inputs[0])
c_ = nt.nodes.new("ShaderNodeMath"); c_.operation = "GREATER_THAN"; c_.inputs[1].default_value = 0; nt.links.new(s.outputs[0], c_.inputs[0]); bg = nt.nodes.new("ShaderNodeBackground"); so = nt.nodes.new("ShaderNodeOutputWorld"); nt.links.new(c_.outputs[0], bg.inputs[0]); nt.links.new(bg.outputs[0], so.inputs[0])
for o in SC.objects:
    if o.type == "LIGHT": o.hide_render = True
for n, c, d, l in (("av_karj_g", "28,-12,-165", "1,.45,.1", 16), ("av_coffre", "24,8,-88", "1,.35,.3", 44), ("av_pbpied", "0,21,-97", ".3,.7,.65", 44)): rend(n, c, d, l)
