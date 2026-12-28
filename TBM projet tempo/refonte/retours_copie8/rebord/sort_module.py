# sort les triangles des pieces du haut de la porte, tels que Blender les a alleges
import bpy, sys, numpy as np
a = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=a[0]); P, N, O, T, no, mt = [], [], [], [], [], []
for o in bpy.data.objects:
    if o.type != "MESH" or not any(s in o.name for s in ("GARNITURE_HAUT", "PLACARD", "JOINT_GLACE", "GARNITURE_BAS", "ACCOUDOIR", "MONTANT_G")): continue
    m = o.data; m.calc_loop_triangles(); M = np.array(o.matrix_world); v = np.array([x.co for x in m.vertices]); v = v @ M[:3, :3].T + M[:3, 3]; t = np.array([x.vertices for x in m.loop_triangles]); n = np.array([[s[:] for s in x.split_normals] for x in m.loop_triangles])
    vb = lambda x: np.stack([x[..., 0], x[..., 2], -x[..., 1]], -1); P.append(vb(v[t])); N.append(vb(n)); O.append(np.full(len(t), len(no))); no.append(o.name); w = np.array([x.material_index for x in m.loop_triangles]); nm = [s.material.name if s.material else "?" for s in o.material_slots] or ["?"]; k = [mt.index(x) if x in mt else (mt.append(x), len(mt) - 1)[1] for x in nm]; T.append(np.array(k)[np.minimum(w, len(k) - 1)]); print("PIECE", o.name, len(t))
np.savez(a[1], P=np.concatenate(P), N=np.concatenate(N), O=np.concatenate(O), T=np.concatenate(T), noms=np.array(no), mats=np.array(mt)); print("echelle", np.concatenate(P).reshape(-1, 3).min(0), np.concatenate(P).reshape(-1, 3).max(0), mt)
