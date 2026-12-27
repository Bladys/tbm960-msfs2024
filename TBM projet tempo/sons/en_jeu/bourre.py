# -*- coding: utf-8 -*-
"""Complete un sound.xml d'essai a la taille exacte annoncee par le sommaire du paquet (18969 octets).
usage : bourre.py entree.xml   -> ecrit sons/en_jeu/sound.xml"""
import sys
import xml.etree.ElementTree as ET
T = 18969
t = open(sys.argv[1], encoding="utf-8").read().rstrip()
ET.fromstring(t.encode("utf-8"))
b = t.encode("utf-8")
manque = T - len(b)
if manque < 10: sys.exit("trop long : %d" % len(b))
fin = b"</SoundInfo>"
assert b.endswith(fin)
b = b[:-len(fin)] + b"<!--" + b" " * (manque - 7) + b"-->" + fin
assert len(b) == T
ET.fromstring(b)
open("sons/en_jeu/sound.xml", "wb").write(b)
print("ecrit", len(b), "octets")
