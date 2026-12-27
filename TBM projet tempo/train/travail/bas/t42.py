import sys, numpy as np
sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/bas/"); from t41 import *
ARCHE = [(-1.21, .50), (-1.17, .76), (-1.05, .965), (-.85, 1.09), (-.50, 1.215), (-.20, 1.315), (.04, 1.34), (.28, 1.315), (.60, 1.185), (.88, 1.067), (1.08, .925), (1.17, .77), (1.21, .50)]
for w in (.30, .36, .40): print("arche actuelle a w %.2f en px" % w, np.round(px(ARCHE, w), 0).astype(int).tolist())
P = [(405, 562), (420, 555), (430, 548), (440, 540), (460, 531), (480, 525), (500, 521), (520, 515), (540, 510), (560, 508), (580, 507), (600, 509), (620, 514), (640, 519), (660, 524), (680, 529), (700, 536), (720, 546), (730, 552), (740, 558), (748, 563)]
for w in (.36, .40): print("photo a w %.2f" % w, [tuple(float(k) for k in np.round(q, 3)) for q in inv(P, w)])
