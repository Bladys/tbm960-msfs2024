# sort les maillages de pieces choisies (repere H, pouces) et les matrices de leurs groupes dans plusieurs etats : <blend> <sortie.npz> pieces=A,B etats=aileron:-20/aileron:0...
import sys, os, json
CO = r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun"; sys.path[:0] = [CO, r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile"]
import chemin, famille as FA, bpy, numpy as np, mouvement as K
A = sys.argv[sys.argv.index("--") + 1:]; Q = dict(a.split("=", 1) for a in A[2:]); bpy.ops.wm.open_mainfile(filepath=A[0]); IN = .0254; R = {}; cote = Q.get("cote", "g"); noms = []
E = Q["etats"].split("/"); T = [K.etat(**K.lit(e)) for e in E]
for o in bpy.data.objects:
    if o.type != "MESH" or "os" not in o or o.get("cote", "") not in ("", cote) or not any(o.name.startswith(p) for p in Q["pieces"].split(",")): continue
    me = o.data; c = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get("co", c); B = np.array(o.matrix_world); c = c.reshape(-1, 3) @ B[:3, :3].T + B[:3, 3]; c = np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1) / IN; me.calc_loop_triangles(); t = np.zeros(len(me.loop_triangles) * 3, int); me.loop_triangles.foreach_get("vertices", t); g = o["os"] if o["os"] in K.GROUPES else FA.RACINE
    noms.append(o.name); R[o.name + "|v"] = c; R[o.name + "|t"] = t.reshape(-1, 3); R[o.name + "|m"] = np.array([m[g] for m in T])
np.savez(A[1], noms=np.array(noms), etats=np.array(E), **R); print("SORTI", noms, E); sys.stdout.flush(); os._exit(0)
