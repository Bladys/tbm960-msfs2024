import sys, json, colorsys
from PIL import Image, ImageDraw, ImageFont
F = ImageFont.truetype("arial.ttf", 15)
for f in sys.argv[1:]:
    D = json.load(open(f)); a0, a1, y0, y1 = D["cadre"]; W = D["W"]; k = W / abs(a1 - a0); H = int(k * (y1 - y0)); im = Image.new("RGB", (W + 330, H), (255, 255, 255)); d = ImageDraw.Draw(im); noms = sorted({s[0] for s in D["segs"] if min(s[1], s[3]) < max(a0, a1) and max(s[1], s[3]) > min(a0, a1) and max(s[2], s[4]) > y0 and min(s[2], s[4]) < y1}); C = {n: tuple(int(255 * v) for v in colorsys.hsv_to_rgb((i * .618) % 1, 1, .45 + .35 * ((i // 3) % 2))) for i, n in enumerate(noms)}
    X = lambda a: (a - a0) / (a1 - a0) * W; Y = lambda y: (y1 - y) * k
    v = int(min(a0, a1))
    while v <= max(a0, a1) + 1: d.line([(X(v), 0), (X(v), H)], (225, 225, 225)); d.text((X(v) + 2, 2), str(v), (150, 150, 150), F); v += 1
    v = int(y0) - 1
    while v <= y1 + 1: d.line([(0, Y(v)), (W, Y(v))], (225, 225, 225)); d.text((2, Y(v) + 1), str(v), (150, 150, 150), F); v += 1
    for n, p, q, r, s in D["segs"]:
        if n in C: d.line([(X(p), Y(q)), (X(r), Y(s))], C[n], 2)
    d.rectangle([W, 0, W + 330, H], (250, 250, 250)); d.text((W + 6, 4), D["titre"], (0, 0, 0), F)
    for i, n in enumerate(noms): d.text((W + 6, 26 + 17 * i), n, C[n], F)
    im.save(f[:-5]); print(f[:-5], im.size)
