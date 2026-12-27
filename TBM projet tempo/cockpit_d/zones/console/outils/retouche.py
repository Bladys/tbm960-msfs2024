# -*- coding: utf-8 -*-
"""retouche.py : ouvre la forme basse livree, coupe en triangles les seules faces a plus de quatre cotes, verifie que forme, normales et coordonnees de texture n'ont pas bouge, repasse les controles et enregistre. Rien d'autre n'est touche."""
import sys, os; sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, bpy, bmesh, shutil
from construit import Z, sauve, controle, livr
B = Z + "/sortie/console_bas.blend"; shutil.copy2(B, Z + "/brouillon/console_bas_avant_retouche.blend"); bpy.ops.wm.open_mainfile(filepath=B)
def lu(m):
    """pour chaque triangle : cle (sommets) -> normales et uv de coin"""
    n = np.array([c.vector[:] for c in m.corner_normals]); u = np.array([d.uv[:] for d in m.uv_layers.active.data]); v = [l.vertex_index for l in m.loops]; D = {}
    for p in m.polygons:
        for l in p.loop_indices: D.setdefault((v[l], tuple(np.round(p.normal, 3))), []).append((n[l], u[l]))
    return D
tot = 0
for o in bpy.data.objects:
    if o.type != "MESH" or not any(len(p.vertices) > 4 for p in o.data.polygons): continue
    m = o.data; a = lu(m); aire = sum(p.area for p in m.polygons); N = [p.index for p in m.polygons if len(p.vertices) > 4]; print(o.name, len(N), "faces", [(len(m.polygons[i].vertices), m.materials[m.polygons[i].material_index].name, "%.2f mm2" % (m.polygons[i].area * 1e6)) for i in N])
    b = bmesh.new(); b.from_mesh(m); b.faces.ensure_lookup_table(); bmesh.ops.triangulate(b, faces=[b.faces[i] for i in N]); b.to_mesh(m); b.free(); m.update()
    V = [l.vertex_index for l in m.loops]; W = np.array([d.uv[:] for d in m.uv_layers.active.data]); C = np.array([x.vector[:] for x in m.corner_normals])          # normales d'origine remises telles quelles, coin par coin
    for p in m.polygons:
        for l in p.loop_indices:
            L = a.get((V[l], tuple(np.round(p.normal, 3))))
            if L: C[l] = min(L, key=lambda t: abs(W[l] - t[1]).max() * 1e3 + np.linalg.norm(C[l] - t[0]))[0]
    m.normals_split_custom_set(C.tolist()); m.update(); c = lu(m)
    en = eu = 0.
    for k, L in c.items():
        if k in a:
            for n, u in L: en = max(en, min(np.degrees(np.arccos(np.clip(n @ x, -1, 1))) for x, _ in a[k])); eu = max(eu, min(abs(u - y).max() for _, y in a[k]))
        else: print("   sans equivalent", k)
    print("   aire %.6f -> %.6f cm2 ; plus grand ecart de normale %.2f deg, de texture %.2e" % (aire * 1e4, sum(p.area for p in m.polygons) * 1e4, en, eu)); tot += len(N); assert en < 1.5 and eu < 1e-5
print("coupees", tot); sauve(B); controle.tout("console"); livr()
