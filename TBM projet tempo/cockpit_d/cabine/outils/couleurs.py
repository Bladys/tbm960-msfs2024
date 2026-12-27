# Couleurs : nuancier du guide (pages 26-27, fond blanc studio), images de l'avion de reference, photos en salon
from PIL import Image
import numpy as np
D = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit_d/cabine/travail/web/"; V = "H:/TBM 980/TBM 960/TBM projet tempo/cockpit/recherche/photos/brouillon/"
def hx(c): return "#%02X%02X%02X" % tuple(int(round(min(255, max(0, v)))) for v in c)
def med(im, b): a = np.asarray(im.crop(tuple(int(v) for v in b)).convert("RGB")).reshape(-1, 3).astype(float); return hx(np.median(a, 0)), round(float(a.std(0).mean()), 1)
k = 1642 / 900
p26, p27 = Image.open(D + "ras_guide_p26.png"), Image.open(D + "ras_guide_p27.png")
print("fond blanc p27", med(p27, (300 * k, 560 * k, 330 * k, 620 * k)))
for n, (x0, y0, x1, y1) in {"TAUPE GRAY cuir": (1040, 203, 1140, 228), "BEIGE GRAY cuir": (1010, 266, 1110, 290), "WHITE SAND cuir": (1190, 170, 1250, 330), "BLACK EBONY cuir": (1095, 400, 1165, 500), "LIGHT BROWN cuir": (1200, 402, 1290, 432), "LIGHT SAND cuir": (1262, 480, 1292, 580), "TAUPE GRAY moquette": (1530, 225, 1630, 268), "CHARCOAL moquette": (1475, 410, 1540, 475), "LIGHT BROWN moquette": (1570, 290, 1660, 390)}.items(): print("%-22s" % n, med(p27, [(x0 - 910) * k, y0 * k, (x1 - 910) * k, y1 * k]))
for n, b in {"KOTO MAT": (465, 180, 560, 265), "SAPELLI MAT": (605, 200, 675, 268), "CARBON": (700, 230, 795, 290), "GLOSSY WALNUT": (530, 300, 630, 420), "GOLD": (240, 300, 285, 390), "FLAT BLACK": (178, 370, 215, 420), "BRUSHED STAINLESS": (185, 488, 280, 525)}.items(): print("%-22s" % n, med(p26, [v * k for v in b]))
def ph(f, k, R):
    im = Image.open(V + f); print(f, im.size)
    for n, b in R.items(): print("   %-30s" % n, *med(im, [v / k for v in b]))
ph("vid/V0XP_1604s.png", 1.2216, {"verre teinte F2": (150, 220, 230, 300), "verre teinte F2 bas": (150, 340, 200, 390), "jonc carbone": (110, 540, 300, 548), "housse siege": (1020, 460, 1150, 600), "haut G ombre pres du nez": (330, 380, 400, 460), "haut panneau plafond": (600, 60, 660, 90), "paroi D haut": (1180, 160, 1230, 200)})
ph("vid/V0XP_1485s.png", .8726, {"garniture montant soleil": (668, 200, 690, 240), "garniture montant bas": (655, 420, 700, 520), "porte pilote haut": (300, 330, 330, 340), "porte pilote bas": (330, 430, 360, 460), "siege arr": (720, 480, 740, 490)})
