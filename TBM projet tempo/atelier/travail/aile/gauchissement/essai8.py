import sys; sys.path[:0] = [r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun", r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile"]
import bpy, numpy as np, math, cotes_aile as G, mouv_aile_gauchissement as K, pieces_aile_gauchissement as P, mouvement as MV
np.set_printoptions(precision=3, suppress=True); MM = P.MM
for i in (0, 1):
    B, U = K.BOULONS[i], K.GUIDES[i]; print("tige", i + 1, "boulon", B, "guide", U, "longueur", np.linalg.norm(U - B))
    for v in (-14, -7, 0, 7, 14):
        E = MV.etat(tab=v); TB = E["TAB"]; TT = E["TAB_TIGE_%d" % (i + 1)]; b = G.applique(TB, B); u = G.applique(TT, U); d = (u - b) / np.linalg.norm(u - b); s = []
        for a in (-177.6, -177.3, -177.0, -176.6, -176.2, -175.8, -175.4, -175.0, -174.8):
            t = (a - b[2]) / d[2]; q = b + d * t; o, n = P.sur(q[0], a); s.append("%.1f" % (float((q - o) @ n) * 25.4))
        # angle de la tige par rapport au guignol
        dl = np.linalg.inv(TB)[:3, :3] @ d; print("   tab %4d boulon a %.3f y %.3f | profondeur de l'axe sous la peau (mm) a a=-177.6,-177.3,-177,-176.6,-176.2,-175.8,-175.4,-175,-174.8 :" % (v, b[2], b[1]), " ".join(s), "| direction dans le guignol (a, y) %.3f %.3f pente %.1f deg" % (dl[2], dl[1], math.degrees(math.atan2(dl[1], dl[2]))))
x0 = 203.1
for a in (-177.709, -177.929, -178.149, -178.42, -179.1): o, n = P.sur(x0 + .39, a); print("paroi du guignol a", a, "peau y %.3f" % o[1], "n", n)
for s in (0, 1): o, n = P.sur(K.BOULONS[s][0], K.BOULONS[s][2]); print("boulon", s + 1, "profondeur sous la peau %.1f mm" % (float((K.BOULONS[s] - o) @ n) * 25.4))
# biellette du spoiler contre la ferrure a 15 deg
E = MV.etat(aileron=15); p = np.array([159.78, -4.38, -165.97]); B = E["COMMANDE_BIELLETTE"] @ K.REPERES["COMMANDE_BIELLETTE"]; print("point du choc dans le repere de la biellette (mm)", G.applique(np.linalg.inv(B), p) * 25.4, "BIELLETTE", K.BIELLETTE)
S = E["SPOILER"]; print("point du choc dans le repere de la ferrure MF (mm)", G.applique(np.linalg.inv(P.MF), G.applique(np.linalg.inv(S), p)) * 25.4, "Q_F", P.Q_F)
