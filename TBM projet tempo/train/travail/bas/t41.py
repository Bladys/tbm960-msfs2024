# contour de la poche avant du compas inferieur : contour actuel projete sur la photo de face, et points de la photo ramenes dans le plan w = donne
import sys, json, math, numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/bas/"); import t31 as T
B = T.B; V = T.Vue("a08_f"); g = "COMPAS_BAS"; L = T.LOC[g]
def px(P, w): P = np.asarray(P, float); return V.proj(g, np.column_stack([P, np.full(len(P), w)]), L)
def inv(U, w):
    P = np.zeros((len(U), 2)) + [0, 1.3]; U = np.asarray(U, float)
    for _ in range(30):
        F = px(P, w); J = np.stack([(px(P + d, w) - F) / 1e-3 for d in (np.array([1e-3, 0]), np.array([0, 1e-3]))], 2); P = P + np.einsum("nij,nj->ni", np.linalg.inv(J), U - F)
    return P
DR = [(640, 508), (680, 520), (720, 530), (745, 539), (762, 544), (780, 546), (798, 542), (812, 531), (820, 517), (821, 502), (814, 490), (800, 478), (780, 462), (760, 447)]
GA = [(318, 455), (317, 470), (320, 487), (326, 505), (335, 520), (350, 534), (366, 541), (385, 543), (400, 541), (430, 533), (460, 523), (500, 508), (540, 498), (580, 495), (620, 500)]
if __name__ == "__main__":
    for w in (.30, .42):
        print("w", w); print("  droite photo", [tuple(np.round(q, 3)) for q in inv(DR, w)]); print("  gauche photo", [tuple(np.round(q, 3)) for q in inv(GA, w)])
