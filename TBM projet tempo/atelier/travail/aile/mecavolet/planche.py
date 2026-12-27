"""planche : images cote a cote, meme hauteur. planche.py sortie.png hauteur image[:ops] ...  ops : h = miroir horizontal, v = miroir vertical, r = rotation 180, c=x0/y0/x1/y1 (fractions)"""
import sys; from PIL import Image, ImageDraw
s, H = sys.argv[1], int(sys.argv[2]); L = []; NL = int(sys.argv[3])
for a in sys.argv[4:]:
    p = a.split("|"); im = Image.open(p[0]).convert("RGB")
    for o in p[1:]:
        if o == "h": im = im.transpose(Image.FLIP_LEFT_RIGHT)
        elif o == "v": im = im.transpose(Image.FLIP_TOP_BOTTOM)
        elif o == "r": im = im.transpose(Image.ROTATE_180)
        elif o.startswith("a"): im = im.rotate(float(o[1:]), expand=True, resample=Image.BICUBIC, fillcolor=(128, 128, 128))
        elif o.startswith("c"): x0, y0, x1, y1 = [float(q) for q in o[1:].split("/")]; im = im.crop((int(x0 * im.width), int(y0 * im.height), int(x1 * im.width), int(y1 * im.height)))
    im = im.resize((max(1, int(im.width * H / im.height)), H), Image.LANCZOS); L.append(im)
R = [L[i:i + NL] for i in range(0, len(L), NL)]; W = max(sum(i.width for i in r) + 8 * (len(r) - 1) for r in R); im = Image.new("RGB", (W, len(R) * (H + 8) - 8), (255, 0, 255))
for j, r in enumerate(R):
    x = 0
    for i in r: im.paste(i, (x, j * (H + 8))); x += i.width + 8
im.save(s); print(s, im.size)
