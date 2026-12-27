"""deux.py sortie hauteur f1 f2 ... : images bout a bout a la meme hauteur"""
import sys; from PIL import Image; Image.MAX_IMAGE_PIXELS = None
T = "H:/TBM 980/TBM 960/TBM projet tempo/"; s, h, *f = sys.argv[1:]; h = int(h); I = [Image.open(x if ":" in x or "/" not in x else T + x).convert("RGB") for x in f]; I = [i.resize((i.size[0] * h // i.size[1], h), Image.LANCZOS) for i in I]; o = Image.new("RGB", (sum(i.size[0] + 6 for i in I), h), (255, 255, 255)); x = 0
for i in I: o.paste(i, (x, 0)); x += i.size[0] + 6
o.save(s); print(o.size)
