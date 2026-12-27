# Agrandit une zone d'une image native (coordonnées en pixels natifs) avec un filtre net
import sys
from PIL import Image, ImageFilter
src,x0,y0,x1,y1,f,out = sys.argv[1:8]
im = Image.open(src).convert("RGB").crop((int(x0),int(y0),int(x1),int(y1)))
f = float(f)
im = im.resize((int(im.width*f), int(im.height*f)), Image.LANCZOS).filter(ImageFilter.UnsharpMask(radius=f*0.8, percent=160, threshold=2))
im.save(out); print(out, im.size)
