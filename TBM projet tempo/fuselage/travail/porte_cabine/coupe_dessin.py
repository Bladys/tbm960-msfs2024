# coupe_dessin.py fichier.npz sortie.png ech x0,x1,y0,y1 [i]  : dessine la coupe i (toutes par defaut, cote a cote) ; ech px par pouce
import sys, numpy as np
from PIL import Image, ImageDraw, ImageFont
z = np.load(sys.argv[1]); e = float(sys.argv[3]); cad = sys.argv[4].split("/"); ids = [int(v) for v in sys.argv[5].split(",")] if len(sys.argv) > 5 else range(len(z["plans"])); ft = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 12); pal = ["#d62728", "#1f77b4", "#2ca02c", "#9467bd", "#ff7f0e", "#17becf", "#8c564b", "#e377c2", "#bcbd22", "#000000", "#7f7f7f", "#005f00", "#6600ff", "#aa0044", "#0088ff", "#885500"]; noms = z["noms"]; os_ = z["os"]; ims = []
for q, i in enumerate(ids):
    x0, x1, y0, y1 = [float(v) for v in cad[min(q, len(cad) - 1)].split(",")]; im = Image.new("RGB", (int((x1 - x0) * e), int((y1 - y0) * e)), "white"); d = ImageDraw.Draw(im); S = z["s%d" % i]; pas = 1 if e >= 18 else 5
    for v in np.arange(np.ceil(x0 / pas) * pas, x1, pas): d.line([((v - x0) * e, 0), ((v - x0) * e, im.height)], fill="#e8e8e8"); d.text(((v - x0) * e + 2, im.height - 14), "%g" % v, fill="#999", font=ft)
    for v in np.arange(np.ceil(y0 / pas) * pas, y1, pas): d.line([(0, (y1 - v) * e), (im.width, (y1 - v) * e)], fill="#e8e8e8"); d.text((2, (y1 - v) * e - 13), "%g" % v, fill="#999", font=ft)
    vus = {}
    for a, b, c, f, n in S:
        n = int(n); co = pal[n % len(pal)]; p = ((a - x0) * e, (y1 - b) * e, (c - x0) * e, (y1 - f) * e)
        if (max(p[0], p[2]) > 0 and min(p[0], p[2]) < im.width and max(p[1], p[3]) > 0 and min(p[1], p[3]) < im.height): d.line(p, fill=co, width=2 if os_[n] != "FUSELAGE" else 1); vus[n] = co
    for j, (n, co) in enumerate(sorted(vus.items())): d.text((im.width - 190, 4 + j * 13), noms[n], fill=co, font=ft)
    d.text((4, 4), str(z["plans"][i]), fill="black", font=ft); ims.append(im)
o = Image.new("RGB", (sum(i.width + 6 for i in ims), max(i.height for i in ims)), "#444"); x = 0
for i in ims: o.paste(i, (x, 0)); x += i.width + 6
o.save(sys.argv[2]); print(sys.argv[2], o.size)
