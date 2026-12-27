# -*- coding: utf-8 -*-
"""Ecrit, dans la copie ouverte par le jeu, une version reduite de notre sound.xml.
usage : variante_son.py garde=JetWhine,Propeller [sans=curves,fade,mute,distance] [cadre=1.0] [paquet=NOM]  |  variante_son.py origine"""
import sys, os, copy
import xml.etree.ElementTree as ET
SRC = "avion/projet/paquet/PackageSources/SimObjects/Airplanes/Rays_TBM960_Nez/common/sound/sound.xml"
DST = os.environ["LOCALAPPDATA"] + "/Temp/tbm960_compilation/PackageSources/SimObjects/Airplanes/Rays_TBM960_Nez/common/sound/sound.xml"
if not os.path.exists(DST):
    sys.exit("copie du jeu absente : " + DST)
o = dict(a.split("=", 1) for a in sys.argv[1:] if "=" in a)
if "origine" in sys.argv:
    b = open(SRC, "rb").read(); open(DST, "wb").write(b); print("origine remise,", len(b), "octets"); sys.exit()
r = ET.parse(SRC).getroot()
garde = [g for g in o.get("garde", "").split(",") if g]
sans = [g for g in o.get("sans", "").split(",") if g]
if o.get("cadre"): r.set("Version", o["cadre"])
n = 0
for sec in list(r):
    for s in list(sec):
        if s.get("WwiseEvent") not in garde and "tout" not in garde:
            sec.remove(s); continue
        n += 1
        if "curves" in sans:
            for c in list(s):
                if c.tag in ("PitchCurve", "VolumeCurve"): s.remove(c)
        if "hauteur" in sans:
            for c in list(s):
                if c.tag == "PitchCurve": s.remove(c)
        if "volume" in sans:
            for c in list(s):
                if c.tag == "VolumeCurve": s.remove(c)
        for cle, noms in (("fade", ("FadeOutType", "FadeOutTime")), ("mute", ("MuteOnVPChange",)), ("distance", ("FullScaleDistance",)), ("moteur", ("EngineIndex",))):
            if cle in sans:
                for k in noms: s.attrib.pop(k, None)
    if not len(sec): r.remove(sec)
if o.get("paquet"):
    p = ET.Element("WwisePackages"); ET.SubElement(p, "MainPackage", Name=o["paquet"]); r.insert(0, p)
ET.indent(r, "\t")
t = '<?xml version="1.0" encoding="UTF-8"?>\n' + ET.tostring(r, encoding="unicode") + "\n"
open(DST, "w", encoding="utf-8", newline="\n").write(t)
print(n, "sons gardes,", len(t), "octets :", ", ".join(s.get("WwiseEvent") + "/" + s.get("ViewPoint") for sec in r for s in sec if s.tag == "Sound"))
