# -*- coding: utf-8 -*-
import os, sys
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
D, S, T = sys.argv[1], sys.argv[2], int(sys.argv[3]); os.makedirs(S, exist_ok=True)
for n in sys.argv[4:]:
    im = Image.open(os.path.join(D, n + ".png"))
    if im.mode == "RGBA":
        f = Image.new("RGBA", im.size, (90, 140, 90, 255)); f.alpha_composite(im); im = f
    im.convert("RGB").resize((T, T), Image.LANCZOS).save(os.path.join(S, n + ".jpg"), quality=92)
