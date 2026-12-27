import sys; sys.argv = ["x"]; sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/bas")
from t31 import *
from PIL import Image, ImageDraw
V = Vue("lksn93"); p = Image.open(B + "z45.jpg"); d = ImageDraw.Draw(p)
o = [(.75, .52), (.716, .778), (.707, .894), (.67, .99), (.615, 1.064), (.531, 1.118), (.439, 1.136), (.35, 1.115), (.253, 1.058), (.138, .978), (-.1, .784), (-.28, .618), (-.434, .471)]
for x, c in ((-1.9, (255, 0, 0)), (-1.47, (255, 160, 0)), (1.9, (0, 255, 0))):
    q = V.proj("COMPAS_HAUT", [(x, *a) for a in o], MH); d.line([((u - 440) * 9, (v - 400) * 9) for u, v in q], fill=c, width=2); h = V.proj("COMPAS_HAUT", [(x, .42 + .11 * np.cos(t), .81 + .11 * np.sin(t)) for t in np.linspace(0, 6.283, 20)], MH); d.line([((u - 440) * 9, (v - 400) * 9) for u, v in h], fill=c, width=2)
p.save(B + "z45.jpg", quality=93)
