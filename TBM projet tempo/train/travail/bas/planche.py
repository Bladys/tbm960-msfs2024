import sys
from PIL import Image, ImageDraw
P = "C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/photos/"; out, larg, *N = sys.argv[1:]; L = []; larg = int(larg)
for q in N:
    n, *c = q.split(":"); im = Image.open((P + n + ".jpg") if "/" not in n else n).convert("RGB"); print(n, im.size)
    if c: f = [float(x) for x in c[0].split(",")]; im = im.crop((int(f[0] * im.width), int(f[1] * im.height), int(f[2] * im.width), int(f[3] * im.height)))
    im = im.resize((larg, int(im.height * larg / im.width)), Image.LANCZOS); ImageDraw.Draw(im).text((8, 6), n.split("/")[-1], fill=(255, 0, 0)); L.append(im)
R = [L[i:i + 2] for i in range(0, len(L), 2)]; H = [max(i.height for i in r) for r in R]; o = Image.new("RGB", (larg * 2 + 8, sum(H) + 8 * (len(R) - 1)), "white"); y = 0
for r, h in zip(R, H):
    x = 0
    for i in r: o.paste(i, (x, y)); x += larg + 8
    y += h + 8
o.save("C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/train/travail/bas/" + out, quality=90); print(o.size)
