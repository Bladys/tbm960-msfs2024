import sys; from PIL import Image, ImageDraw; Image.MAX_IMAGE_PIXELS = None
import glob, os
T = "H:/TBM 980/TBM 960/TBM projet tempo/"; mot, sortie = sys.argv[1], sys.argv[2]; f = sorted(sum((glob.glob(T + m) for m in mot.split(";")), [])); W, H, C = 380, 260, 5; R = (len(f) + C - 1) // C; o = Image.new("RGB", (W * C, (H + 16) * R), (255, 255, 255)); d = ImageDraw.Draw(o)
for i, g in enumerate(f):
    try: im = Image.open(g); im.draft("RGB", (W * 2, H * 2)); im = im.convert("RGB"); t = im.size; im.thumbnail((W - 4, H))
    except Exception as e: print(g, e); continue
    x, y = i % C * W, i // C * (H + 16); o.paste(im, (x, y)); d.text((x + 2, y + H + 2), os.path.basename(g)[:58], fill=(0, 0, 0))
o.save(sortie); print(len(f), o.size)
