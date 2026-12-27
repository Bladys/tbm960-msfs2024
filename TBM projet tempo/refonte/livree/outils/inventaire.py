# -*- coding: utf-8 -*-
import os, sys, json
import numpy as np
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
D = sys.argv[1]
for f in sorted(os.listdir(D)):
    if f.endswith(".png"):
        im = Image.open(os.path.join(D, f)); a = np.asarray(im)
        x = os.path.join(D, f + ".xml")
        print(f"{f:44s} {im.size} {im.mode} moy {np.round(a.reshape(-1, a.shape[2] if a.ndim==3 else 1).mean(0),1)} med {np.median(a.reshape(-1, a.shape[2] if a.ndim==3 else 1),0)} dpi {im.info.get('dpi')} info {list(im.info)}")
        if os.path.exists(x): print("      ", open(x, encoding='utf-8').read().replace("\n", " "))
