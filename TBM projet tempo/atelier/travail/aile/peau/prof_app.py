"""profondeur de la charniere simple du spoiler sous le panneau SANS poche, par tranche de g et par etat"""
import sys, os; sys.dont_write_bytecode = True
CO = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun"; sys.path.insert(0, CO)
import chemin, famille as FA, bpy, numpy as np, mouvement as K, cotes_aile as G, pieces_aile_peau as P
np.set_printoptions(suppress=True, precision=2, linewidth=180); A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); IN = .0254; B = {}
for o in bpy.data.objects:
    if o.type != "MESH" or not o.name.startswith("SPOILER") or "os" not in o: continue
    me = o.data; c = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get("co", c); m = np.array(o.matrix_world); c = c.reshape(-1, 3) @ m[:3, :3].T + m[:3, 3]; V = np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1) / IN; e = np.zeros(len(me.edges) * 2, int); me.edges.foreach_get("vertices", e); e = e.reshape(-1, 2); V = np.concatenate([V] + [V[e[:, 0]] * (1 - k) + V[e[:, 1]] * k for k in (.2, .4, .6, .8)]); V = V[(V[:, 0] > 184.5) & (V[:, 0] < 188)]
    if not len(V): continue
    for a in np.linspace(-20, 15, 15):
        M = K.etat(aileron=a)[o["os"]]; W = V @ M[:3, :3].T + M[:3, 3]; d = G.y_haut(W[:, 0], W[:, 2]) - W[:, 1]; a0, a1 = G.LEVRE(W[:, 0]), G.LEVRE_B(W[:, 0]); g = (W[:, 2] - a0) / (a1 - a0); ok = (g > .6) & (g < 1.7); pan = P.profondeur(W[:, 0], np.minimum(g, 1.6), 1.0); ex = d - pan
        for k in np.nonzero(ok & (ex > -.05))[0]:
            c = round(float(g[k]) * 20) / 20; v = (float(ex[k]), o.name, round(float(W[k, 0]), 2), round(float(W[k, 2]), 2), round(float(d[k]), 2), a)
            if c not in B or v > B[c]: B[c] = v
for g in sorted(B): print("g %.2f  exces %.2f  %s" % (g, B[g][0], B[g][1:]))
