# porte ouverte et purges du modele projetees sur la photo D-FBNV (camera calee par l'auteur du puits)
import sys, numpy as np
W = r"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/"; sys.dont_write_bytecode = True; sys.path[:0] = [W + "commun", W + "aile", W + "travail/aile/puits/ref"]
import cotes_aile as G, cams
from PIL import Image, ImageDraw
np.set_printoptions(suppress=True, precision=2)
ph = Image.open(r"H:/TBM 980/TBM 960/TBM projet tempo/ailes/recherche/photos_videos/TBM940_D-FBNV_2025-09-24_dessous_train_sorti_4032.jpg").convert("RGB")
J_ = G.de_ferme("porte_jambe"); P = np.array(G.PORTE_JAMBE, float); d = [np.linspace(a, b, 12) for a, b in zip(P, np.roll(P, -1, 0))]; P = np.concatenate(d); porte = G.applique(J_, G.peau(P[:, 0], P[:, 1], "b", 0))
def disque(x, a, r, n=40): t = np.linspace(0, 2 * np.pi, n); return G.peau(x + r * np.cos(t), a + r * np.sin(t), "b", 0)
Z = 4; sorties = []
for cote, boite in ((-1, (2060, 1350, 2360, 1560)), (1, (2250, 1700, 2520, 1960))):
    im = ph.crop(boite); im = im.resize((im.width * Z, im.height * Z), Image.LANCZOS); g = im.copy(); D = ImageDraw.Draw(g); t = lambda X: [tuple((q - boite[:2]) * Z) for q in cams.proj("dt2", X, cote)]
    D.line(t(porte) + t(porte[:1]), fill=(255, 0, 0), width=2)
    for x, a in G.PURGES: D.line(t(disque(x, a, .85)), fill=(0, 255, 255), width=2)
    O = np.array(G.OUVERTURE_TRAIN); D.line(t(G.peau(O[:, 0], O[:, 1], "b", 0)), fill=(255, 255, 0), width=1); sorties += [im, g]
H = max(i.height for i in sorties[:2]) + max(i.height for i in sorties[2:]); Q = Image.new("RGB", (sorties[0].width * 2, H)); Q.paste(sorties[0], (0, 0)); Q.paste(sorties[1], (sorties[0].width, 0)); y = sorties[0].height; Q.paste(sorties[2], (0, y)); Q.paste(sorties[3], (sorties[0].width, y)); Q.save(W + "travail/aile/integration/train/vues/purge.png"); print(Q.size)
top = porte[np.abs(P[:, 0] - 78.9) < .3]; print("bord haut de la porte ouverte : x %.2f a %.2f, y %.2f a %.2f, a %.2f a %.2f" % (top[:, 0].min(), top[:, 0].max(), top[:, 1].min(), top[:, 1].max(), top[:, 2].min(), top[:, 2].max()))
for a in (-165, -164.4, -163.6, -162.8, -160): i = np.argmin(np.abs(top[:, 2] - a)); q = top[i]; print("a", a, "bord", q, "peau au-dessus y %.2f, ecart vertical %.2f" % (G.y_bas(q[0], q[2]), G.y_bas(q[0], q[2]) - q[1]))
