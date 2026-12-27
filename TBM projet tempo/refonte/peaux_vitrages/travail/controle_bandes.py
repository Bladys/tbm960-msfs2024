# -*- coding: utf-8 -*-
"""bl controle_bandes.py <fus1.blend ou fuselage fini.blend> [voisins=<blend du fuselage entier>] [seuil=.3] : bandes, pastilles et films poses sur la peau.
Pour chaque face des planches H, N, U, I, J (et R avec tout=1) : hauteur au-dessus de la surface dessous (mm), points noyes, points en l'air, points sans rien dessous (ouverture), recouvrements entre bandes."""
import bpy, sys, os, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.dont_write_bytecode = True; A = sys.argv[sys.argv.index("--") + 1:]; O = dict(a.split("=", 1) for a in A[1:]); bpy.ops.wm.open_mainfile(filepath=A[0], load_ui=False); IN = .0254; base = lambda n: n.split(".")[0].replace("_MESH", "")
if "voisins" in O:
    ici = {base(o.name) for o in bpy.data.objects}; mods = tuple(O.get("remplace", "peau,vitrage,karman,immat").split(","))
    with bpy.data.libraries.load(O["voisins"], link=False) as (x, y): y.objects = x.objects
    for o in y.objects:
        if o is not None and o.type == "MESH" and base(o.name) not in ici and o.get("module") not in mods: bpy.context.scene.collection.objects.link(o)
bpy.context.view_layer.update()
def lettre(o):
    l = o.get("atlas")
    if l: return str(l)[:1]
    m = next((m.name for m in o.data.materials if m), ""); return {"TBM960_TOLE": "H", "TBM960_TOLE_NOIRE": "N", "TBM960_COUTURES": "U", "TBM960_BANDES": "R"}.get(m.split(".")[0], "V" if any(k in m for k in ("PARE_BRISE", "HUBLOTS", "GLACE", "VITRE")) else "E" if "ETIQUETTE" in m else "I" if "Registration" in m or "IMMAT" in m.upper() else "x")
def geo_(o):
    M = np.array(o.matrix_world); V = np.array([v.co[:] for v in o.data.vertices]) @ M[:3, :3].T + M[:3, 3]; return V / IN, [tuple(p.vertices) for p in o.data.polygons]
films = "HNUIJ" + ("R" if O.get("tout") else ""); V, F, n0 = [], [], 0; B = []
for o in bpy.context.scene.objects:
    if o.type != "MESH" or not o.data.polygons or o.name.startswith(("TBM960_COL", "ISSUE_BAIE")): continue
    l = lettre(o); v, f = geo_(o)
    if l in films: B.append((o, l, v, f)); continue
    if l in "VE" or l == "R": continue
    V.append(v); F += [tuple(k + n0 for k in t) for t in f]; n0 += len(v)
sol = BVHTree.FromPolygons(np.concatenate(V).tolist(), F); print("sol : %d faces, bandes et films : %d objets" % (len(F), len(B)))
BV, BF, BI, n1 = [], [], [], 0
for i, (o, l, v, f) in enumerate(B): BV.append(v); BF += [tuple(k + n1 for k in t) for t in f]; BI += [(i, j) for j in range(len(f))]; n1 += len(v)
tb = BVHTree.FromPolygons(np.concatenate(BV).tolist(), BF) if BF else None; H = lambda p: "x %.1f y %.1f a %.1f" % (p[0], p[2], -p[1]); seuil = float(O.get("seuil", .3))
for i, (o, l, v, f) in enumerate(B):
    h, noyes, vide, croise = [], [], [], {}
    for j, t in enumerate(f):
        P = v[list(t)]; c = P.mean(0); n = np.cross(P[1] - P[0], P[2] - P[0]) if len(P) == 3 else np.cross(P[2] - P[0], P[3] - P[1]); n = n / max(np.linalg.norm(n), 1e-12)
        for p in [c] + [c + .9 * (q - c) for q in P] + [c + .9 * (.5 * (P[k] + P[(k + 1) % len(P)]) - c) for k in range(len(P))]:
            r = sol.ray_cast(Vector(p + .15 * n), Vector(-n), .45)
            if r[0] is None: vide.append(p); continue
            e = (r[3] - .15) * 25.4; h.append(e); noyes.append(p) if e < 0 else None
        r = tb.ray_cast(Vector(c + .1 * n), Vector(-n), .3); d0 = 0.0
        while r[0] is not None:
            k, q = BI[r[2]]
            if k != i or (q != j and not set(f[q]) & set(t) and np.linalg.norm(np.array(r[0]) - c) < .08): croise.setdefault(B[k][0].name, []).append(c)
            d0 += r[3] + 1e-4
            if d0 > .25: break
            r = tb.ray_cast(Vector(c + (.1 - d0) * n), Vector(-n), .3 - d0)
    h = np.array(h or [0.0]); haut = h[h > seuil]; print("%-26s %s %5d faces | hauteur mm mini %+.3f p50 %.3f p99 %.3f max %.3f | noyes %d (au pire %.3f) | en l'air (> %.2f) %d | sans fond %d" % (o.name, l, len(f), h.min(), np.median(h), np.percentile(h, 99), h.max(), len(noyes), h.min(), seuil, len(haut), len(vide)), flush=True)
    for nom, L in (("noye", noyes), ("vide", vide)):
        if L:
            Q = np.array(L); gr = {}
            for p in Q: gr.setdefault(tuple(np.round(p / 6).astype(int)), []).append(p)
            print("      %s :" % nom, " ; ".join("%s (%d)" % (H(np.mean(g, 0)), len(g)) for g in sorted(gr.values(), key=len, reverse=True)[:6]))
    for k, L in croise.items(): print("      croise %s : %d faces, vers %s" % (k, len(L), " ; ".join(H(p) for p in L[:4])))
