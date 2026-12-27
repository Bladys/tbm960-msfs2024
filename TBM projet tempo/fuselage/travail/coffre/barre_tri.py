# barre de remorquage : recoupement LVYd / LVY1 (anneaux du bas de l'etrier, bras rouge du haut)
from camera import *
A, B = charge("LVYd_j"), charge("LVY1_j")
def croise(p, q):
    d1, d2 = A.rayon(np.array([p], float))[0], B.rayon(np.array([q], float))[0]; M = np.stack([d1, -d2], 1); t = np.linalg.lstsq(M, B.pos - A.pos, rcond=None)[0]; X, Y = A.pos + t[0] * d1, B.pos + t[1] * d2; return (X + Y) / 2, float(np.linalg.norm(X - Y))
for nom, p, q in (("anneau bas, a droite", (857, 274), (552, 225)), ("anneau bas, a gauche", (852, 274), (534, 221)), ("anneau centre", (855.5, 274), (543, 223)), ("anneau centre, bord", (855.5, 274), (552, 225)), ("rouge haut LVYd / haut du bras", (847, 224), (505, 78)), ("rouge", (847, 230), (510, 100))): X, e = croise(p, q); print("%-34s %s ecart %.2f" % (nom, np.round(X, 2), e))
P = lambda c, X: np.round(c.proj(np.array(X, float)), 1).tolist()
y, a = 4.15, -77.12
for nom, X in (("etrier : ame (x 21.5)", [(21.5, y, a), (21.5, y + 2.24, a), (21.5, y - 2.24, a), (21.5, y, a + .53), (21.5, y, a - .41)]), ("rouleau", [(23.51, y + 1.9, a), (23.51, y - 1.9, a)]), ("anneaux", [(21.85, y - 2.31, a - .42), (21.40, y - 2.35, a - .66), (21.05, y + 2.46, a - .12)])): print(nom, "LVYd", P(A, X), "LVY1", P(B, X))
