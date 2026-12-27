"""contraste.py : photo x0 y0 x1 y1 sortie largeur [force] : decoupe pleine definition + meme decoupe avec les petits details renforces (rivets, joints)"""
import sys, numpy as np
from PIL import Image, ImageFilter
T = "H:/TBM 980/TBM 960/TBM projet tempo/"; f = sys.argv[1]; x0, y0, x1, y1 = map(int, sys.argv[2:6]); L = int(sys.argv[7]); k = float(sys.argv[8]) if len(sys.argv) > 8 else 5
im = Image.open(T + f).convert("RGB"); print(im.size); im = im.crop((x0, y0, x1, y1)); g = im.convert("L"); r = max(4, (x1 - x0) // 60); a = np.asarray(g, float) - np.asarray(g.filter(ImageFilter.GaussianBlur(r)), float); d = Image.fromarray(np.clip(a * k + 128, 0, 255).astype(np.uint8)).convert("RGB"); H = int(L * (y1 - y0) / (x1 - x0)); o = Image.new("RGB", (2 * L + 6, H), "white"); o.paste(im.resize((L, H), Image.LANCZOS), (0, 0)); o.paste(d.resize((L, H), Image.LANCZOS), (L + 6, 0)); o.save(sys.argv[6])
