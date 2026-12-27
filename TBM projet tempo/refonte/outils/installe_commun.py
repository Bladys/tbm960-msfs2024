# -*- coding: utf-8 -*-
"""Range les textures communes (bandes, grains fins) dans la copie de travail : images et reglages dans projet/texture, mesures dans src/fuselage. A relancer apres chaque retouche de commun/."""
import json, os, shutil
from math import floor
R = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); C = os.path.join(R, "commun"); X = os.path.join(R, "avion", "projet", "texture"); S = os.path.join(R, "avion", "src", "fuselage")
XML = dict(ALBD="<BitmapSlot>MTL_BITMAP_DECAL0</BitmapSlot>", COMP="<BitmapSlot>MTL_BITMAP_METAL_ROUGH_AO</BitmapSlot><ForceNoAlpha>true</ForceNoAlpha>", NORM="<BitmapSlot>MTL_BITMAP_NORMAL</BitmapSlot>")
DET = dict(NORM='<BitmapSlot>MTL_BITMAP_DETAILNORMAL</BitmapSlot><UserFlags Type="_DEFAULT">+QUALITYHIGH+NOREDUCTION</UserFlags>', COMP='<BitmapSlot>MTL_BITMAP_DETAIL_METAL_ROUGH_AO</BitmapSlot><UserFlags Type="_DEFAULT">+QUALITYHIGH</UserFlags><ForceNoAlpha>true</ForceNoAlpha>', ALBD="<BitmapSlot>MTL_BITMAP_DETAILDIFFUSE</BitmapSlot>")
for d in ("bandes", "details", "matieres", "tole"):
    for f in sorted(os.listdir(os.path.join(C, d))):
        if f.endswith(".png"): shutil.copy2(os.path.join(C, d, f), X); open(os.path.join(X, f + ".xml"), "w", encoding="utf-8", newline="\n").write("<BitmapConfiguration>%s</BitmapConfiguration>" % (DET if d == "details" else XML)[f[-8:-4]]); print("image ", f, "%.1f Mo" % (os.path.getsize(os.path.join(X, f)) / 1e6))
shutil.copy2(os.path.join(C, "matieres", "matieres.json"), S); J = json.load(open(os.path.join(C, "bandes", "bandes.json"))); PAS = dict(couture=4.2, lisere=4.2, rivets=21.33, vis=64, joint_perfore=3.0, charniere=25.6, bord_moquette=1.05, tresse=6.0, sangle=1.5)
for n, b in J.items(): b["motifs"] = next((max(1, round(b["tuile_mm"] / p)) for k, p in PAS.items() if n.startswith(k)), 64)
json.dump(J, open(os.path.join(S, "bandes.json"), "w"), indent=1); shutil.copy2(os.path.join(C, "tole", "tole.json"), S); shutil.copy2(os.path.join(C, "details", "details.json"), S); print("mesures", {n: b["motifs"] for n, b in J.items()})
f = os.path.join(S, "finitions.py"); s = open(f, encoding="utf-8").read()
if '"bande"' not in s:
    a = '    # vitrages et feux (matieres sans texture : atlas "V" et "L")\n'; assert s.count(a) == 1
    s = s.replace(a, '    # bandes raccordables : la vraie image vient de TBM960_BANDES, ces teintes ne servent qu\'aux apercus\n    "bande": ((.060, .061, .062), .60, 0, 0, .01, ((.1, .1, .1), 0), .02, "bande"),\n    "couture": ((.500, .470, .400), .60, 0, 0, .01, ((.6, .6, .6), 0), .02, "couture"),\n' + a); open(f, "w", encoding="utf-8", newline="\n").write(s); print("finitions : bande et couture ajoutees")
