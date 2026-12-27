# glace : une seule nappe ? normales lissees et sortantes ? feux sous la glace ? bord du cadre et levre du compartiment jointifs ?
import sys, os, json
sys.path[:0] = ["C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun", "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile"]
import bpy, bmesh, numpy as np; from mathutils import Vector; from mathutils.bvhtree import BVHTree
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); IN = .0254; COTE = A[1] if len(A) > 1 else "g"
H = lambda v: np.array([v[0], v[2], -v[1]]) / IN
def objets(p): return [o for o in bpy.data.objects if o.type == "MESH" and o.name.startswith(p) and o.get("cote", "") in ("", COTE)]
for nom in ("SAUMON_GLACE", "SAUMON_CADRE"):
    for o in objets(nom):
        me = o.data; b = bmesh.new(); b.from_mesh(me); reste = set(b.verts); n = 0
        while reste:
            pile = [reste.pop()]; n += 1
            while pile:
                v = pile.pop()
                for e in v.link_edges:
                    w = e.other_vert(v)
                    if w in reste: reste.discard(w); pile.append(w)
        cen = {}; doubles = 0
        for f in b.faces: k = tuple(round(x / IN, 3) for x in f.calc_center_median()); doubles += k in cen; cen[k] = 1
        dev = []; vis = collections = None
        for p in me.polygons:
            for l in p.loop_indices: dev.append(p.normal.angle(me.corner_normals[l].vector, 0))
        # continuite des normales : meme sommet, faces de la nappe (hors chant) 
        par = {}
        for p in me.polygons:
            for l in p.loop_indices: par.setdefault(me.loops[l].vertex_index, []).append(np.array(me.corner_normals[l].vector))
        saut = [max(np.degrees(np.arccos(np.clip(a @ c, -1, 1))) for a in v for c in v) for v in par.values()]
        c0 = np.mean([H(v.co) for v in me.vertices], 0); print(o.name, "materiaux", [m.name for m in me.materials], "sommets", len(me.vertices), "faces", len(me.polygons), "coques", n, "faces doubles", doubles, "ecart normale de coin / face : max %.1f deg" % np.degrees(max(dev)), "; sommets a normales differentes (plus de 1 deg) :", sum(s > 1 for s in saut), "/", len(saut)); b.free()
        # orientation : rayon depuis dehors (devant, dehors) : premiere face touchee vue de face ?
        X = np.array([H(o.matrix_world @ p.center) for p in me.polygons]); N = np.array([H(p.normal) * IN for p in me.polygons]); ax = np.array([240.5, 4.0, -141.5]); D = X - ax; D /= np.linalg.norm(D, axis=1, keepdims=True); s = (N * D).sum(1); print("   faces tournees vers l'axe de l'aile (interieur) :", int((s < -.05).sum()), "sur", len(s))
def bvh(L):
    V, F, N = [], [], []; k = 0
    for o in L:
        me = o.data; me.calc_loop_triangles(); V += [H(o.matrix_world @ v.co).tolist() for v in me.vertices]; F += [[k + i for i in t.vertices] for t in me.loop_triangles]; N += [o.name] * len(me.loop_triangles); k += len(me.vertices)
    return BVHTree.FromPolygons(V, F), N
T_, NOM = bvh([o for o in objets("SAUMON_") if not o.name.startswith("SAUMON_FEU")])
for o in objets("SAUMON_"): print("   ", o.name, len(o.data.polygons), [m.name for m in o.data.materials][:5]) if len(A) > 2 else None
print("FIN", flush=True)
