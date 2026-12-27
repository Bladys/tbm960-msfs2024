# mailles du fut, du collier et du joint dans le repere T, et champ du corps pres du bloc noir
import sys, os, bpy, numpy as np
A = sys.argv[sys.argv.index("--") + 1:]; blend, src, out = A[:3]
sys.dont_write_bytecode = True; sys.path.insert(0, src)
bpy.ops.wm.open_mainfile(filepath=blend)
import cotes_train as K
IN = .0254
S = {}
for n in ("CORPS_FUT", "BAS_COLLIER", "CORPS_JOINT_JUPE", "CORPS_BAGUE_BRONZE", "BAS_TUBE_TOURNANT", "BAS_INDEX"):
    o = bpy.data.objects.get(n)
    if not o: print("absent", n); continue
    me = o.data; v = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", v); v = np.c_[v.reshape(-1, 3), np.ones(len(me.vertices))] @ np.array(o.matrix_world).T; v = v[:, :3] / IN; h = np.c_[v[:, 0], v[:, 2], -v[:, 1], np.ones(len(v))] @ np.asarray(K.H2T).T
    me.calc_loop_triangles(); t = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get("vertices", t); S[n + "_v"], S[n + "_f"] = h[:, :3], t.reshape(-1, 3); print("MAILLE", n, len(v), len(t) // 3)
import pieces_train_corps as C, fonte as fd
f = C.champ_corps(); r = np.arange(2.10, 2.70, .02); a = np.radians(np.arange(84, 160, 1.0)); y = np.arange(14.44, 15.10, .02); R, G, Y = np.meshgrid(r, a, y, indexing="ij"); P = np.stack([R * np.sin(G), Y, R * np.cos(G)], -1); S["champ"] = fd._par_paquets(f, P.reshape(-1, 3)).reshape(R.shape); S["r"], S["a"], S["y"] = r, a, y
np.savez_compressed(out, **S); print("DIAG ecrit")
