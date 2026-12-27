import sys, os; sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun")
import chemin, famille as FA, file_attente
import bpy, numpy as np, mouvement as K, cotes_aile as G
from mathutils import Vector
from mathutils.bvhtree import BVHTree
A = sys.argv[sys.argv.index("--") + 1:]; IN = .0254; bpy.ops.wm.open_mainfile(filepath=A[0])
def charge(etat):
    et = {**FA.CLES, **etat}; M = K.etat(**et); T = []
    for o in bpy.data.objects:
        if o.type != "MESH" or "os" not in o or o.name.startswith("ETIQUETTE_") or o.get("cote", "") not in ("", "g"): continue
        me = o.data; c = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get("co", c); B = np.array(o.matrix_world); c = c.reshape(-1, 3) @ B[:3, :3].T + B[:3, 3]; c = np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1) / IN; s = o["os"]
        if s in K.CHAINES: c = K.deforme(s, et[K.CHAINES[s]["cle"]], c, M)
        elif s in M: m = np.asarray(M[s]); c = c @ m[:3, :3].T + m[:3, 3]
        T.append((o.name, BVHTree.FromPolygons(c.tolist(), [tuple(p.vertices) for p in me.polygons])))
    return T
def tire(T, P, d):
    d = Vector(d).normalized(); best = None
    for n, b in T:
        h = b.ray_cast(Vector(P) + d * 60, -d, 200)
        if h[0] is not None and (best is None or h[3] < best[0]): best = (h[3], n, "dos" if h[1].dot(-d) > 0 else "face", tuple(round(q, 2) for q in h[0]))
    return best
def suite(T, x, a, d, face):
    L = []; p = None
    for q in a:
        y = float((G.y_haut if face == "h" else G.y_bas)(np.array([x]), np.array([q]))[0]); b = tire(T, (x, y, q), d); k = (b[1], b[2]) if b else ("rien", "")
        if k != p: L.append([round(float(q), 3), round(float(q), 3), k, b and b[3]]); p = k
        else: L[-1][1] = round(float(q), 3)
    return L
T = charge(dict(aileron=15.0))
for x in (150.0, 155.0, 162.0, 168.0, 175.0, 190.0):
    print("spoiler leve, vue PHOTO, x", x, [l for l in suite(T, x, np.arange(-166.0, -170.5, -.02), (.35, .42, 1), "h") if l[2][1] == "dos" or l[2][0] in ("rien", "AILE_LOGEMENT", "VOLET_CORPS")])
T = charge(dict(volet=1.0))
for x in (45.0, 81.19, 120.0, 160.0):
    e = float(G.LEVRE(x)); print("volet sorti, vue de dessous, x", x, "levre", round(e, 2), suite(T, x, np.arange(e + .6, e - .1, -.01), (.05, -1, .15), "h"))
