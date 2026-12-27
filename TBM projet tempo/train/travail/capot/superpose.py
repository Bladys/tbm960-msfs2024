# superpose les lignes sombres du rendu (joint, bords) sur la photo : contours du rendu en vert
import sys
from PIL import Image, ImageFilter, ImageOps, ImageChops
ph,rd,out=sys.argv[1:4]; a=Image.open(ph).convert("RGB"); b=Image.open(rd).convert("L").resize(a.size,Image.LANCZOS)
e=b.filter(ImageFilter.GaussianBlur(.7)).filter(ImageFilter.FIND_EDGES).point(lambda v:255 if v>int(sys.argv[4]) else 0) if len(sys.argv)>4 else b.filter(ImageFilter.FIND_EDGES)
e.paste(0,(0,0,a.width,4)); e.paste(0,(0,0,4,a.height)); e.paste(0,(a.width-4,0,a.width,a.height)); e.paste(0,(0,a.height-4,a.width,a.height))
im=Image.composite(Image.new("RGB",a.size,(0,255,90)),a.point(lambda v:int(min(255,v*1.25))),e); im.save(out,quality=92); print(out,im.size)
