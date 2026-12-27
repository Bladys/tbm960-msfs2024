# -*- coding: utf-8 -*-
"""Agrandit des morceaux des images de la video du vrai 960."""
import sys
from PIL import Image
C = "H:/TBM 980/TBM 960/TBM projet tempo/compartiment/"; O = "H:/TBM 980/TBM 960/TBM projet tempo/refonte/moteur/travail/"
def coupe(f, boite, k, nom):
    im = Image.open(C + f).convert("RGB").crop(boite); im = im.resize((int(im.width * k), int(im.height * k)), Image.LANCZOS); im.save(O + nom); print(nom, im.size)
if __name__ == "__main__":
    a = sys.argv; coupe(a[1], tuple(int(v) for v in a[2].split(",")), float(a[3]), a[4])
