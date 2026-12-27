import os, numpy as np
from PIL import Image
P = "refonte/avion/projet/"; c = Image.new("RGB", (1500, 1000)); k = 0
for r, L in enumerate(("texture", "texture.NOIR_INTEGRAL", "texture.RAYSTUDIO_N530VX")):
    for q, n in enumerate(("COMP", "NORM")):
        f = P + L + "/TBM960_VOILURE_%s.png" % n
        if not os.path.exists(f): print(L, n, "absent"); continue
        im = Image.open(f).convert("RGB"); w = im.size[0]; print(L, n, im.size, [im.getpixel((int(a * w), int(b * w))) for a, b in ((.117, .0358), (.1531, .0512), (.10, .045), (.2, .045))])
        c.paste(im.crop((int(.06 * w), 0, int(.24 * w), int(.12 * w))).resize((500, 333)), (r * 500, q * 500))
c.save("refonte/assemblage/images_jours/ail3.jpg", quality=92)
