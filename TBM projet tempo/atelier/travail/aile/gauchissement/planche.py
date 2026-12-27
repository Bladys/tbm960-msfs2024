# assemble plusieurs rendus en une planche : planche.py sortie.png colonnes largeur image...
import sys; from PIL import Image, ImageDraw
out, nc, w = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); L = []
for f in sys.argv[4:]:
    im = Image.open(f).convert("RGB"); im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS); ImageDraw.Draw(im).text((6, 4), f.replace("\\", "/").split("/")[-1], fill=(255, 40, 40)); L.append(im)
R = [L[i:i + nc] for i in range(0, len(L), nc)]; H = [max(i.height for i in r) for r in R]; P = Image.new("RGB", (w * nc, sum(H)), (30, 30, 30)); y = 0
for r, h in zip(R, H):
    for k, i in enumerate(r): P.paste(i, (k * w, y))
    y += h
P.save(out); print(P.size)
