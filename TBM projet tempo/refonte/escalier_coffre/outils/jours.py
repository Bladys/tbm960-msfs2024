"""Voit-on au travers ? Le jeu ne montre que l'endroit des faces : rayons tires de dehors par une ouverture, trappe retiree ; chaque rayon traverse les envers et doit s'arreter sur un endroit DANS le compartiment.
bl jours.py -- <avion.blend> cadre=xmin,xmax,ymin,ymax,amin,amax (pouces : plan d'entree) dedans=xmin,xmax,ymin,ymax,amin,amax sans=SOUTE_PORTE,... [avec=fichier.blend|...]"""
import sys, bpy, numpy as np, collections
from mathutils import Vector
from mathutils.bvhtree import BVHTree
A = sys.argv[sys.argv.index("--") + 1:]; O = dict(a.split("=", 1) for a in A[1:]); IN = .0254; bpy.ops.wm.open_mainfile(filepath=A[0])
for f in O.get("avec", "").split("|"):
    if f:
        with bpy.data.libraries.load(f, link=False) as (s, d): d.objects = s.objects
        [bpy.context.scene.collection.objects.link(o) for o in d.objects if o is not None and o.name not in bpy.context.scene.collection.objects]
bpy.context.view_layer.update(); sans = tuple(O["sans"].split(",")); V, F, N, k = [], [], [], 0
for o in bpy.context.scene.objects:
    if o.type != "MESH" or o.name.startswith(sans) or o.get("atlas") in ("U", "E") or "COL" == o.name[-3:]: continue
    m = o.data; mw = o.matrix_world; V += [mw @ v.co for v in m.vertices]; F += [[i + k for i in p.vertices] for p in m.polygons]; N += [o.name] * len(m.polygons); k += len(m.vertices)
T = BVHTree.FromPolygons(V, F); c = [float(x) for x in O["cadre"].split(",")]; d = [float(x) for x in O["dedans"].split(",")]; B = lambda p: Vector((p[0], -p[2], p[1])) * IN; H = lambda q: (q[0] / IN, q[2] / IN, -q[1] / IN)
g = np.random.default_rng(1); R = collections.Counter(); D = collections.defaultdict(list); n = int(O.get("rayons", 200000)); ok = 0
s = 1 if c[0] > 0 else -1
for _ in range(n):
    e = [g.uniform(c[2 * i], c[2 * i + 1]) for i in range(3)]; az, el = g.uniform(-1.2, 1.2), g.uniform(-.9, .9); u = B((-s * np.cos(az) * np.cos(el), np.sin(el), np.sin(az) * np.cos(el))).normalized(); p = B(e); env = []
    for _k in range(60):
        h, nn, i, t = T.ray_cast(p, u)
        if h is None: q = "RIEN"; break
        if nn.dot(u) < 0: q = N[i]; break
        env.append(N[i]); p = h + u * 2e-5
    x = H(h) if h is not None else (1e9,) * 3
    if h is not None and all(d[2 * i_] <= x[i_] <= d[2 * i_ + 1] for i_ in range(3)): ok += 1
    else: R[(q, env[0] if env else "-")] += 1; D[(q, env[0] if env else "-")].append(e + list(np.round(H(p), 1)))
print("JOURS rayons", n, "arretes dedans", ok)
for (q, f), z in R.most_common(25): print("JOURS %6d  vu %-28s premier envers traverse %-28s  p. ex. entree %s sortie %s" % (z, q, f, np.round(D[(q, f)][0][:3], 1), D[(q, f)][0][3:]))
