"""planche des etiquettes assemblees dans le plan (a, y) et du placard"""
import sys, math; sys.path.insert(0, "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/src")
import dessins_fus_porte_pilote as DE
from PIL import Image, ImageDraw
R = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/travail/porte_pilote/"; D = R + "decors/"; k = 170; A0, Y1 = -130.4, 9.7
o = Image.new("RGBA", (int(7.8 * k), int(4.6 * k)), (60, 60, 62, 255)); X = lambda a: (a - A0) * k; Y = lambda y: (Y1 - y) * k; d = ImageDraw.Draw(o)
b = (-124.83, 6.11); d.ellipse([X(b[0] - 1.075), Y(b[1] + 1.075), X(b[0] + 1.075), Y(b[1] - 1.075)], fill=(44, 44, 46, 255)); d.ellipse([X(b[0] - .6), Y(b[1] + .6), X(b[0] + .6), Y(b[1] - .6)], fill=(20, 20, 22, 255))
for A in (DE.ARC_PULL, DE.ARC_HOLD):
    x0, x1, y0, y1 = A["boite"]; m = A["haut"]; im = Image.open(D + A["nom"] + ".png").convert("RGBA"); im = im.resize((round((x1 - x0) * k), round((y1 - y0) * k)), 3).rotate(m - 90, expand=True, resample=3); t = m * math.pi / 180; p, q = (x0 + x1) / 2, (y0 + y1) / 2; c = (A["c"][0] + math.sin(t) * p + math.cos(t) * q, A["c"][1] - math.cos(t) * p + math.sin(t) * q); o.alpha_composite(im, (round(X(c[0]) - im.width / 2), round(Y(c[1]) - im.height / 2)))
l, h = DE.TAILLES["pp_hold_pointe"]; im = Image.open(D + "pp_hold_pointe.png").convert("RGBA").resize((round(l * k), round(h * k)), 3); o.alpha_composite(im, (round(X(b[0]) - im.width / 2), round(Y(b[1] + 1.015))))
o.convert("RGB").save(R + "vues/zdec.jpg", quality=92); print(o.size)
