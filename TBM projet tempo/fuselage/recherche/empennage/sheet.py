# contact sheet: sheet.py out cols cell files...
import sys, warnings
warnings.filterwarnings("ignore")
from PIL import Image, ImageOps, ImageDraw
Image.MAX_IMAGE_PIXELS=None
out=sys.argv[1]; cols=int(sys.argv[2]); cell=int(sys.argv[3]); fs=sys.argv[4:]
ims=[]
for f in fs:
    im=ImageOps.exif_transpose(Image.open(f)).convert("RGB"); o=im.size
    im.thumbnail((cell,cell)); ims.append((f,o,im))
rows=(len(ims)+cols-1)//cols
W=Image.new("RGB",(cols*cell,rows*(cell+18)),"white"); d=ImageDraw.Draw(W)
for i,(f,o,im) in enumerate(ims):
    x=(i%cols)*cell; y=(i//cols)*(cell+18)
    W.paste(im,(x,y+16)); d.text((x+2,y+2),f.split('/')[-1]+" %dx%d"%o,fill="black")
W.save(out,quality=88); print(W.size)
