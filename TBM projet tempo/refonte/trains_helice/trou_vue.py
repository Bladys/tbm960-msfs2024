"""part du triangle manquant qui laisse vraiment voir le jour, dans des vues possibles pour quelqu'un debout ou accroupi pres du train (joues, sol -1.372)"""
from pbr import *
A = dict(TRAIN_GAUCHE=dict(AMORTISSEUR_PRINCIPAL_G=1.1)); S = charge_pbr(["AILE_GAUCHE", "TRAIN_GAUCHE"], A)
P = np.array([[2.102, -.7789, -4.099], [2.1065, -.8246, -4.1832], [2.1116, -.8962, -4.0908]]); c = P.mean(0)
from PIL import Image, ImageDraw
meilleur = (0, None, None)
for nom, o in (("perpendiculaire 0,6 m", (1.50, -.83, -4.12)), ("arriere dedans 0,8 m", (1.62, -.78, -4.75)), ("arriere 1,2 m debout", (1.55, .20, -5.1)), ("avant dedans 1 m", (1.45, -.6, -3.4)), ("accroupi arriere 1 m", (1.75, -1.0, -5.05)), ("dedans bas 0,5 m", (1.65, -1.2, -4.2))):
    o = np.array(o, float); K = regarde(tuple(o), tuple(c), .16); L, H = 900, 900; F = [s for s in S if not s["dec"]]; ok, *_ = __import__("pbr")._touche(F, K, L, H)
    f = c - o; d = np.linalg.norm(f); f = f / d; px = 2 * .16 * d / 900 * 1e3
    # projection du triangle : base de la camera reconstruite comme dans regarde (droite, haut)
    r = np.cross(f, (0, 1, 0)); r /= np.linalg.norm(r); h = np.cross(r, f); Q = P - o; u = Q @ r / (Q @ f); v = Q @ h / (Q @ f); x1 = (450 + u / .16 * 450); y1 = (450 - v / .16 * 450)
    m = Image.new("L", (L, H), 0); ImageDraw.Draw(m).polygon(list(zip(x1, y1)), fill=1); m = np.asarray(m) > 0; m2 = np.asarray(Image.fromarray(m[:, ::-1].astype(np.uint8))) > 0
    t = [(int((~ok & z).sum()), int(z.sum())) for z in (m, m2)]; print("%-24s px %.2f mm ; ciel dans le triangle : %d sur %d px = %.0f mm2 (miroir : %d)" % (nom, px, *t[0], t[0][0] * px * px, t[1][0]))
    if t[0][0] > meilleur[0]: meilleur = (t[0][0], nom, K)
print(meilleur[:2])
if meilleur[2] is not None: rp(S, meilleur[2], 900, 900, MOI + "p27_trou_pire_vue.png", soleil=(-.6, .5, -.6), ombre=False)
