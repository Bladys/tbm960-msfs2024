import sys, numpy as np
sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/bas/"); import m1
f = lambda n, U, W: [print(n, "w", w, [tuple(float(round(q, 3)) for q in p) for p in m1.inv(U, w)]) for w in W]
f("coin", [(411, 680), (413, 695), (418, 712), (421, 712), (426, 700), (430, 690), (430, 680)], (.35, .42, .50))
f("goutte", [(519, 680), (521, 690), (523, 700), (527, 706), (531, 700), (534, 690), (535, 680)], (.25, .35, .45))
print("bord du bas de l'oeil bas dans le plan w .4 (rendu, s = L - .55, x = -.12 / -.035 / -.645)", m1.px([(-.12, m1.LB - .55), (-.035, m1.LB - .55), (-.645, m1.LB - .55)], .40).round(1).tolist())
