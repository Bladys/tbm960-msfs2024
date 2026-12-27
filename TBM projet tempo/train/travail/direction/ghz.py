"""ghz.py x0,y0,x1,y1 (pixels de la photo) k gamma sortie [dossier rendu ...]"""
import sys, json, numpy as np; from PIL import Image, ImageFilter, ImageDraw
T = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/"; vues = json.load(open(T + "vues.json")); v = "gar_haut"; b = [int(x) for x in sys.argv[1].split(",")]; k = int(sys.argv[2]); g_ = float(sys.argv[3])
p = Image.open(T + "/" + vues[v]["fichier"]).convert("RGB"); n = ((b[2] - b[0]) * k, (b[3] - b[1]) * k); a = np.asarray(p.crop(b).resize(n, Image.BICUBIC), float) / 255; lo, hi = np.percentile(a, 1), np.percentile(a, 99); a = np.clip((a - lo) / (hi - lo), 0, 1) ** g_; ph = Image.fromarray((a * 255).astype(np.uint8)); L = [ph]
for d in sys.argv[5:]:
    r = Image.open(T + "travail/direction/vues/" + d + "/r_gar_haut.png").convert("RGB"); f = r.width / p.width; r = r.crop([int(x * f) for x in b]).resize(n, Image.LANCZOS); g = r.convert("L").filter(ImageFilter.GaussianBlur(1.5)).filter(ImageFilter.FIND_EDGES).point(lambda x: 255 if x > 8 else 0); t = ph.copy(); t.paste((0, 255, 60), mask=g); L += [t]
W = Image.new("RGB", (ph.width, sum(i.height for i in L) + 8 * (len(L) - 1))); y = 0
for i in L:
    q = ImageDraw.Draw(i)
    for x in range((b[0] // 20 + 1) * 20, b[2], 20): q.line([((x - b[0]) * k, 0), ((x - b[0]) * k, 6)], fill=(255, 60, 60)); q.text(((x - b[0]) * k + 2, 0), str(x), fill=(255, 255, 0))
    for Y in range((b[1] // 20 + 1) * 20, b[3], 20): q.line([(0, (Y - b[1]) * k), (6, (Y - b[1]) * k)], fill=(255, 60, 60)); q.text((8, (Y - b[1]) * k - 6), str(Y), fill=(255, 255, 0))
    W.paste(i, (0, y)); y += i.height + 8
W.save(sys.argv[4], quality=92); print(p.size, W.size)
