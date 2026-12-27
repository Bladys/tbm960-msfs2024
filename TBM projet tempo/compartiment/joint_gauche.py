import sys
sys.argv = [sys.argv[0]] + sys.argv[1:]
from joint_droit import *
ph, c = sys.argv[1], int(sys.argv[2]); x0, y0, w, h = map(int, sys.argv[3:7])
yn = lambda s: -5.71 - (s - 32) * .0272
sd = lambda y: 33.75 - .035 * max(0, y - 2)
L = [(ligne(sd if c < 0 else PC.sj, c, -16, 13), "#00ff00"), (ligne(69.3, c, -16, 13), "#ff0000"), (bord(yn, c, 31.5, 69.3), "#00ff00"), (bord(PC.yj, c, 25.6, 33.7 if c < 0 else 31.6), "#ff00ff")]
L += [(ligne(s, c, -3, 3, 12), "#ffff00") for s in (36, 40, 50, 60)]
calque(ph, L, (x0, y0, w, h), sys.argv[7], taille=1500, gamma=1.3, ep=2)
P = proj(ph, ligne(32.0, c, -6, 10, 3)); print(P)
