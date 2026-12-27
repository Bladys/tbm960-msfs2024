# -*- coding: utf-8 -*-
"""Contacts entre pieces de l'avion assemble, dans une suite d'etats de COMMANDES. blender --background --python contacts.py -- <sortie.txt> <jeu>"""
import sys, os, math, time, json
sys.dont_write_bytecode = True
import bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
A = sys.argv[sys.argv.index("--") + 1:]; SORTIE, JEU = A[0], A[1]; IN = .0254; T0 = time.time()
bpy.ops.wm.open_mainfile(filepath="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/revue3/projet/TBM960_ENSEMBLE.blend")
SC = bpy.context.scene; CMD = bpy.data.objects["COMMANDES"]; REPOS = {k: CMD[k] for k in CMD.keys() if not k.startswith("_") and isinstance(CMD[k], (int, float))}
F = open(SORTIE, "w", encoding="utf-8")
def dit(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); F.write(s + "\n"); F.flush()
dit("REPOS", REPOS)
def pose(e):
    for k, v in REPOS.items(): CMD[k] = type(v)(e.get(k, dict(TRAIN=100.0, AMORTISSEUR=68.0).get(k, v)))
    CMD.update_tag(); f = 90 - e.get("pas", 19.5); SC.frame_set(int(math.floor(f)), subframe=f - math.floor(f)); bpy.context.view_layer.update()
OB = [o for o in bpy.data.objects if o.type == "MESH" and len(o.data.polygons) and o.name not in ("SOL",) and not any(c.name == "PRESENTATION" for c in o.users_collection)]
def racine(o):
    p = o.parent
    while p is not None and p.type == "MESH": p = p.parent
    return p.name if p is not None else "-"
P = {}
for o in OB:
    me = o.data; c = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get("co", c); me.calc_loop_triangles(); t = np.zeros(len(me.loop_triangles) * 3, int); me.loop_triangles.foreach_get("vertices", t)
    P[o.name] = dict(o=o, c=c.reshape(-1, 3), t=t.reshape(-1, 3), M=None, g=racine(o), peau=bool(o.vertex_groups) and any(m.type == "ARMATURE" for m in o.modifiers))
dit("objets", len(P), "triangles", sum(len(p["t"]) for p in P.values()), "%.0f s" % (time.time() - T0))
VERS = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]]) / IN
def place():
    dg = bpy.context.evaluated_depsgraph_get(); bouge = []
    for n, p in P.items():
        o = p["o"].evaluated_get(dg); M = np.array(o.matrix_world)
        if p["peau"]:
            me = o.to_mesh(); c = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get("co", c); c = c.reshape(-1, 3); o.to_mesh_clear()
            w = (c @ M[:3, :3].T + M[:3, 3]) @ VERS.T; ch = p["M"] is None or np.abs(w - p["w"]).max() > 1e-4
        else:
            ch = p["M"] is None or np.abs(M - p["M"]).max() > 1e-6; w = (p["c"] @ M[:3, :3].T + M[:3, 3]) @ VERS.T if ch else p["w"]
        if ch:
            p["M"], p["w"] = M, w; p["lo"], p["hi"] = w.min(0), w.max(0); p["bvh"] = None; bouge.append(n)
        p["cache"] = n.startswith("GPU_CABLE") and CMD["PRISE_DE_PARC"] < 70
    return bouge
def arbre(p):
    if p["bvh"] is None: p["bvh"] = BVHTree.FromPolygons(p["w"].tolist(), p["t"].tolist())
    return p["bvh"]
def dedans(b, v):
    n = 0; o_ = Vector(v); di = Vector((.3713, .7319, .5714)).normalized()
    while n < 60:
        h = b.ray_cast(o_, di)
        if h[0] is None: break
        n += 1; o_ = h[0] + di * 1e-4
    return n % 2 == 1
def profond(p, q, T_):
    """profondeur maxi (pouces) des sommets des triangles T_ de p sous la surface de q"""
    pire, ou = 0.0, None; b = arbre(q); V = np.unique(p["t"][T_].ravel())
    for i in V[:400]:
        v = p["w"][i]; r = b.find_nearest(Vector(v))
        if r[0] is None: continue
        d = (Vector(v) - r[0]).dot(r[1]); e = (Vector(v) - r[0]).length
        if d < 0 and e > pire and dedans(b, v): pire, ou = e, v
    return pire, ou
def paires(mob, NOMS):
    """couples dont l'un au moins est mobile et dont les triangles se croisent"""
    R = {}; vus = set()
    for a in mob:
        p = P[a]
        if p["cache"]: continue
        for b in NOMS:
            q = P[b]
            if a == b or q["cache"] or (p["g"] == q["g"]) or (b, a) in vus or np.any(p["lo"] > q["hi"]) or np.any(q["lo"] > p["hi"]): continue
            vus.add((a, b)); X = arbre(p).overlap(arbre(q))
            if X: R[tuple(sorted((a, b)))] = (a, b, X)
    return R
