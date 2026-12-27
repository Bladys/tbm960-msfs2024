# lecture seule : liste des pieces, boites, triangles, angles entre faces voisines, bords ouverts, etirement UV
import bpy, sys, math, collections
from mathutils import Vector
F = sys.argv[sys.argv.index("--") + 1]; bpy.ops.wm.open_mainfile(filepath=F); IN = .0254
H = lambda p: (p.x / IN, p.z / IN, -p.y / IN)
rows = []
for o in sorted(bpy.data.objects, key=lambda o: o.name):
    if o.type != "MESH": continue
    me = o.data; M = o.matrix_world
    P = [H(M @ v.co) for v in me.vertices]
    if not P: continue
    lo = [min(p[i] for p in P) for i in range(3)]; hi = [max(p[i] for p in P) for i in range(3)]
    me.calc_loop_triangles(); nt = len(me.loop_triangles)
    # soude les sommets proches pour juger bords et angles
    key = {}; vmap = []
    for v in me.vertices:
        k = tuple(round(c / 5e-6) for c in v.co); vmap.append(key.setdefault(k, len(key)))
    E = collections.defaultdict(list)
    for f in me.polygons:
        vs = [vmap[i] for i in f.vertices]
        for a, b in zip(vs, vs[1:] + vs[:1]):
            if a != b: E[(min(a, b), max(a, b))].append(f.index)
    bords = sum(1 for e, fs in E.items() if len(fs) == 1)
    multi = sum(1 for e, fs in E.items() if len(fs) > 2)
    ang = []
    for e, fs in E.items():
        if len(fs) == 2:
            a = me.polygons[fs[0]].normal.angle(me.polygons[fs[1]].normal, 0); ang.append(math.degrees(a))
    doux = sorted(a for a in ang if 2 < a < 30)
    p95 = doux[int(.95 * (len(doux) - 1))] if doux else 0
    nb6 = sum(1 for a in ang if 6.5 < a < 30)
    mat = me.materials[0].name if me.materials and me.materials[0] else "-"
    rows.append((o.name, o.get("module", "-"), nt, len(me.vertices), bords, multi, round(p95, 1), nb6, len(ang), mat, [round(v, 1) for v in lo], [round(v, 1) for v in hi]))
for r in rows: print("P|" + "|".join(str(v) for v in r))
