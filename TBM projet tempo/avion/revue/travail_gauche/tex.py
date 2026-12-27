import sys
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
P="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/revue/projet/texture/"
D="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/revue/travail_gauche/"
for n in ("FUSELAGE_AV","FUSELAGE_AR","OUVRANTS","EMPENNAGE"):
    for k in ("ALBD","COMP","NORM"):
        im=Image.open(P+"TBM960_%s_%s.png"%(n,k)); print(n,k,im.size,im.mode)
        if k=="ALBD": im.convert("RGB").resize((1600,1600*im.size[1]//im.size[0]),Image.LANCZOS).save(D+"t_%s.png"%n)
