import sys; sys.path[:0] = [r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun", r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile"]
import bpy, numpy as np, math, chemin, cotes_aile as G, mouv_aile_gauchissement as K, pieces_aile_gauchissement as P, mouvement as MV
np.set_printoptions(precision=3, suppress=True); MM = 1 / 25.4
def dist_seg(p, A, B): d = B - A; t = np.clip(((p - A) * d).sum(-1) / np.maximum((d * d).sum(-1), 1e-12), 0, 1); return np.hypot(*(p - A - t[..., None] * d).T)
print("jeu minimal (mm) aileron / levre d'extrados, par angle ; levre = coin bas et chant, epaisseur 3 mm")
for x in (201.5, 210, 220, 230, 238.5):
    S = P.f_droite(x); O = G.axe_aileron(x); al = float(G.AILERON_H(x)); L = np.array([(al, float(G.y_haut(x, al)) - .118), (al, float(G.y_haut(x, al))), (al + .15, float(G.y_haut(x, al + .15)) - .118)]); r = []
    for v in (-20, -10, -3, 0, 2, 3, 4, 5, 6, 7, 8, 10, 12, 15):
        t = G.tourne_aileron(v); W = G.applique(t, np.stack([np.full(len(S), x), S[:, 1], S[:, 0]], 1))[:, [2, 1]]; A, B = W, np.roll(W, -1, 0); m = min(float(dist_seg(q[None].repeat(len(A), 0), A, B).min()) for q in L)
        dedans = [sum(((a[1] > q[1]) != (b[1] > q[1])) and (q[0] < (b[0] - a[0]) * (q[1] - a[1]) / (b[1] - a[1]) + a[0]) for a, b in zip(A, B)) % 2 for q in L]; r.append("%g:%.1f%s" % (v, m * 25.4, "!" if any(dedans) else ""))
    print("  x", x, " ".join(r))
print("compensateur / aileron, jeu minimal (mm) et nombre de sommets dedans, tab de -14 a 14")
def dedans(q, P_): A, B = P_, np.roll(P_, -1, 0); return sum(((a[1] > q[1]) != (b[1] > q[1])) and (q[0] < (b[0] - a[0]) * (q[1] - a[1]) / (b[1] - a[1]) + a[0]) for a, b in zip(A, B)) % 2
for x in (201.5, 212, 224, 232, 239):
    S, T = P.f_gauche(x), P.f_tab(x); r = []
    for v in (-14, -10, -5, 0, 5, 10, 14):
        W = G.applique(G.matrice(G.TAB_I, G.TAB_E, v), np.stack([np.full(len(T), x), T[:, 1], T[:, 0]], 1))[:, [2, 1]]; r.append("%g:%d+%d" % (v, sum(dedans(q, S) for q in W), sum(dedans(q, W) for q in S)))
    print("  x", x, "axe tab", G.axe_tab(x), " ".join(r)); print("     fin aileron", S[-5:].round(3).tolist(), S[:2].round(3).tolist(), "| tab", T[3:7].round(3).tolist())
print("TAB_B(203.12)", float(G.TAB_B(203.12)), "TAB_H", float(G.TAB_H(203.12)), "bf", float(G.a_bf(203.12)), "goutte", P.GOUTTE)
bpy.ops.wm.open_mainfile(filepath=r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/travail/aile/gauchissement/voisins.blend")
def co(n): o = bpy.data.objects[n]; c = np.zeros(len(o.data.vertices) * 3); o.data.vertices.foreach_get("co", c); B = np.array(o.matrix_world); c = c.reshape(-1, 3) @ B[:3, :3].T + B[:3, 3]; return np.stack([c[:, 0], c[:, 2], -c[:, 1]], 1) / .0254
for n in ("AILE_PAROI_E", "AILE_NERVURE_E"): t = G.RAIL_E.sht(co(n)); print(n, "t de %.1f a %.1f" % (t[:, 2].min(), t[:, 2].max()), "s %.0f..%.0f h %.0f..%.0f" % (t[:, 0].min(), t[:, 0].max(), t[:, 1].min(), t[:, 1].max()))
c = co("MVOLET_CHAPES"); m = (c[:, 0] > 190); c = c[m]; q = K.vers_cmd(c); print("MVOLET_CHAPES pres du rail E : %d sommets" % len(c), "x %.2f..%.2f" % (c[:, 0].min(), c[:, 0].max())); 
for v0 in range(-100, 70, 10):
    k = (q[:, 1] >= v0) & (q[:, 1] < v0 + 10)
    if k.any(): print("   v %d..%d : u %.0f..%.0f z %.0f..%.0f (%d)" % (v0, v0 + 10, q[k, 0].min(), q[k, 0].max(), q[k, 2].min(), q[k, 2].max(), k.sum()))
for u in (59, 76, 90, 107.6):
    for z in (58, 66):
        Q = K.cmd(u, 50.0, z); print("u", u, "z", z, "dessous de peau a v = %.1f" % (50 + (float(G.y_haut(Q[0], Q[2])) - .116 - Q[1]) * 25.4 / .994), end=" ; ")
print()
