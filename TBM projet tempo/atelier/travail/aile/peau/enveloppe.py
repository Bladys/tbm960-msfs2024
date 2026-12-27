"""le volet du voisin depasse-t-il la courbe commune G.logement_volet ? et saillie des pieces cachees hors de la peau"""
import sys, os; sys.dont_write_bytecode = True
CO = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun"; sys.path.insert(0, CO)
import chemin, famille as FA, bpy, numpy as np, mouvement as K, cotes_aile as G
np.set_printoptions(suppress=True, precision=2, linewidth=180)
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); IN = .0254
def H(o): me = o.data; c = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get("co", c); B = np.array(o.matrix_world); c = c.reshape(-1, 3) @ B[:3, :3].T + B[:3, 3]; return np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1) / IN
o = bpy.data.objects["VOLET_CORPS"]; V = H(o)
print("VOLET_CORPS x", V[:, 0].min(), V[:, 0].max())
for x0, x1 in ((34.4, 36.5), (36.5, 42), (42, 60), (60, 100), (100, 140), (140, 180), (180, 197)):
    w = []
    for e in (0, .02, .1, .2, .294, .45, .6, .8, 1.0):
        M = K.etat(volet=e)[o["os"]]; W = V @ M[:3, :3].T + M[:3, 3]; g = (W[:, 0] >= x0) & (W[:, 0] < x1); W = W[g]; m = -9; q = None
        for p in W[:: max(1, len(W) // 1200)]:
            L = G.logement_volet(float(np.clip(p[0], 30, 202)), 97)[::-1]
            if p[2] < L[:, 0].min() or p[2] > L[:, 0].max(): 
                if p[2] > L[:, 0].max(): d = np.hypot(L[:, 0] - p[2], L[:, 1] - p[1]).min(); 
                else: continue
            else: d = p[1] - np.interp(p[2], L[:, 0], L[:, 1])
            if d > m: m, q = d, p
        w.append(m)
    print("x %.1f..%.1f  depassement (in) au-dessus de la courbe, par etat :" % (x0, x1), np.array(w))
print("FERRURES_LOGEMENT", G.FERRURES_LOGEMENT, "spoiler", G.ouverture_spoiler())
for n in ("MVOLET_FERRURES", "MVOLET_BIELLE_4", "MVOLET_CHAPES", "MVOLET_VERIN_E", "MVOLET_CORPS_E", "PORTE_SUPPORT_AV", "PORTE_SUPPORT_AR", "PUITS_POCHE", "PUITS_TRANCHEE", "PUITS_NERVURES", "MVOLET_RAIL_I", "EQ_PITOT_MAT", "COMMANDE_TAMBOUR_EXT"):
    o = bpy.data.objects.get(n)
    if o is None: print(n, "absent"); continue
    V = H(o); am, an = G.a_ba(V[:, 0]), G.a_bf(V[:, 0]); g = (V[:, 2] < am - .1) & (V[:, 2] > an + .1) & (V[:, 0] > 29.7) & (V[:, 0] < 238); W = V[g]
    if not len(W): print(n, "hors"); continue
    d = G.y_bas(W[:, 0], W[:, 2]) - W[:, 1]; h = W[:, 1] - G.y_haut(W[:, 0], W[:, 2]); i, j = int(d.argmax()), int(h.argmax()); print(n, "saillie sous l'intrados %.2f en" % d[i], W[i], "| au-dessus de l'extrados %.2f en" % h[j], W[j])
