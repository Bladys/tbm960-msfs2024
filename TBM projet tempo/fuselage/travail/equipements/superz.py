# superz.py sortie.jpg largeur colonnes vue:x0,y0,x1,y1[:titre] ... : photo, photo + contours du rendu, rendu, agrandis cote a cote
import sys, os
from PIL import Image, ImageFilter, ImageDraw, ImageFont, ImageOps
D = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/"
s, W, col = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); f = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 15); C = []; w = W // col - 6
for a in sys.argv[4:]:
    q = a.split(":"); b = [int(x) for x in q[1].split(",")]; p = Image.open(D + "vues_fus/%s.jpg" % q[0]).convert("RGB"); r = Image.open(D + "travail/equipements/vues/r_%s.png" % q[0]).convert("RGB").resize(p.size)
    k = ((w - 8) / 3) / (b[2] - b[0]); T = (int((b[2] - b[0]) * k), int((b[3] - b[1]) * k)); p1 = ImageOps.autocontrast(p.crop(b), cutoff=.3).resize(T, Image.LANCZOS); r1 = r.crop(b).resize(T, Image.LANCZOS)
    g = r1.convert("L").filter(ImageFilter.GaussianBlur(.8)).filter(ImageFilter.FIND_EDGES).point(lambda x: 255 if x > 9 else 0); t = p1.copy(); t.paste((0, 255, 60), mask=g)
    im = Image.new("RGB", (w, T[1] + 20), (30, 30, 30)); x = 0
    for z in (p1, t, r1): im.paste(z, (x, 20)); x += T[0] + 4
    ImageDraw.Draw(im).text((3, 1), "%s %s  %s" % (q[0], q[1], q[2] if len(q) > 2 else ""), font=f, fill=(255, 255, 0)); C.append(im)
Y = [0] * col; P = []
for im in C: i = Y.index(min(Y)); P.append((im, i, Y[i])); Y[i] += im.height + 6
o = Image.new("RGB", (W, max(Y)), (60, 60, 60))
for im, i, y in P: o.paste(im, (i * (w + 6), y))
o.save(s, quality=92); print(s, o.size)
