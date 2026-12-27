"""photo agrandie avec contraste local : python zoomc.py chemin k x0 y0 x1 y1 sortie [taille de fenetre px] [force]"""
import sys
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter
R = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/"; V = R + "travail/porte_pilote/vues/"
A = Image.open(sys.argv[1] if ":" in sys.argv[1] else R + sys.argv[1]).convert("RGB"); k = float(sys.argv[2]); c = tuple(int(v) for v in sys.argv[3:7]); w = float(sys.argv[8]) if len(sys.argv) > 8 else 25; fo = float(sys.argv[9]) if len(sys.argv) > 9 else 1.0
m = 40; I = np.asarray(A.crop((c[0] - m, c[1] - m, c[2] + m, c[3] + m)), float); L = np.log(I + 4); mu = np.stack([gaussian_filter(L[..., i], w) for i in range(3)], 2); g = L.mean(2); s = np.sqrt(gaussian_filter((g - gaussian_filter(g, w)) ** 2, w) + 1e-4)[..., None]; J = np.clip(128 + 48 * fo * (L - mu) / s, 0, 255).astype(np.uint8)[m:-m, m:-m]
W, H = int((c[2] - c[0]) * k), int((c[3] - c[1]) * k); o = Image.fromarray(J).resize((W, H), 3); D = ImageDraw.Draw(o)
for x in range((c[0] // 10 + 1) * 10, c[2], 10): X = (x - c[0]) * k; D.line([(X, 0), (X, 12 if x % 50 == 0 else 6)], fill="yellow"); (x % 50 == 0) and D.text((X + 2, 10), str(x), fill="yellow")
for y in range((c[1] // 10 + 1) * 10, c[3], 10): Y = (y - c[1]) * k; D.line([(0, Y), (12 if y % 50 == 0 else 6, Y)], fill="yellow"); (y % 50 == 0) and D.text((13, Y - 5), str(y), fill="yellow")
o.save(V + sys.argv[7], quality=92); print(o.size)
