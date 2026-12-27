# -*- coding: utf-8 -*-
"""poses.py -- ens.blend [pas=.25] [cote=g|d] [seul=motif,...] [detail=1]
Tirs verticaux (de dessus et de dessous) sur chaque piece posee sur la peau : nombre de points ou la peau passe devant la piece, depassement maximal, garde minimale et maximale.
Tirs suivant la normale de la piece aussi (utile pres du bord d'attaque)."""
import sys, re, bpy, numpy as np
sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun")
import chemin, file_attente
from mathutils.bvhtree import BVHTree
from mathutils import Vector
A = sys.argv[sys.argv.index("--") + 1:]; K = dict(a.split("=", 1) for a in A if "=" in a); F = [a for a in A if "=" not in a][0]
PAS, COTE, IN = float(K.get("pas", .25)), K.get("cote", "g"), .0254; SEUL = K["seul"].split(",") if "seul" in K else None
bpy.ops.wm.open_mainfile(filepath=F)
PEAUX = r"^(AILE_EXTRADOS|AILE_INTRADOS|AILE_BOUDIN_[0-9G]|AILE_BA_RADAR|AILE_BA_PALETTE|AILE_PEAU_RADAR|SAUMON_PEAU|SAUMON_LIAISON|AILE_PLAQUES(_[GD])?$)"
def lit(o):
    me = o.data; c = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get("co", c); c = c.reshape(-1, 3); M = np.array(o.matrix_world); c = c @ M[:3, :3].T + M[:3, 3]; c = np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1) / IN
    me.calc_loop_triangles(); t = np.zeros(len(me.loop_triangles) * 3, int); me.loop_triangles.foreach_get("vertices", t); return c, t.reshape(-1, 3)
def cote(n): return "d" if re.search(r"_D(\.\d+)?$", n) and n not in () else "g"
O = {o.name: o for o in bpy.data.objects if o.type == "MESH"}
s = 1 if COTE == "g" else -1; G = {}
for n, o in O.items():
    if not re.match(r"^(AILE|EQ|eq|SAUMON|LAMPE|ETIQUETTE)_", n): continue
    c, t = lit(o)
    if len(t) == 0: continue
    if o.get("cote", "") in ("", COTE): G[n] = (c, t)
print("objets du cote", COTE, ":", len(G))
P = [n for n in G if re.match(PEAUX, n)]; print("peaux :", " ".join(sorted(P)))
def arbre(L):
    V, T, k = [], [], 0
    for n in L: c, t = G[n]; V.append(c); T.append(t + k); k += len(c)
    V, T = np.concatenate(V), np.concatenate(T); return BVHTree.FromPolygons(V.tolist(), T.tolist())
ARB = {}
def peau_sans(n):
    k = n if n in P else ""; 
    if k not in ARB: ARB[k] = arbre([q for q in P if q != k and not (n in ("",) )])
    return ARB[k]
R = []
for n in sorted(G):
    if n in P and not n.startswith("AILE_PLAQUES"): continue
    if SEUL and not any(re.search(m, n) for m in SEUL): continue
    c, t = G[n]; B = BVHTree.FromPolygons(c.tolist(), t.tolist()); S = peau_sans(n); lo, hi = c.min(0), c.max(0)
    q = c[t]; nv = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]); ar = np.linalg.norm(nv, axis=1) / 2
    r = {}
    for sens, y0, d in (("dessus", hi[1] + 30, (0, -1, 0)), ("dessous", lo[1] - 30, (0, 1, 0))):
        nb = cv = 0; mx = 0; gd = []; ou = None
        pas = PAS if (hi[0] - lo[0]) * (hi[2] - lo[2]) > 4 else PAS / 4
        for x in np.arange(lo[0] + pas / 2, hi[0], pas):
            for a in np.arange(lo[2] + pas / 2, hi[2], pas):
                h = B.ray_cast(Vector((x, y0, a)), Vector(d))
                if h[0] is None: continue
                k = S.ray_cast(Vector((x, y0, a)), Vector(d))
                if k[0] is None: continue
                e = (h[0][1] - k[0][1]) * (1 if sens == "dessus" else -1)          # > 0 : la piece est devant la peau
                if e < -.35: continue                                               # piece de l'autre face de l'aile
                nb += 1; gd.append(e)
                if e < 0:
                    cv += 1
                    if "liste" in K: print("  couvert", n, sens, round(float(x), 2), round(float(a), 2), round(e, 4))
                    if -e > mx: mx, ou = -e, (round(x, 2), round(a, 2))
        if nb: r[sens] = (nb, cv, mx, ou, min(gd), max(gd))
    for sens, (nb, cv, mx, ou, g0, g1) in r.items(): R.append((n, sens, nb, cv, mx, ou, g0, g1))
print("%-26s %-8s %7s %8s %9s %-18s %8s %8s" % ("piece", "tir", "points", "couverts", "max (in)", "ou (x, a)", "garde -", "garde +"))
for q in R:
    if q[3] or "detail" in K: print("%-26s %-8s %7d %8d %9.4f %-18s %8.4f %8.4f" % q[:5] + "" if False else "%-26s %-8s %7d %8d %9.4f %-18s %8.4f %8.4f" % (q[0], q[1], q[2], q[3], q[4], str(q[5]), q[6], q[7]))
print("pieces tirees", len({q[0] for q in R}), "; pieces avec au moins un point couvert", len({q[0] for q in R if q[3]}))
