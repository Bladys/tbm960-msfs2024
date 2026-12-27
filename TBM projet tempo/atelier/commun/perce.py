# -*- coding: utf-8 -*-
"""Trous et faces a l'envers, vus par des rayons : le simulateur ne dessine que les faces AVANT. Pour chaque vue, un rayon par pixel ; compte ceux dont la premiere rencontre est une face vue de DOS (invisible en jeu : on verrait a travers).
blender -b --python perce.py -- <ensemble.blend> [vues=A,B | toutes] [etat=volet:1,train:0] [W=320] [cote=g|d] [avec=<contexte.blend> : l'avion, comme cache] [centre=x,y,a dir=dx,dy,da large=.. nom=..] [seuil=6 pixels]
Une piece qui sort ici est une coque ouverte montee a l'envers, ou une nappe sans dos vue de l'arriere : retourner ses faces, ou lui donner un dos."""
import sys, os, collections
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import chemin, famille as FA, file_attente
import bpy, numpy as np, mouvement as K
from mathutils import Vector
from mathutils.bvhtree import BVHTree
A = sys.argv[sys.argv.index("--") + 1:]; Q = dict(a.split("=", 1) for a in A[1:]); COTE = Q.get("cote", "g"); IN = .0254; et = {**FA.CLES, **dict((k, float(v)) for k, v in (z.split(":") for z in Q.get("etat", "").split(",") if z))}; M = K.etat(**et); V, F, N, k = [], [], [], 0; W = int(Q.get("W", 320)); SEUIL = int(Q.get("seuil", 6))
def ajoute(o, bouge):
    global k
    me = o.data; c = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get("co", c); B = np.array(o.matrix_world); c = c.reshape(-1, 3) @ B[:3, :3].T + B[:3, 3]; c = np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1) / IN
    if bouge:
        s = o["os"]
        if s in K.CHAINES: c = K.deforme(s, et[K.CHAINES[s]["cle"]], c, M)
        elif s in M: m = np.asarray(M[s]); c = c @ m[:3, :3].T + m[:3, 3]
    me.calc_loop_triangles(); t = np.zeros(len(me.loop_triangles) * 3, int); me.loop_triangles.foreach_get("vertices", t); t = t.reshape(-1, 3)
    if np.linalg.det(B[:3, :3]) < 0: t = t[:, ::-1]
    V.extend(c.tolist()); F.extend((t + k).tolist()); N.extend([o.name if bouge else "(avion)"] * len(t)); k += len(c)
if "avec" in Q:
    bpy.ops.wm.open_mainfile(filepath=Q["avec"])
    for o in bpy.data.objects:
        if o.type == "MESH" and len(o.data.polygons): ajoute(o, False)
bpy.ops.wm.open_mainfile(filepath=A[0]); n = 0
for o in bpy.data.objects:
    if o.type == "MESH" and "os" in o and not o.name.startswith("ETIQUETTE_") and o.get("cote", "") in ("", COTE): ajoute(o, True); n += 1
T = BVHTree.FromPolygons(V, F, epsilon=0.0); print("pieces", n, "triangles", len(F), flush=True); L_ = []
if "centre" in Q: L_.append((Q.get("nom", "libre"), tuple(map(float, Q["centre"].split(","))), tuple(map(float, Q["dir"].split(","))), float(Q.get("large", 40)), float(Q.get("focale", 85))))
else:
    for v in (sorted(FA.VUES) if Q.get("vues", "toutes") == "toutes" else Q["vues"].split(",")): w = FA.VUES[v]; L_.append((v, w[0], w[1], w[2], w[3] if len(w) > 3 and isinstance(w[3], (int, float)) else 85))
tout = collections.Counter()
for nom, c0, d0, large, foc in L_:
    z = Vector(d0).normalized(); x = Vector((0, 1, 0)).cross(z); x = x.normalized() if x.length > 1e-4 else Vector((1, 0, 0)); y = z.cross(x); C = Vector(c0) + z * large * foc / 36; dos = collections.Counter(); ex = {}; tot = 0
    for py in range(int(W * .75)):
        for px in range(W):
            u, w = (px + .5) / W - .5, (py + .5) / W - .375; d = (x * u * 36 / foc - y * w * 36 / foc - z).normalized(); h, nn, i, _ = T.ray_cast(C, d)
            if h is None or N[i] == "(avion)": continue
            tot += 1
            if nn.dot(d) > 0: dos[N[i]] += 1; ex.setdefault(N[i], tuple(round(q, 2) for q in h))
    s = [(a, b, ex[a]) for a, b in dos.most_common() if b >= SEUIL]; tout.update({a: b for a, b, _ in s}); print("VUE %-12s %6d pixels de l'aile, %5d vus de dos%s" % (nom, tot, sum(dos.values()), " : " + " ; ".join("%s %d px en %s" % q for q in s[:14]) if s else ""), flush=True)
print("RESULTAT : %d piece(s) montrent leur dos : %s" % (len(tout), ", ".join("%s (%d)" % q for q in tout.most_common(40))))
