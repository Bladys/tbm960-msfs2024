# usage: vue.py out.jpg maxsize src [x0 y0 x1 y1]  (crop box as fractions 0..1)
import sys
from PIL import Image, ImageOps, ExifTags
Image.MAX_IMAGE_PIXELS=None
out, m, src = sys.argv[1], int(sys.argv[2]), sys.argv[3]
im = Image.open(src); im = ImageOps.exif_transpose(im).convert("RGB")
W,H = im.size
if len(sys.argv) >= 8:
    x0,y0,x1,y1 = [float(v) for v in sys.argv[4:8]]
    im = im.crop((int(x0*W),int(y0*H),int(x1*W),int(y1*H)))
w,h = im.size
s = m/max(w,h)
im = im.resize((max(1,round(w*s)),max(1,round(h*s))), Image.LANCZOS)
im.save(out, quality=90)
print(out, "src", (W,H), "crop", (w,h), "->", im.size)
