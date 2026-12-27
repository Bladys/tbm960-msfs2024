"""Profondeur, sous l'extrados, des pieces du spoiler et du verin exterieur, tous etats ; a comparer au panneau du logement."""
import sys, os; sys.dont_write_bytecode = True
CO = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun"; sys.path.insert(0, CO)
import chemin, famille as FA, bpy, numpy as np, mouvement as K, cotes_aile as G, pieces_aile_peau as P
np.set_printoptions(suppress=True, precision=2, linewidth=180)
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); IN = .0254
def pts(o):      # sommets et milieux d'aretes
    me = o.data; c = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get("co", c); B = np.array(o.matrix_world); c = c.reshape(-1, 3) @ B[:3, :3].T + B[:3, 3]; V = np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1) / IN
    e = np.zeros(len(me.edges) * 2, int); me.edges.foreach_get("vertices", e); e = e.reshape(-1, 2); return np.concatenate([V, V[e].mean(1), V[e] @ [[1, 0, 0], [0, 1, 0], [0, 0, 1]] @ np.eye(3) if 0 else V[e[:, 0]] * .75 + V[e[:, 1]] * .25, V[e[:, 0]] * .25 + V[e[:, 1]] * .75])
E = [dict(aileron=a) for a in np.linspace(-20, 15, 15)]
for nom in ("SPOILER_FERRURE", "SPOILER_BOULONS", "SPOILER_APPUI", "SPOILER_PLAQUE", "COMMANDE_BIELLETTE_S", "SPOILER_RAIDISSEUR"):
    o = bpy.data.objects.get(nom)
    if o is None: print("absent", nom); continue
    V = pts(o); D = {}
    for e in E:
        M = K.etat(**e)[o["os"]]; W = V @ M[:3, :3].T + M[:3, 3]; d = G.y_haut(W[:, 0], W[:, 2]) - W[:, 1]
        a0, a1 = G.LEVRE(W[:, 0]), G.LEVRE_B(W[:, 0]); g = (W[:, 2] - a0) / (a1 - a0); pan = P.profondeur(W[:, 0], np.minimum(g, 1.6), 1.0)
        for k in range(len(W)):
            c = (round(W[k, 0] * 2) / 2, round(W[k, 2] * 2) / 2); v = (d[k] - pan[k], d[k], g[k], W[k, 0], W[k, 1], W[k, 2], e["aileron"])
            if c not in D or v[0] > D[c][0]: D[c] = v
    L = sorted(D.values(), reverse=True)[:14]; print(nom, "(depassement sous le panneau, profondeur, g, x, y, a, aileron)")
    for v in L: print("    ", np.array(v))
