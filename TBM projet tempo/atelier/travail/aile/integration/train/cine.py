import sys, numpy as np
W = r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/"; sys.dont_write_bytecode = True; sys.path[:0] = [W + "commun", W + "aile"]
import cotes_aile as G, mouv_aile_jambe as MV
np.set_printoptions(suppress=True, precision=3, linewidth=200)
A = G.applique; BF, BP = G.BIELLE_FUT0, G.BIELLE_PORTE0; BASE = MV.BASE
print("BASE", BASE, "BF local", BF - BASE, "BP local", BP - BASE, "LB", np.linalg.norm(BP - BF), "ESSIEU", G.ESSIEU, "RACCORD", G.RACCORD_FREIN, "VF", G.VERIN_FIXE, "VT0", G.VERIN_TIGE0)
E = dict(volet=0, aileron=0, tab=0, train=0, amorti=0, roue=0)
print("train | angle | bielle dans le repere jambe (direction u,h,d ; angle dans le plan uh, inclinaison en d) | bielle dans le repere porte | rotation du verin (deg)")
MV_ = None
z0 = (G.VERIN_TIGE0 - G.VERIN_FIXE) / np.linalg.norm(G.VERIN_TIGE0 - G.VERIN_FIXE)
for t in (0, .15, .2, .28, .36, .45, .55, .65, .75, .82, .88, 1):
    M = G.etat({**E, "train": t}); f, g = A(M["JAMBE"], BF), A(M["PORTE_JAMBE"], BP); d = (g - f) / np.linalg.norm(g - f)
    dj = M["JAMBE"][:3, :3].T @ d; dp = M["PORTE_JAMBE"][:3, :3].T @ d; zv = M["VERIN_CORPS"][:3, :3] @ z0
    print("%.2f %6.2f | %s  plan %7.2f  incl %6.2f | porte %s plan %7.2f incl %6.2f | verin %6.2f deg  z %s" % (t, G.angle_jambe({**E, "train": t}), dj, np.degrees(np.arctan2(dj[1], dj[0])), np.degrees(np.arcsin(dj[2])), dp, np.degrees(np.arctan2(dp[1], dp[0])), np.degrees(np.arcsin(dp[2])), np.degrees(np.arccos(np.clip(zv @ z0, -1, 1))), zv))
