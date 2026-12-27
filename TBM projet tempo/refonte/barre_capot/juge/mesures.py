# -*- coding: utf-8 -*-
"""Controles du juge (lecture seule) : bl mesures.py <essai.blend> <sortie.txt>"""
import sys, bpy, bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
F, S = sys.argv[sys.argv.index("--") + 1:][:2]; bpy.ops.wm.open_mainfile(filepath=F); IN = .0254; L = []
def p(*a): L.append(" ".join(str(x) for x in a))
H = lambda v: (round(v.x / IN, 2), round(v.z / IN, 2), round(-3.85 + v.y / IN, 2))     # (x, y, s)
base = lambda n: n[:-4] if len(n) > 4 and n[-4] == "." and n[-3:].isdigit() else n
CMD = bpy.data.objects.get("COMMANDES"); objs = [o for o in bpy.data.objects if o.type == "MESH"]
def etat(k):
    CMD["PORTE_GAUCHE"] = 100.0 * k; CMD["PORTE_DROITE"] = 100.0 * k; CMD.update_tag(); bpy.context.scene.frame_set(1); bpy.context.scene.frame_set(0); bpy.context.view_layer.update()
def monde(o):
    dg = bpy.context.evaluated_depsgraph_get(); e = o.evaluated_get(dg); m = e.to_mesh(); V = [e.matrix_world @ v.co for v in m.vertices]; m.calc_loop_triangles(); T = [tuple(t.vertices) for t in m.loop_triangles]; e.to_mesh_clear(); return V, T
MIENNES = ("BATI_MOTEUR", "RUBANS_BATI", "SILENTBLOCS", "TIGE_", "TIRANT_", "PORTE_G_INT", "PORTE_D_INT", "PALETTE", "FERRURE_TIRANT", "VIS_PORTE", "CADRE_PORTES", "JOINT_ROUGE", "CROCHET")
etat(1.0)
p("== pieces de la zone (triangles, parent, boite x,y,s porte ouverte)")
W = {}
for o in sorted(objs, key=lambda o: o.name):
    V, T = monde(o)
    if not V: continue
    W[o.name] = (V, T)
    if base(o.name).startswith(MIENNES):
        h = [H(v) for v in V]; p(o.name, len(T), o.parent.name if o.parent else "-", [min(c[i] for c in h) for i in range(3)], [max(c[i] for c in h) for i in range(3)], "cache" if o.hide_render else "")
p("== noms contenant CROCHET / n123 :", [o.name for o in bpy.data.objects if "CROCHET" in o.name])
p("== noeuds AXE_ :", [o.name for o in bpy.data.objects if o.name.startswith("AXE_")])
# composantes des pieces de la zone : ouvertes, retournees, flottantes
p("== composantes (bords ouverts, volume negatif, jour avec toute autre geometrie > 0.03 in)")
ARB = {n: BVHTree.FromPolygons(V, T) for n, (V, T) in W.items()}
BOITE = {n: ([min(v[i] for v in V) for i in range(3)], [max(v[i] for v in V) for i in range(3)]) for n, (V, T) in W.items()}
for n, (V, T) in W.items():
    if not base(n).startswith(MIENNES): continue
    # soudure par position puis composantes
    cle = {}; idx = []
    for v in V:
        k = (round(v.x / 2e-5), round(v.y / 2e-5), round(v.z / 2e-5)); idx.append(cle.setdefault(k, len(cle)))
    par = list(range(len(cle)))
    def racine(a):
        while par[a] != a: par[a] = par[par[a]]; a = par[a]
        return a
    for t in T:
        a = racine(idx[t[0]])
        for q in t[1:]:
            b = racine(idx[q]); par[b] = a
    C = {}
    for t in T: C.setdefault(racine(idx[t[0]]), []).append(t)
    nb_ouv = 0; nb_neg = 0; flot = []; neg = []
    for ts in C.values():
        ar = {}
        for t in ts:
            for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])):
                e = (idx[a], idx[b]);
                if e[0] == e[1]: continue
                k = (min(e), max(e)); ar[k] = ar.get(k, 0) + 1
        bords = sum(1 for c in ar.values() if c == 1)
        if bords: nb_ouv += 1
        vol = sum(V[t[0]].dot(V[t[1]].cross(V[t[2]])) for t in ts) / 6
        pts = list({i for t in ts for i in t})
        if not bords and vol < -1e-10: nb_neg += 1; neg.append(H(V[pts[0]]))
        # jour : plus petite distance de la composante a toute autre geometrie
        mini = 1e9
        lo = [min(V[i][k] for i in pts) for k in range(3)]; hi = [max(V[i][k] for i in pts) for k in range(3)]
        autres = [m for m, (a, b) in BOITE.items() if m != n and all(a[k] <= hi[k] + .004 and b[k] >= lo[k] - .004 for k in range(3))]
        meme = [t for t in T if racine(idx[t[0]]) != racine(idx[ts[0][0]])]
        arbres = [ARB[m] for m in autres] + ([BVHTree.FromPolygons(V, meme)] if meme else [])
        mien = BVHTree.FromPolygons(V, ts); touche = False
        for A in arbres:
            if mien.overlap(A): touche = True; break
        if not touche:
            for A in arbres:
                for i in pts[::max(1, len(pts) // 150)]:
                    h = A.find_nearest(V[i])
                    if h[0] is not None: mini = min(mini, h[3])
            if mini > .03 * IN: flot.append((H(sum((V[i] for i in pts), Vector()) / len(pts)), len(ts), "jour %.3f in" % (mini / IN) if mini < 1e8 else "rien autour"))
    p(n, "composantes", len(C), "ouvertes", nb_ouv, "retournees", nb_neg, neg[:4], "flottantes", len(flot), flot[:8])
# collisions des pieces mobiles
p("== croisements de triangles a k (paires ; centre x,y,s des triangles de la piece mobile)")
MOB = [n for n in W if base(n).startswith(("TIGE_", "TIRANT_", "PALETTE", "FERRURE_TIRANT", "PORTE_", "VIS_PORTE"))]
def cote(n): o = bpy.data.objects[n]; return o.parent.name if o.parent else "-"
for k in (0, .02, .05, .1, .25, .5, .75, .9, .95, 1.0):
    etat(k); W2 = {n: monde(bpy.data.objects[n]) for n in W}
    A2 = {n: BVHTree.FromPolygons(*W2[n]) for n in W2}
    B2 = {n: ([min(v[i] for v in V) for i in range(3)], [max(v[i] for v in V) for i in range(3)]) for n, (V, T) in W2.items()}
    p("-- k =", k)
    for a in MOB:
        for b in W2:
            if a == b or cote(a) == cote(b) and cote(a) != "-": continue
            if b in MOB and b < a: continue
            if any(B2[a][0][i] > B2[b][1][i] or B2[b][0][i] > B2[a][1][i] for i in range(3)): continue
            P = A2[a].overlap(A2[b])
            if len(P) < 3: continue
            V, T = W2[a]; c = [(V[T[i][0]] + V[T[i][1]] + V[T[i][2]]) / 3 for i, _ in P]; h = [H(v) for v in c]
            p("  ", a, "x", b, len(P), "de", [min(q[i] for q in h) for i in range(3)], "a", [max(q[i] for q in h) for i in range(3)])
    for n in ("AXE_PORTE_G", "AXE_TIRANT_G", "AXE_TIGE_G"):
        o = bpy.data.objects.get(n)
        if o: p("  ", n, H(o.matrix_world.translation))
open(S, "w", encoding="utf8").write("\n".join(L) + "\n"); print("ecrit", S, len(L))
