import sys, importlib.util, numpy as np
W = r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/"; sys.dont_write_bytecode = True; sys.path[:0] = [W + "commun", W + "aile"]
import chemin, file_attente, bpy, bmesh
sp = importlib.util.spec_from_file_location("essai_puits", W + "travail/aile/puits/essai_puits.py"); m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
for f in (m.p_palier_av, m.p_palier_ar):
    o, M = f(); I = np.linalg.inv(M); b = bmesh.new(); b.from_mesh(o.data); print(o.name, "faces", len(b.faces))
    for e in b.edges:
        if len(e.link_faces) != 2: q = [np.array(v.co) / .0254 for v in e.verts]; q = [np.array([x[0], x[2], -x[1]]) for x in q]; print("  liens", len(e.link_faces), [(I @ np.r_[x, 1])[:3].round(3).tolist() for x in q])
