from lignes import *
np.set_printoptions(precision=2, suppress=True, linewidth=170)
f = lambda L, k=4, x0=3240, y0=1230: [(x0 + x / k, y0 + y / k) for x, y in L]
BAS = f([(830, 285), (870, 245), (920, 205), (985, 175), (1050, 160), (1130, 143)]); HAUT = f([(760, 305), (800, 235), (850, 190), (900, 165), (960, 140), (1020, 128)])
DEC = {"hegm": np.array([0, .02, -.47]), "n694": np.array([0, .21, -.45]), "a980": np.array([0, .21, -.45])}
def peau(k, p, dec, h=0.0, t=None):
    r = rayon(CA[k], p)[0]; o = CA[k]["pos"] + dec; d = 178 - o[0]; t0 = d / r[0]; t = np.linspace(t0 * .90, t0 * 1.10, 4001); P = o + t[:, None] * r; y = G.y_haut(np.where(P[:, 0] > 0, P[:, 0], -P[:, 0]), P[:, 2]) + h; q = P[:, 1] - y; i = np.nonzero((q[:-1] > 0) & (q[1:] <= 0))[0]
    if not len(i): return np.full(3, np.nan)
    i = i[0]; w = q[i] / (q[i] - q[i + 1]); return P[i] + w * (P[i + 1] - P[i])
for nom, L, h in (("contact", BAS, 0), ("arete haute (.12 au-dessus)", HAUT, .12)):
    for dn, dec in (("camera decalee", DEC["hegm"]), ("camera d'origine", 0 * DEC["hegm"])):
        q = np.array([peau("hegm", p, dec, h) for p in L]); print("hegm", nom, dn, " ".join("%.2f@%.2f" % (x - 178, a) for x, y, a in q))
# n694 : contour exterieur de la langue (z_n694 : k 2.3, fenetre 640,130 dans le rendu a 3 px/px) ; a980 : bord interieur (k 2.4, 500,170, 4 px/px)
N = [(2680 + (640 + x / 2.3) / 3, 1890 + (130 + y / 2.3) / 3) for x, y in [(655, 350), (680, 300), (705, 250), (725, 215), (760, 185), (800, 155), (840, 128)]]
A = [(3140 + (500 + x / 2.4) / 4, 640 + (170 + y / 2.4) / 4) for x, y in [(380, 345), (340, 300), (290, 260), (240, 230), (180, 205), (120, 195), (65, 187)]]
q = np.array([peau("n694", p, DEC["n694"]) for p in N]); print("n694 ext", " ".join("%.2f@%.2f" % (x - 178, a) for x, y, a in q))
q = np.array([peau("a980", p, DEC["a980"]) for p in A]); print("a980 int", " ".join("%.2f@%.2f" % (x - 178, a) for x, y, a in q))
print("point C hegm :", pix("hegm", [2.92, 5.16, -5.65]).round(0), "photo (3349,1322)")
