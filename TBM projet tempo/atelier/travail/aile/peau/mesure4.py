import sys, os; sys.dont_write_bytecode = True
CO = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun"; sys.path.insert(0, CO)
import chemin, famille as FA, bpy, numpy as np, mouvement as K, cotes_aile as G, pieces_aile_peau as P
np.set_printoptions(suppress=True, precision=3, linewidth=180)
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); IN = .0254
def V_(n):
    o = bpy.data.objects[n]; me = o.data; c = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get("co", c); B = np.array(o.matrix_world); c = c.reshape(-1, 3) @ B[:3, :3].T + B[:3, 3]; return o["os"], np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1) / IN
D = np.load(A[1]); q = D["E_volet"].reshape(-1, 3); k = (q[:, 2] > -164.3) & (q[:, 2] < -162.9) & (q[:, 1] < -3) & (q[:, 1] > -4.3); print("verin E dans le plan de la nervure E : centre", (q[k].min(0) + q[k].max(0)) / 2, "etendue", q[k].max(0) - q[k].min(0))
q = D["E_volet"].reshape(-1, 3); k = (q[:, 2] > -165.7) & (q[:, 2] < -164.3) & (q[:, 1] < -3.6); print("bielle E : centre", (q[k].min(0) + q[k].max(0)) / 2, "etendue", q[k].max(0) - q[k].min(0), "passe_bielle", P.passe_bielle(P.LOG_E))
q = D["I_volet"].reshape(-1, 3); k = (q[:, 2] > -173.3) & (q[:, 1] < -21) & (q[:, 1] > -23.4); print("bielle I : centre", (q[k].min(0) + q[k].max(0)) / 2, "etendue", q[k].max(0) - q[k].min(0), "passe_bielle", P.passe_bielle(P.LOG_I))
print("pivot E", G.pivot(G.RAIL_E), "ecrou", G.ecrou(G.RAIL_E, 0), "pivot I", G.pivot(G.RAIL_I))
for n in ("COMMANDE_FOND", "SPOILER_PLAQUE", "COMMANDE_BIELLETTE_S", "SPOILER_FERRURE", "SPOILER_APPUI"):
    V = V_(n)[1]; print(n, V.min(0), V.max(0))
# pieces voisines sous la peau d'intrados, tous etats
E = [dict(volet=v) for v in (0, .1, .2, .294, .5, .8, 1.0)]
for n in [o.name for o in bpy.data.objects if o.type == "MESH" and (o.name.startswith("MVOLET") or o.name.startswith("PUITS") or o.name.startswith("PORTE_SUPPORT"))]:
    os_, V = V_(n); w = None
    if "CARENAGE" in n or "PLATINE" in n: continue
    for e in E if n.startswith("MVOLET") else [{}]:
        M = K.etat(**e)[os_]; W = V @ M[:3, :3].T + M[:3, 3]; k = (W[:, 2] > G.LEVRE_B(W[:, 0]) + .05) & (W[:, 0] > 30.2) & (W[:, 0] < 228)
        if not k.any(): continue
        d = G.y_bas(W[k, 0], W[k, 2]) - W[k, 1]; i = int(np.argmax(d))
        if d[i] > .01 and (w is None or d[i] > w[0]): w = (d[i], W[k][i], e, int((d > .01).sum()))
    if w: print("SOUS LA PEAU %-26s %.3f in a %s %s (%d sommets)" % (n, w[0], w[1], w[2], w[3]))
