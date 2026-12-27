# -*- coding: utf-8 -*-
"""Images d'une place : python voir_place.py <dossier model> <prefixe> <camera,...>"""
import sys, os, rend as R
D = R.avion(sys.argv[1])
for c in sys.argv[3].split(","): R.image(D, c, "../travail/%s_%s.jpg" % (sys.argv[2], c.lower()), 1280, 720)
