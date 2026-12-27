import sys, numpy as np
sys.path[:0] = ["C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/src/fuselage", "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/src"]; sys.dont_write_bytecode = True
import decoration as DC
H = [(63.0, 5.25), (65.27, 5.22), (66.96, 5.01), (68.32, 4.76), (69.68, 4.40), (71.9, 3.65), (73.78, 2.85), (75.83, 1.85), (78.22, .61)]
hs = [63.0, 65.27, 66.96, 68.32, 69.3, 70.5, 71.9, 73.78, 75.83, 78.22]; hy = [round(float(DC._interp(DC.DIAG_HAUT, -max(q, 63.05) - 3.85)), 2) for q in hs]; print(list(zip(hs, hy)))
S = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/src/"
def rempl(f, L):
    t = open(S + f, encoding="utf-8", newline="").read()
    for a, b in L:
        n = t.count(a)
        if n != 1: raise SystemExit("%s : %d fois : %s" % (f, n, a[:90]))
        t = t.replace(a, b)
    open(S + f, "w", encoding="utf-8", newline="").write(t); print("ecrit", f, len(L))
rempl("peindre_moteur.py", [
('''DIAG_HAUT = [(63.0, 5.25), (65.27, 5.22), (66.96, 5.01), (68.32, 4.76), (69.68, 4.40), (71.9, 3.65), (73.78, 2.85), (75.83, 1.85), (78.22, .61)]      # (s, y) : bord du haut de la trainee claire qui part de l'arriere de la porte et passe sur le fuselage ; memes points que decoration.py
DIAG_BAS = [(5.2, 62.75), (4.0, 65.15), (2.3, 67.45), (.3, 70.35), (-1.4, 73.45), (-5.4, 80.45)]''',
'''DIAG_HAUT = [%s]      # (s, y) : bord du haut de la trainee claire qui part de l'arriere de la porte et passe sur le fuselage ; courbe lissee de decoration.py, pour se raccorder au joint (s 69,3)
DIAG_BAS = [(5.2, 62.75), (1.14, 69.30), (.0, 71.15), (-1.4, 73.47), (-3.0, 76.18), (-5.4, 80.33)]      # (y, s) : bord du bas, tout droit de la pointe au joint [P], puis la courbe lissee de decoration.py''' % ", ".join("(%g, %.2f)" % q for q in zip(hs, hy))),
('''    """Couverture du 960, cale sur la photo du cote gauche [P] ; cote droit par symetrie [E] : meme place, toujours lisible."""''',
'''    """Couverture du 960, cale sur les photos de chaque cote [P] : a droite, il est 2 in plus en arriere que par symetrie et presque horizontal, a 0,3 in de la bande rouge."""'''),
('''ds = np.where(x > 0, s - 51.72, 60.90 - s); pente = np.where(x > 0, .080, -.080); v = y - np.where(x > 0, 2.286, 3.568) - pente * ds;''',
'''ds = np.where(x > 0, s - 51.72, 62.90 - s); pente = np.where(x > 0, .080, -.040); v = y - np.where(x > 0, 2.286, 2.98) - pente * ds;'''),
('''bord = cov(np.minimum(np.minimum(ba, .30 - ba), -coin + .1)) * (s > 43.0)''',
'''bord = cov(np.minimum(np.minimum(ba, .30 - ba), (s - 44.1) * .95))      # filet gris du bas : il commence a la pointe du rouge (s 44,1), rien devant [P]'''),
])
