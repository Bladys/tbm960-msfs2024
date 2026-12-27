# Normales de chaque coin autour des sommets donnes : sommets.py <blend> <objet> 262,268
import sys; sys.dont_write_bytecode = True; A = sys.argv[sys.argv.index("--") + 1:]
import bpy, numpy as np
bpy.ops.wm.open_mainfile(filepath=A[0]); m = bpy.data.objects[A[1]].data; m.calc_loop_triangles(); import bmesh; b = bmesh.new(); b.from_mesh(m); T_ = m.loops; tri = all(len(f.vertices) < 5 for f in m.polygons); uv = m.uv_layers.active.data; (m.calc_tangents() if tri else None)
for v in map(int, A[2].split(",")):
    print("sommet", v, np.round(np.array(m.vertices[v].co) / .0254, 3).tolist())
    for f in m.polygons:
        for l in f.loop_indices:
            L = m.loops[l]
            if L.vertex_index == v: print("   face %4d lisse %d uv (%.4f %.4f) n %s t %s s %d nf %s" % (f.index, f.use_smooth, *uv[l].uv, np.round(L.normal, 3).tolist(), np.round(L.tangent, 3).tolist(), L.bitangent_sign, np.round(f.normal, 3).tolist()))
