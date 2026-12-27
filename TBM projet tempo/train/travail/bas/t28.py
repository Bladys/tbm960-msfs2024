import sys; sys.argv = ["x"]; exec(open("C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/bas/t27.py", encoding="utf-8").read().split("P = [(242")[0])
g = lambda s: -(-.88 + (-.88 + 1.885) / 2.95 * (s - 4.42))
print("oreille (482,436)", rayon("COMPAS_HAUT", 482, 436, 1.9, MH))
for nom, L in (("bord bas", [(160, 438), (200, 436), (240, 433), (300, 431), (340, 427), (380, 420)]), ("ligne", [(160, 418), (200, 415), (240, 412), (300, 407), (340, 404), (400, 398)])):
    for p in L:
        x = 1.2
        for _ in range(8): q = rayon("COMPAS_HAUT", *p, x, MH); x = np.clip(g(q[1]) + .02, .6, 1.95)
        print(nom, p, "x %.2f s %.2f w %.3f" % tuple(q))
for c in (-5, -.28, 0, 2.3):
    E = K.etat(1.0, c, 0, 0); A = np.linalg.inv(E["TOURNANT"] @ K.T2H); a = np.linalg.inv(E["COULISSANT"] @ K.T2H); d = (A @ E["COMPAS_HAUT"] @ K.T2H)[:3, :3] @ MH[:3, 1]; e = (a @ E["COMPAS_BAS"] @ K.T2H)[:3, :3] @ MB[:3, 1]; print("comp %+.2f" % c, "branche haute %.2f deg, basse %.2f deg (au-dessus de l'horizontale T)" % (np.degrees(np.arctan2(d[1], d[2])), np.degrees(np.arctan2(e[1], e[2]))))
