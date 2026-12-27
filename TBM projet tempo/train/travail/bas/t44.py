import sys, numpy as np
sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/bas/"); from t41 import *
D = [(700, 538), (710, 542), (720, 546.5), (730, 552), (740, 557.5), (749, 562.5), (755, 566), (760, 570), (765, 578), (768, 590), (769, 600)]; G = [(450, 536), (440, 541), (430, 547), (420, 555), (409, 561), (400, 570), (395, 576), (390, 590), (388, 600)]
for w in (.34, .38, .42):
    print("w", w); print("  droite", [tuple(float(k) for k in np.round(q, 3)) for q in inv(D, w)]); print("  gauche", [tuple(float(k) for k in np.round(q, 3)) for q in inv(G, w)])
