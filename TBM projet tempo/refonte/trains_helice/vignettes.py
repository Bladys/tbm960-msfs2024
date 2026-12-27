import sys, os; from PIL import Image, ImageDraw; Image.MAX_IMAGE_PIXELS = None
out, larg, col, *fs = sys.argv[1:]; larg = int(larg); col = int(col)
L = []
for f in fs:
    try: i = Image.open(f).convert("RGB")
    except Exception as e: print(f, e); continue
    t = i.size; i.thumbnail((larg, larg)); d = ImageDraw.Draw(i); d.rectangle((0, 0, i.size[0], 13), fill=(0, 0, 0)); d.text((2, 1), os.path.basename(f)[:44] + " %dx%d" % t, fill=(255, 255, 0)); L.append(i)
R = [L[k:k + col] for k in range(0, len(L), col)]; H = sum(max(i.size[1] for i in r) + 4 for r in R); im = Image.new("RGB", (col * (larg + 4), H), (40, 40, 40)); y = 0
for r in R:
    x = 0
    for i in r: im.paste(i, (x, y)); x += larg + 4
    y += max(i.size[1] for i in r) + 4
im.save(out, quality=88); print(im.size)
