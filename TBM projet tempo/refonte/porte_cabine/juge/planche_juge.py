import sys
from PIL import Image, ImageDraw, ImageFont
out, cols, W = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); fs = sys.argv[4:]; L = []
f = ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", 18)
for n in fs:
    im = Image.open(n + ".png").convert("RGB"); h = int(im.height * W / im.width); L.append((n, im.resize((W, h))))
rows = [L[i:i + cols] for i in range(0, len(L), cols)]; H = sum(max(i.height for _, i in r) + 24 for r in rows)
S = Image.new("RGB", (W * cols + 8 * (cols - 1), H), "white"); d = ImageDraw.Draw(S); y = 0
for r in rows:
    for k, (n, i) in enumerate(r): S.paste(i, (k * (W + 8), y + 24)); d.text((k * (W + 8) + 4, y), n, fill="black", font=f)
    y += max(i.height for _, i in r) + 24
S.save(out, quality=90); print(out, S.size)
