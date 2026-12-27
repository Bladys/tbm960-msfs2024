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
sauf = tuple(O["remplace"].split(","))
def estmod(o): return o.get("module") in sauf or base(o.name).startswith(sauf)
jeux = {"APRES": [o for o in SC.objects if o.type == "MESH" and not o.hide_render], "AVANT": [o for o in SC.objects if o.type == "MESH" and ((not o.hide_render and not (estmod(o) and o.name in MAIN)) or (estmod(o) and o.name not in MAIN))]}
c, d, l = "26,4,-178", "1,.2,.1", 80
for et, objs in jeux.items():
    BV, QUI = arbre(objs); c_ = B(v3(c)) * IN; d_ = B(v3(d)).normalized(); dist = l * IN * 35 / 36; p = c_ + d_ * dist; z = d_; h = Vector((0, 0, 1)); x = h.cross(z).normalized(); y = z.cross(x); s = 36 / 35 / 1400
    vus = {}
    for py in range(100, 340, 1):
        for px in range(690, 925, 1):
            r = (x * ((px - 700) * s) + y * ((500 - py) * s) - z).normalized(); h_, nor, i, _ = BV.ray_cast(p, r)
            if h_ is None: continue
            o = QUI[i]; k_ = (o.name, next((m.name for m in o.data.materials if m), ""), bool(nor.dot(r) > 0)); vus[k_] = vus.get(k_, 0) + 1
    print("RESULTAT hublot", et, "(objet, matiere, vu de dos) -> pixels :", sorted(vus.items(), key=lambda a: -a[1])[:12])
# virole du capot contre la peau avant : sommets a moins de .6 mm
for et, objs in jeux.items():
    for cible in ("PEAU_AV", "PEAU_PANNEAU_DROIT"):
        T = [o for o in objs if base(o.name).startswith(cible) and "JOINT" not in o.name and "VIS" not in o.name]
        if not T: continue
        BT, QT = arbre(T)
        for o in [o for o in objs if base(o.name).startswith("VIROLE")]:
            P = [o.matrix_world @ v.co for v in o.data.vertices]; o.data.calc_loop_triangles(); Q = P + [sum((P[i] for i in t.vertices), Vector()) / 3 for t in o.data.loop_triangles]
            L = []
            for q in Q:
                loc, nor, i, dist = BT.find_nearest(q)
                if dist / IN * 25.4 < .8: L.append(q)
            if L: print("RESULTAT virole", et, o.name, "contre", cible, ":", len(L), "points a moins de .8 mm sur", len(Q), "; z de", round(min(-q.y / IN for q in L), 1), "a", round(max(-q.y / IN for q in L), 1), "in ; cote", sorted(set("G" if q.x > 0 else "D" for q in L)))
    T = [o for o in objs if base(o.name).startswith("PEAU_AV") or base(o.name) == "PEAU_PANNEAU_DROIT"]; V_ = [o for o in objs if base(o.name).startswith(("VIROLE", "PEAU", "PANNEAU"))]
    BV, QUI = arbre(V_)
    for side in (1, -1):
        for a in (-72, -74, -76, -78, -80, -84):
            for yy in (8, 0, -8):
                h_, nor, i, _ = BV.ray_cast(B((side * 60, yy, a)) * IN, B((-side, 0, 0)).normalized())
                if h_ is None: continue
                h2, n2, i2, _ = BV.ray_cast(h_ + B((-side, 0, 0)).normalized() * 1e-5, B((-side, 0, 0)).normalized())
                if et == "APRES": print("RESULTAT coupe", "G" if side > 0 else "D", "z", a, "y", yy, ":", QUI[i].name, "x=%.3f" % (h_.x / IN), "| dessous", (QUI[i2].name, "x=%.3f" % (h2.x / IN)) if h2 is not None and abs(h2.x - h_.x) / IN < .5 else "-")