NOMS = list(P)
pose({}); place(); G0 = {n: p["M"].copy() for n, p in P.items()}; W0 = {n: p["w"] for n, p in P.items() if p["peau"]}
def mobiles():
    return [n for n, p in P.items() if (np.abs(p["M"] - G0[n]).max() > 1e-6 if not p["peau"] else np.abs(p["w"] - W0[n]).max() > 1e-4)]
# etat de repos : on garde tous les couples qui se croisent deja entre groupes differents (joints, axes...)
K = dict(PORTE_CABINE=100, PORTE_PILOTE=100, COFFRE_AVANT=100, PRISE_DE_PARC=100, ISSUE_SECOURS=100, PORTE_OXYGENE=100, PORTE_GAUCHE=100, PORTE_DROITE=100, BOUCHON_HUILE=100)
JEUX = {}
if JEU == "seuls":
    for k in ("PORTE_CABINE", "PORTE_PILOTE", "COFFRE_AVANT", "PRISE_DE_PARC", "ISSUE_SECOURS", "PORTE_OXYGENE"):
        JEUX[k] = [("%s %d" % (k, t), {k: t}) for t in range(0, 101, 5)]
elif JEU == "ensemble":
    JEUX["tout a la fois"] = [("tout %d" % t, {k: t for k in K}) for t in range(0, 101, 5)]
    JEUX["capot ouvert, coffre bouge"] = [("capot g %d coffre %d" % (g, t), dict(K, PORTE_GAUCHE=g, COFFRE_AVANT=t)) for g in (0, 30, 60, 100) for t in range(0, 101, 10)]
    JEUX["coffre ouvert, pilote bouge"] = [("coffre %d pilote %d" % (g, t), dict(COFFRE_AVANT=g, PORTE_PILOTE=t)) for g in (100, 50) for t in range(0, 101, 10)]
    JEUX["tout ouvert, train bouge"] = [("train %d" % t, dict(K, TRAIN=t, AMORTISSEUR=0)) for t in range(0, 101, 5)] + [("braquage %d" % b, dict(K, BRAQUAGE=b)) for b in (-28, 28)]
    JEUX["train rentre, prise de parc bouge"] = [("train %d gpu %d" % (g, t), dict(TRAIN=g, AMORTISSEUR=0, PRISE_DE_PARC=t)) for g in (0, 30, 60) for t in range(0, 101, 10)]
    JEUX["helice"] = [("helice %d" % t, dict(K, ROTATION_HELICE=t)) for t in range(0, 72, 6)]
for nom, E in JEUX.items():
    vus = {}; dit("\n===== " + nom)
    pose({}); place(); base = None
    # mobiles sur tout le jeu
    M_ = set()
    for lab, e in E: pose(e); place(); M_ |= set(mobiles())
    dit("pieces mobiles", len(M_)); pose({}); place(); B0 = paires(sorted(M_), NOMS); base = {k: len(v[2]) for k, v in B0.items()}
    for lab, e in E:
        pose(e); place(); R = paires(sorted(M_), NOMS)
        for k, (a, b, X) in R.items():
            n0 = base.get(k, 0)
            if len(X) <= n0 * 1.3 + 2 and n0: continue
            pa, pb = P[a], P[b]; ta, tb = np.array(sorted({x[0] for x in X})), np.array(sorted({x[1] for x in X})); d1, o1 = profond(pa, pb, ta); d2, o2 = profond(pb, pa, tb); d, ou = (d1, o1) if d1 >= d2 else (d2, o2)
            c = pa["w"][pa["t"][ta]].mean(1); vus.setdefault(k, []).append((d, len(X), lab, ou if ou is not None else c.mean(0), c.min(0), c.max(0), n0))
    for (a, b), L in sorted(vus.items(), key=lambda kv: -max(x[0] for x in kv[1])):
        w = max(L, key=lambda x: (x[0], x[1])); dit("CROISE %-26s %-26s prof %.2f  n %4d (repos %d)  pire a [%s] en (%.1f, %.1f, %.1f)  zone (%.1f %.1f %.1f)-(%.1f %.1f %.1f)  %d etats : %s" % (a, b, w[0], w[1], w[6], w[2], *w[3], *w[4], *w[5], len(L), ", ".join(x[2].split(" ", 1)[1] if nom in K else x[2] for x in L[:24])))
    dit("--- %d couples, %.0f s" % (len(vus), time.time() - T0))
F.close()
