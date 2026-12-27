#!/bin/bash
# cote.sh : rend la rampe sous N2PD et N330KT et fabrique les planches photo | rendu
SP="/c/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; cd "$SP/fuselage/travail/escalier"; bash tour.sh n2=n2_rampe,kt_rampe
"$SP/venv/Scripts/python.exe" -X utf8 - <<'PY'
from PIL import Image
for p,r,o in (("ref/n2_rampe.jpg","vues/r_n2_rampe.png","vues/cmp_n2.jpg"),("ref/kt_rampe.jpg","vues/r_kt_rampe.png","vues/cmp_kt.jpg")):
    a=Image.open(p).convert("RGB"); b=Image.open(r).convert("RGB").resize(a.size); W=Image.new("RGB",(a.width*2+8,a.height),"white"); W.paste(a,(0,0)); W.paste(b,(a.width+8,0)); W.resize((W.width*2//3,W.height*2//3),Image.LANCZOS).save(o,quality=90)
PY
