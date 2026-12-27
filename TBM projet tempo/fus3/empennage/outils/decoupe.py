# decoupe.py <image> x0 y0 x1 y1 sortie [L=1400] [gamma=1.5]
import sys
from PIL import Image
import numpy as np
Image.MAX_IMAGE_PIXELS = None
s = [a for a in sys.argv[1:] if "=" not in a]; o = dict(a.split("=", 1) for a in sys.argv[1:] if "=" in a); I = Image.open(s[0]).convert("RGB"); print(I.size); b = [int(float(t)) for t in s[1:5]]; L = int(o.get("L", 1400)); C = I.crop(b); C = C.resize((L, int(L * C.height / C.width)), Image.BICUBIC); g = float(o.get("gamma", 1.5)); a = np.asarray(C).astype(float) / 255; Image.fromarray((255 * a ** (1 / g)).clip(0, 255).astype(np.uint8)).save(s[5], quality=92)
