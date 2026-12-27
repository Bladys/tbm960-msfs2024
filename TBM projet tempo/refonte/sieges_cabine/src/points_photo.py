# -*- coding: utf-8 -*-
"""Pas des points de couture sur la photo du vrai siege (F-HAHF, 11c), a comparer au 8,5 mm de relief.py."""
import numpy as np
from PIL import Image
from scipy import ndimage as nd
T = "H:/TBM 980/TBM 960/TBM projet tempo/"; im = Image.open(T + "cockpit/recherche/photos/images/11c_porte_marchepied.jpg").convert("RGB"); print(im.size)
k = im.width / 2000. if im.width != 2000 else 1
b = im.crop((1950, 3250, 2850, 3850)); b.save(T + "refonte/sieges_cabine/images/vrai_siege_couture.png"); print(b.size)
