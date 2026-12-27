import sys
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
T="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/avion/revue/"
import glob,os
for f in sorted(glob.glob(T+"projet/texture/*.png")):
    n=os.path.basename(f)
    if any(k in n for k in ("ROUE","TRAIN","SOUTE")):
        im=Image.open(f); print(n,im.size,im.mode); im=im.convert("RGB"); im.thumbnail((1400,1400)); im.save(T+"travail_train/tex_"+n[7:-4]+".jpg",quality=88)
